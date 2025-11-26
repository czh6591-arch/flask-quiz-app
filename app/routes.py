from app import app
from flask import render_template, request, redirect, url_for, session, g, flash
from werkzeug.urls import url_parse
from app.forms import LoginForm, RegistrationForm, QuestionForm
from app.models import User, Questions, TestHistory
from app import db


@app.before_request
def before_request():
    g.user = None

    if 'user_id' in session:
        user = User.query.filter_by(id=session['user_id']).first()
        g.user = user

@app.route('/')
def home():
    last_score = None
    if g.user:
        # Get the last test score for the user
        last_test = TestHistory.query.filter_by(user_id=g.user.id).order_by(TestHistory.timestamp.desc()).first()
        if last_test:
            last_score = last_test.score
    return render_template('index.html', title='Home', last_score=last_score)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user is None or not user.check_password(form.password.data):
            return redirect(url_for('login'))
        session['user_id'] = user.id
        session['marks'] = 0
        next_page = request.args.get('next')
        if not next_page or url_parse(next_page).netloc != '':
            next_page = url_for('home')
        return redirect(next_page)
        return redirect(url_for('home'))
    if g.user:
        return redirect(url_for('home'))
    return render_template('login.html', form=form, title='Login')

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        session['user_id'] = user.id
        session['marks'] = 0
        return redirect(url_for('home'))
    if g.user:
        return redirect(url_for('home'))
    return render_template('register.html', title='Register', form=form)



@app.route('/question/<int:id>', methods=['GET', 'POST'])
def question(id):
    form = QuestionForm()
    q = Questions.query.filter_by(q_id=id).first()
    if not q:
        return redirect(url_for('score'))
    if not g.user:
        return redirect(url_for('login'))
    
    # Get total number of questions
    total_questions = Questions.query.count()
    
    if request.method == 'POST':
        option = request.form['options']
        is_correct = option == q.ans
        if is_correct:
            session['marks'] += 10
        else:
            # Add to incorrect answers
            if 'incorrect_answers' not in session:
                session['incorrect_answers'] = []
            session['incorrect_answers'].append({
                'question': q.ques,
                'your_answer': option,
                'correct_answer': q.ans
            })
        return redirect(url_for('question', id=(id+1), correct=str(is_correct)))

    
    form.options.choices = [(q.a, q.a), (q.b, q.b), (q.c, q.c), (q.d, q.d)]
    return render_template('question.html', form=form, q=q, title='Question {}'.format(id), id=id, total_questions=total_questions)


@app.route('/score')
def score():
    if not g.user:
        return redirect(url_for('login'))
    
    # Get incorrect answers from session
    incorrect_answers = session.get('incorrect_answers', [])
    total_questions = Questions.query.count()
    
    # Save test history
    test_history = TestHistory(
        user_id=g.user.id,
        score=session['marks']
    )
    db.session.add(test_history)
    db.session.commit()
    
    # Update user's marks
    g.user.marks = session['marks']
    db.session.commit()
    
    # Clear session variables
    session.pop('incorrect_answers', None)
    
    return render_template('score.html', title='Final Score', score=session['marks'], total_questions=total_questions, incorrect_answers=incorrect_answers)

@app.route('/logout')
def logout():
    if not g.user:
        return redirect(url_for('login'))
    session.pop('user_id', None)
    session.pop('marks', None)
    return redirect(url_for('home'))

@app.route('/history')
def history():
    if not g.user:
        return redirect(url_for('login'))
    # Get the last 5 test history entries for the user
    test_history = TestHistory.query.filter_by(user_id=g.user.id).order_by(TestHistory.timestamp.desc()).limit(5).all()
    return render_template('history.html', title='Test History', test_history=test_history)