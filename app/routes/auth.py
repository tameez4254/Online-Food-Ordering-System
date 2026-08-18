from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from ..helpers import query_db, execute_db, User

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('home.index'))
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        confirm = request.form.get('confirm_password', '')

        if not all([name, email, password]):
            flash('Name, email and password are required.', 'danger')
            return render_template('auth/register.html')
        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register.html')
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('auth/register.html')

        existing = query_db('SELECT id FROM users WHERE email = ?', [email], one=True)
        if existing:
            flash('Email already registered. Please log in.', 'warning')
            return redirect(url_for('auth.login'))

        pw_hash = generate_password_hash(password)
        uid = execute_db(
            'INSERT INTO users (name, email, password_hash, phone, address) VALUES (?,?,?,?,?)',
            [name, email, pw_hash, phone, address]
        )
        row = query_db('SELECT * FROM users WHERE id = ?', [uid], one=True)
        user = User(row)
        login_user(user)
        flash(f'Welcome, {name}! Your account has been created.', 'success')
        return redirect(url_for('home.index'))

    return render_template('auth/register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home.index'))
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'

        row = query_db('SELECT * FROM users WHERE email = ?', [email], one=True)
        if row and check_password_hash(row['password_hash'], password):
            user = User(row)
            login_user(user, remember=remember)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.name}!', 'success')
            return redirect(next_page or url_for('home.index'))
        flash('Invalid email or password.', 'danger')

    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home.index'))

@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()
        lat = request.form.get('latitude')
        lng = request.form.get('longitude')
        execute_db(
            'UPDATE users SET name=?, phone=?, address=?, latitude=?, longitude=? WHERE id=?',
            [name, phone, address, lat or None, lng or None, current_user.id]
        )
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('auth.profile'))
    return render_template('auth/profile.html', user=current_user)
