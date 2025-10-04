from flask import Blueprint, render_template, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
from ..nlp.pipeline import rank_resumes_for_job

recruiter_bp = Blueprint('recruiter', __name__, template_folder='../templates')

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@recruiter_bp.route('/dashboard', methods=['GET'])
@login_required
def dashboard():
    if getattr(current_user, 'role', None) != 'recruiter':
        return render_template('unauthorized.html'), 403
    return render_template('recruiter_dashboard.html')

@recruiter_bp.route('/rank', methods=['POST'])
@login_required
def rank():
    if getattr(current_user, 'role', None) != 'recruiter':
        return render_template('unauthorized.html'), 403

    jd_file = request.files.get('job_description')
    resume_files = request.files.getlist('resumes')
    if not jd_file or not resume_files:
        return render_template('recruiter_dashboard.html', error='Please upload JD and resumes')
    if not allowed_file(jd_file.filename) or not all(allowed_file(f.filename) for f in resume_files):
        return render_template('recruiter_dashboard.html', error='Unsupported file format')

    upload_dir = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_dir, exist_ok=True)
    jd_path = os.path.join(upload_dir, secure_filename(jd_file.filename))
    jd_file.save(jd_path)

    resume_paths = []
    for f in resume_files:
        path = os.path.join(upload_dir, secure_filename(f.filename))
        f.save(path)
        resume_paths.append(path)

    ranking = rank_resumes_for_job(resume_paths, jd_path)
    return render_template('recruiter_results.html', ranking=ranking)
