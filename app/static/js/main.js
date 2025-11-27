// Main JavaScript file for the quiz application

// Initialize the application when the DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    // Initialize theme manager
    initThemeManager();
    
    // Initialize quiz functionality if on quiz page
    if (document.querySelector('.quiz-container')) {
        initQuiz();
    }
    
    // Initialize result page animations if on result page
    if (document.querySelector('.result-container')) {
        initResultPage();
    }
    
    // Initialize history page functionality if on history page
    if (document.querySelector('.history-container')) {
        initHistoryPage();
    }
});

// Theme Manager function
function initThemeManager() {
    const themeToggle = document.querySelector('.theme-toggle');
    const html = document.documentElement;
    
    // Check for saved theme preference or default to 'light'
    const savedTheme = localStorage.getItem('theme') || 'light';
    html.setAttribute('data-theme', savedTheme);
    
    // Update toggle button icon
    updateThemeIcon(savedTheme);
    
    // Add click event listener to toggle theme
    if (themeToggle) {
        themeToggle.addEventListener('click', function() {
            const currentTheme = html.getAttribute('data-theme');
            const newTheme = currentTheme === 'light' ? 'dark' : 'light';
            
            // Update HTML attribute
            html.setAttribute('data-theme', newTheme);
            
            // Save to localStorage
            localStorage.setItem('theme', newTheme);
            
            // Update icon
            updateThemeIcon(newTheme);
            
            // Dispatch theme change event
            document.dispatchEvent(new CustomEvent('themeChanged', { detail: { theme: newTheme } }));
        });
    }
}

// Update theme toggle icon
function updateThemeIcon(theme) {
    const icon = document.querySelector('.theme-icon');
    if (icon) {
        if (theme === 'dark') {
            icon.classList.remove('fa-moon');
            icon.classList.add('fa-sun');
        } else {
            icon.classList.remove('fa-sun');
            icon.classList.add('fa-moon');
        }
    }
}

// Quiz functionality
function initQuiz() {
    const quizForm = document.querySelector('.quiz-form');
    const options = document.querySelectorAll('.option');
    const submitBtn = document.querySelector('.submit-btn');
    const nextBtn = document.querySelector('.next-btn');
    const timerElement = document.querySelector('.timer');
    
    let selectedOption = null;
    let timeLeft = 20;
    let timerInterval;
    
    // Start timer
    startTimer();
    
    // Option selection
    options.forEach(option => {
        option.addEventListener('click', function() {
            // Remove previous selection
            options.forEach(opt => opt.classList.remove('selected'));
            
            // Add selection to clicked option
            this.classList.add('selected');
            selectedOption = this.querySelector('input[type="radio"]');
            
            // Enable submit button
            submitBtn.disabled = false;
        });
    });
    
    // Submit button handler
    if (submitBtn) {
        submitBtn.addEventListener('click', function(e) {
            e.preventDefault();
            
            if (selectedOption) {
                // Stop timer
                clearInterval(timerInterval);
                
                // Submit the form
                quizForm.submit();
            }
        });
    }
    
    // Timer function
    function startTimer() {
        timerInterval = setInterval(function() {
            timeLeft--;
            timerElement.textContent = timeLeft;
            
            // Update timer color based on time left
            if (timeLeft <= 5) {
                timerElement.style.color = 'var(--danger-color)';
            } else if (timeLeft <= 10) {
                timerElement.style.color = 'var(--warning-color)';
            }
            
            // Time's up - auto submit
            if (timeLeft <= 0) {
                clearInterval(timerInterval);
                
                // Create a hidden input to indicate timeout
                const timeoutInput = document.createElement('input');
                timeoutInput.type = 'hidden';
                timeoutInput.name = 'timeout';
                timeoutInput.value = 'true';
                quizForm.appendChild(timeoutInput);
                
                // Submit the form
                quizForm.submit();
            }
        }, 1000);
    }
}

// Result page animations
function initResultPage() {
    const scoreCircle = document.querySelector('.score-circle');
    const scorePercentage = document.querySelector('.score-percentage');
    const scoreText = document.querySelector('.score-text');
    const wrongAnswers = document.querySelectorAll('.wrong-answer-item');
    
    // Animate score circle
    if (scoreCircle) {
        const score = parseInt(scorePercentage.textContent);
        const circumference = 2 * Math.PI * 45; // radius is 45px
        const offset = circumference - (score / 100) * circumference;
        
        // Set initial state
        scoreCircle.style.strokeDasharray = `${circumference} ${circumference}`;
        scoreCircle.style.strokeDashoffset = circumference;
        
        // Animate after a short delay
        setTimeout(() => {
            scoreCircle.style.transition = 'stroke-dashoffset 1s ease-in-out';
            scoreCircle.style.strokeDashoffset = offset;
        }, 300);
    }
    
    // Animate score percentage
    if (scorePercentage) {
        const targetScore = parseInt(scorePercentage.textContent);
        let currentScore = 0;
        const increment = targetScore / 50;
        
        const scoreInterval = setInterval(() => {
            currentScore += increment;
            if (currentScore >= targetScore) {
                currentScore = targetScore;
                clearInterval(scoreInterval);
            }
            scorePercentage.textContent = Math.round(currentScore);
        }, 30);
    }
    
    // Animate wrong answers
    if (wrongAnswers.length > 0) {
        wrongAnswers.forEach((item, index) => {
            item.style.opacity = '0';
            item.style.transform = 'translateY(20px)';
            
            setTimeout(() => {
                item.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
                item.style.opacity = '1';
                item.style.transform = 'translateY(0)';
            }, 500 + (index * 200));
        });
    }
}

// History page functionality
function initHistoryPage() {
    const testCards = document.querySelectorAll('.test-card');
    const modal = document.querySelector('.modal');
    const closeModal = document.querySelector('.close-modal');
    
    // Test card click handler
    testCards.forEach(card => {
        card.addEventListener('click', function() {
            const testId = this.dataset.testId;
            const score = this.dataset.score;
            const date = this.dataset.date;
            const totalQuestions = this.dataset.totalQuestions;
            const wrongAnswers = this.dataset.wrongAnswers;
            
            // Populate modal content
            document.querySelector('.modal-test-id').textContent = testId;
            document.querySelector('.modal-score').textContent = `${score} / ${totalQuestions}`;
            document.querySelector('.modal-date').textContent = date;
            document.querySelector('.modal-wrong-answers').textContent = wrongAnswers;
            
            // Show modal
            modal.style.display = 'block';
        });
    });
    
    // Close modal handler
    if (closeModal) {
        closeModal.addEventListener('click', function() {
            modal.style.display = 'none';
        });
    }
    
    // Close modal when clicking outside
    if (modal) {
        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                modal.style.display = 'none';
            }
        });
    }
}

// Utility functions
function showNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Show notification with animation
    setTimeout(() => {
        notification.classList.add('show');
    }, 100);
    
    // Remove notification after 3 seconds
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// Progress bar animation
function animateProgressBar(element, targetProgress) {
    let currentProgress = 0;
    const increment = targetProgress / 50;
    
    const progressInterval = setInterval(() => {
        currentProgress += increment;
        if (currentProgress >= targetProgress) {
            currentProgress = targetProgress;
            clearInterval(progressInterval);
        }
        element.style.width = `${currentProgress}%`;
    }, 30);
}

// Export functions for use in other files
window.showNotification = showNotification;
window.animateProgressBar = animateProgressBar;