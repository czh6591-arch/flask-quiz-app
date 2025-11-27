from app import app
from flask import render_template, request, redirect, url_for, session, g, flash, jsonify
from werkzeug.urls import url_parse
from app.forms import LoginForm, RegistrationForm, QuestionForm
from app.models import User, Questions, TestHistory
from app import db
from datetime import datetime


@app.before_request
def before_request():
    g.user = None

    if 'user_id' in session:
        user = User.query.filter_by(id=session['user_id']).first()
        g.user = user
    
    # Initialize quiz session data
    if 'quiz_data' not in session:
        session['quiz_data'] = {
            'current_question': 1,
            'score': 0,
            'wrong_answers': [],
            'start_time': None,
            'total_questions': 10
        }

@app.route('/')
def home():
    recent_test = None
    if g.user:
        recent_test = TestHistory.query.filter_by(user_id=g.user.id).order_by(TestHistory.date_taken.desc()).first()
    return render_template('home.html', title='Home', recent_test=recent_test)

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



@app.route('/quiz')
def quiz():
    if not g.user:
        return redirect(url_for('login'))
    
    # Reset quiz data
    session['quiz_data'] = {
        'current_question': 1,
        'score': 0,
        'wrong_answers': [],
        'start_time': datetime.now().isoformat(),
        'total_questions': 10
    }
    
    return redirect(url_for('question', id=1))

@app.route('/question/<int:id>', methods=['GET', 'POST'])
def question(id):
    form = QuestionForm()
    q = Questions.query.filter_by(q_id=id).first()
    
    if not q or id > session['quiz_data']['total_questions']:
        return redirect(url_for('result'))
    
    if not g.user:
        return redirect(url_for('login'))
    
    # Update current question in session
    session['quiz_data']['current_question'] = id
    
    if request.method == 'POST':
        option = request.form['options']
        quiz_data = session['quiz_data']
        
        if option == q.ans:
            quiz_data['score'] += 10
        else:
            # Store wrong answer details
            quiz_data['wrong_answers'].append({
                'question_id': id,
                'question_text': q.ques,
                'user_answer': option,
                'correct_answer': q.ans,
                'options': {
                    'a': q.a,
                    'b': q.b,
                    'c': q.c,
                    'd': q.d
                }
            })
        
        session['quiz_data'] = quiz_data
        
        return redirect(url_for('question', id=(id+1)))
    
    form.options.choices = [(q.a, q.a), (q.b, q.b), (q.c, q.c), (q.d, q.d)]
    
    # Calculate progress percentage
    progress = (id / session['quiz_data']['total_questions']) * 100
    
    return render_template('question.html', form=form, q=q, title='Question {}'.format(id), 
                         progress=progress, quiz_data=session['quiz_data'])


@app.route('/result')
def result():
    if not g.user:
        return redirect(url_for('login'))
    
    quiz_data = session['quiz_data']
    score = quiz_data['score']
    total_questions = quiz_data['total_questions']
    wrong_answers = quiz_data['wrong_answers']
    percentage = (score / (total_questions * 10)) * 100
    
    # Save test history to database
    test_history = TestHistory(
        user_id=g.user.id,
        score=score,
        total_questions=total_questions,
        wrong_answers=wrong_answers
    )
    db.session.add(test_history)
    db.session.commit()
    
    # Update user's marks
    g.user.marks = score
    db.session.commit()
    
    # Determine feedback message
    if percentage >= 90:
        feedback = "Excellent!"
    elif percentage >= 60:
        feedback = "Good!"
    else:
        feedback = "Try Again!"
    
    return render_template('result.html', title='Quiz Result', 
                         score=score, total_questions=total_questions, 
                         percentage=percentage, feedback=feedback, 
                         wrong_answers=wrong_answers)

@app.route('/history')
def history():
    if not g.user:
        return redirect(url_for('login'))
    
    # Get last 5 test records
    test_history = TestHistory.query.filter_by(user_id=g.user.id)
    test_history = test_history.order_by(TestHistory.date_taken.desc()).limit(5).all()
    
    return render_template('history.html', title='Test History', test_history=test_history)

@app.route('/api/quiz/next', methods=['POST'])
def next_question():
    """API endpoint to handle automatic next question on timeout"""
    data = request.get_json()
    current_id = data.get('current_id', 1)
    user_answer = data.get('user_answer', None)
    
    if not g.user:
        return jsonify({'error': 'Not logged in'}), 401
    
    # Save the answer if provided
    if user_answer is not None:
        q = Questions.query.filter_by(q_id=current_id).first()
        if q:
            quiz_data = session['quiz_data']
            if user_answer == q.ans:
                quiz_data['score'] += 10
            else:
                # Store wrong answer details
                quiz_data['wrong_answers'].append({
                    'question_id': current_id,
                    'question_text': q.ques,
                    'user_answer': user_answer,
                    'correct_answer': q.ans,
                    'options': {
                        'a': q.a,
                        'b': q.b,
                        'c': q.c,
                        'd': q.d
                    }
                })
            session['quiz_data'] = quiz_data
    
    next_id = current_id + 1
    
    # Check if there are more questions
    if next_id > session['quiz_data']['total_questions']:
        return jsonify({'redirect': url_for('result')})
    
    return jsonify({'redirect': url_for('question', id=next_id)})

@app.route('/logout')
def logout():
    if not g.user:
        return redirect(url_for('login'))
    session.pop('user_id', None)
    session.pop('marks', None)
    return redirect(url_for('home'))