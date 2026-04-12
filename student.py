import os
from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from models import db, PlacementDrive, Application

student_bp = Blueprint('student', __name__)

def is_student():
    return current_user.is_authenticated and current_user.role == 'student'

@student_bp.before_request
def require_student():
    if not is_student():
        flash('Student access required.', 'danger')
        return redirect(url_for('auth.login'))

@student_bp.route('/dashboard')
def dashboard():
    drives = PlacementDrive.query.filter_by(status='Approved').all()

    my_apps = Application.query.filter_by(
        student_id=current_user.student_profile.id
    ).all()

    applied_ids = []
    for a in my_apps:
        applied_ids.append(a.drive_id)

    available = []
    for d in drives:
        if d.id not in applied_ids:
            available.append(d)

    return render_template(
        'student/dashboard.html',
        available_drives=available,
        applications=my_apps,
        student=current_user.student_profile
    )

@student_bp.route('/apply/<int:drive_id>')
def apply_drive(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)

    if drive.status != 'Approved':
        flash('Not open.', 'danger')
        return redirect(url_for('student.dashboard'))

    existing = Application.query.filter_by(
        student_id=current_user.student_profile.id,
        drive_id=drive_id
    ).first()

    if existing:
        flash('Already applied.', 'warning')
        return redirect(url_for('student.dashboard'))

    new_app = Application(
        student_id=current_user.student_profile.id,
        drive_id=drive_id
    )

    db.session.add(new_app)
    db.session.commit()

    flash('Applied.', 'success')

    return redirect(url_for('student.dashboard'))

@student_bp.route('/profile', methods=['GET', 'POST'])
def profile():
    student = current_user.student_profile
    if request.method == 'POST':
        student.name = request.form.get('name')
        student.contact = request.form.get('contact')

        if 'resume' in request.files:
            file = request.files['resume']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                
                # save to static/uploads
                file.save(os.path.join(current_app.config['UPLOAD_FOLDER'], filename))
                student.resume_filename = filename

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('student.profile'))

    return render_template('student/profile.html', student=student)

@student_bp.route('/history')
def history():
    applications = Application.query.filter_by(student_id=current_user.student_profile.id).all()
    return render_template('student/history.html', applications=applications)
