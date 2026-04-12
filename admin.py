from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import db, User, Student, Company, PlacementDrive, Application

admin_bp = Blueprint('admin', __name__)

def is_admin():
    return current_user.is_authenticated and current_user.role == 'admin'

@admin_bp.before_request
def require_admin():
    if not is_admin():
        flash('Admin access required.', 'danger')
        return redirect(url_for('auth.login'))

@admin_bp.route('/dashboard')
def dashboard():
    total_students = Student.query.count()
    total_companies = Company.query.count()

    total_drives = PlacementDrive.query.count()
    total_apps = Application.query.count()

    pending_companies = User.query.filter_by(role='company', is_approved=False).count()
    pending_drives = PlacementDrive.query.filter_by(status='Pending').count()

    return render_template(
        'admin/dashboard.html',
        total_students=total_students,
        total_companies=total_companies,
        total_drives=total_drives,
        total_applications=total_apps,
        pending_companies=pending_companies,
        pending_drives=pending_drives
    )

@admin_bp.route('/companies')
def companies():
    search_text = request.args.get('search')

    if search_text:
        comps = Company.query.filter(Company.name.ilike('%' + search_text + '%')).all()
    else:
        comps = Company.query.all()

    return render_template('admin/companies.html', companies=comps)

@admin_bp.route('/companies/approve/<int:user_id>')
def approve_company(user_id):
    user = User.query.get_or_404(user_id)

    if user.role == 'company':
        user.is_approved = True
        db.session.commit()
        flash('Company approved.', 'success')

    return redirect(url_for('admin.companies'))

@admin_bp.route('/companies/reject_or_delete/<int:user_id>')
def reject_company(user_id):
    user = User.query.get_or_404(user_id)

    if user.role == 'company':
        db.session.delete(user)
        db.session.commit()
        flash('Company removed.', 'success')

    return redirect(url_for('admin.companies'))

@admin_bp.route('/companies/toggle_status/<int:user_id>')
def toggle_company_status(user_id):
    user = User.query.get_or_404(user_id)

    if user.role == 'company':

        if user.is_active:
            user.is_active = False
            status = "blacklisted"
        else:
            user.is_active = True
            status = "activated"

        db.session.commit()

        flash('Company ' + status, 'success')

    return redirect(url_for('admin.companies'))

@admin_bp.route('/students')
def students():
    search = request.args.get('search')

    if search:
        stds = Student.query.filter(
            (Student.name.ilike('%' + search + '%')) |
            (Student.contact.ilike('%' + search + '%'))
        ).all()
    else:
        stds = Student.query.all()

    return render_template('admin/students.html', students=stds)

@admin_bp.route('/students/toggle_status/<int:user_id>')
def toggle_student_status(user_id):
    user = User.query.get_or_404(user_id)

    if user.role == 'student':

        user.is_active = not user.is_active
        db.session.commit()

        flash('Student status changed.', 'success')

    return redirect(url_for('admin.students'))

@admin_bp.route('/students/delete/<int:user_id>')
def delete_student(user_id):
    user = User.query.get_or_404(user_id)

    if user.role == 'student':
        db.session.delete(user)
        db.session.commit()

    flash('Student deleted.', 'success')

    return redirect(url_for('admin.students'))

@admin_bp.route('/drives')
def drives():
    drives = PlacementDrive.query.all()
    return render_template('admin/drives.html', drives=drives)

@admin_bp.route('/drives/approve/<int:drive_id>')
def approve_drive(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)

    drive.status = 'Approved'
    db.session.commit()

    flash('Drive approved.', 'success')

    return redirect(url_for('admin.drives'))

@admin_bp.route('/drives/reject/<int:drive_id>')
def reject_drive(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)

    db.session.delete(drive)
    db.session.commit()

    flash('Drive removed.', 'success')

    return redirect(url_for('admin.drives'))

@admin_bp.route('/drives/applications')
def all_applications():
    apps = Application.query.all()
    return render_template('admin/applications.html', applications=apps)
