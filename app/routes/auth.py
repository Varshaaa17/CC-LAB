from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, login_user, logout_user, login_required, UserMixin, current_user

auth_bp = Blueprint('auth', __name__)
login_manager = LoginManager()
login_manager.login_view = 'auth.login'

# Simple in-memory users for demo purposes
USERS = {
    'candidate@example.com': {'password': 'password', 'role': 'candidate'},
    'recruiter@example.com': {'password': 'password', 'role': 'recruiter'},
}

class User(UserMixin):
    def __init__(self, id_, role):
        self.id = id_
        self.role = role

@login_manager.user_loader
def load_user(user_id):
    # user_id is email
    if user_id in USERS:
        role = USERS[user_id]['role']
        return User(user_id, role)
    return None

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = USERS.get(email)
        if user and user['password'] == password:
            login_user(User(email, user['role']))
            flash('Logged in successfully.', 'success')
            if user['role'] == 'candidate':
                return redirect(url_for('candidate.dashboard'))
            else:
                return redirect(url_for('recruiter.dashboard'))
        flash('Invalid credentials', 'danger')
    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
