from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Student, Company

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:

        if current_user.role == 'admin':
            return redirect(url_for('admin.dashboard'))

        if current_user.role == 'company':
            return redirect(url_for('company.dashboard'))

        if current_user.role == 'student':
            return redirect(url_for('student.dashboard'))


    if request.method == 'POST':

        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user:

            if check_password_hash(user.password, password):

                if not user.is_active:
                    flash('Account is blocked.', 'danger')
                    return redirect(url_for('auth.login'))

                if user.role == 'company' and not user.is_approved:
                    flash('Waiting for approval.', 'warning')
                    return redirect(url_for('auth.login'))

                login_user(user)

                if user.role == 'admin':
                    return redirect(url_for('admin.dashboard'))

                if user.role == 'company':
                    return redirect(url_for('company.dashboard'))

                if user.role == 'student':
                    return redirect(url_for('student.dashboard'))

            else:
                flash('Wrong password.', 'danger')
        else:
            flash('User not found.', 'danger')

    return render_template('auth/login.html')

@auth_bp.route('/register/student', methods=['GET', 'POST'])
def register_student():
    if request.method == 'POST':

        username = request.form.get('username')
        password = request.form.get('password')

        name = request.form.get('name')
        contact = request.form.get('contact')

        if User.query.filter_by(username=username).first():
            flash('Username already exists.', 'danger')
            return redirect(url_for('auth.register_student'))

        hashed = generate_password_hash(password)

        user = User(username=username, password=hashed, role='student', is_approved=True)

        db.session.add(user)
        db.session.flush()

        student = Student(user_id=user.id, name=name, contact=contact)

        db.session.add(student)
        db.session.commit()

        flash('Student registered.', 'success')

        return redirect(url_for('auth.login'))

    return render_template('auth/student_register.html')

@auth_bp.route('/register/company', methods=['GET', 'POST'])
def register_company():
    if request.method == 'POST':

        username = request.form.get('username')
        password = request.form.get('password')

        name = request.form.get('name')
        hr = request.form.get('hr_contact')
        website = request.form.get('website')

        if User.query.filter_by(username=username).first():
            flash('Username exists.', 'danger')
            return redirect(url_for('auth.register_company'))

        hashed = generate_password_hash(password)

        user = User(username=username, password=hashed, role='company', is_approved=False)

        db.session.add(user)
        db.session.flush()

        comp = Company(user_id=user.id, name=name, hr_contact=hr, website=website)

        db.session.add(comp)
        db.session.commit()

        flash('Company registered. Wait for approval.', 'success')

        return redirect(url_for('auth.login'))

    return render_template('auth/company_register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
