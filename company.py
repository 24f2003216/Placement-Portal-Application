from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import db, PlacementDrive, Application
from datetime import datetime

company_bp = Blueprint('company', __name__)

def is_company():
    return current_user.is_authenticated and current_user.role == 'company' and current_user.is_approved

@company_bp.before_request
def require_company():
    if not current_user.is_authenticated or current_user.role != 'company':
        flash('Login as company.', 'danger')
        return redirect(url_for('auth.login'))

    if not current_user.is_approved:
        flash('Not approved yet.', 'warning')
        return redirect(url_for('auth.login'))

@company_bp.route('/dashboard')
def dashboard():
    drives = PlacementDrive.query.filter_by(company_id=current_user.company_profile.id).all()
    apps_count = sum([len(d.applications) for d in drives])
    return render_template('company/dashboard.html', drives=drives, company=current_user.company_profile, apps_count=apps_count)

@company_bp.route('/drives/create', methods=['GET', 'POST'])
def create_drive():
    if request.method == 'POST':

        title = request.form.get('job_title')
        desc = request.form.get('job_description')
        elig = request.form.get('eligibility')

        deadline_str = request.form.get('deadline')

        if deadline_str:
            deadline = datetime.strptime(deadline_str, '%Y-%m-%dT%H:%M')
        else:
            deadline = datetime.now()

        drive = PlacementDrive(
            company_id=current_user.company_profile.id,
            job_title=title,
            job_description=desc,
            eligibility=elig,
            deadline=deadline,
            status='Pending'
        )

        db.session.add(drive)
        db.session.commit()

        flash('Drive created.', 'success')

        return redirect(url_for('company.dashboard'))

    return render_template('company/create_drive.html')

@company_bp.route('/drives/edit/<int:drive_id>', methods=['GET', 'POST'])
def edit_drive(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)
    if drive.company_id != current_user.company_profile.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('company.dashboard'))

    if request.method == 'POST':
        drive.job_title = request.form.get('job_title')
        drive.job_description = request.form.get('job_description')
        drive.eligibility = request.form.get('eligibility')
        deadline_str = request.form.get('deadline')
        
        if deadline_str:
            drive.deadline = datetime.strptime(deadline_str, '%Y-%m-%dT%H:%M')

        db.session.commit()
        flash('Drive updated successfully.', 'success')
        return redirect(url_for('company.dashboard'))

    return render_template('company/edit_drive.html', drive=drive)

@company_bp.route('/drives/delete/<int:drive_id>')
def delete_drive(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)
    if drive.company_id == current_user.company_profile.id:
        db.session.delete(drive)
        db.session.commit()
        flash('Placement drive deleted.', 'success')
    return redirect(url_for('company.dashboard'))

@company_bp.route('/drives/close/<int:drive_id>')
def close_drive(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)
    if drive.company_id == current_user.company_profile.id:
        drive.status = 'Closed'
        db.session.commit()
        flash('Placement drive marked as closed.', 'success')
    return redirect(url_for('company.dashboard'))

@company_bp.route('/applicants/<int:drive_id>')
def applicants(drive_id):
    drive = PlacementDrive.query.get_or_404(drive_id)
    if drive.company_id != current_user.company_profile.id:
        flash('Unauthorized.', 'danger')
        return redirect(url_for('company.dashboard'))

    return render_template('company/applicants.html', drive=drive, applications=drive.applications)

@company_bp.route('/applicants/update/<int:app_id>/<status>')
def update_application(app_id, status):
    app = Application.query.get_or_404(app_id)
    if app.drive.company_id == current_user.company_profile.id:
        if status in ['Shortlisted', 'Selected', 'Rejected']:
            app.status = status
            db.session.commit()
            flash(f'Application state updated to {status}.', 'success')
    return redirect(url_for('company.applicants', drive_id=app.drive_id))
