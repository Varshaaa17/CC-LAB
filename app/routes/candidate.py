from flask import Blueprint, render_template, request, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
import os
from ..nlp.pipeline import analyze_candidate_against_job, reverse_job_match
from ..nlp.timeline import extract_timeline
from ..nlp.ats import ats_screening

candidate_bp = Blueprint('candidate', __name__, template_folder='../templates')

ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@candidate_bp.route('/dashboard', methods=['GET'])
@login_required
def dashboard():
    if getattr(current_user, 'role', None) != 'candidate':
        return render_template('unauthorized.html'), 403
    return render_template('candidate_dashboard.html')

@candidate_bp.route('/analyze', methods=['POST'])
@login_required
def analyze():
    if getattr(current_user, 'role', None) != 'candidate':
        return render_template('unauthorized.html'), 403
    resume_file = request.files.get('resume')
    jd_file = request.files.get('job_description')
    if not resume_file or not jd_file:
        return render_template('candidate_dashboard.html', error='Please upload both files')
    if not (allowed_file(resume_file.filename) and allowed_file(jd_file.filename)):
        return render_template('candidate_dashboard.html', error='Unsupported file format')

    upload_dir = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_dir, exist_ok=True)
    resume_path = os.path.join(upload_dir, secure_filename(resume_file.filename))
    jd_path = os.path.join(upload_dir, secure_filename(jd_file.filename))
    resume_file.save(resume_path)
    jd_file.save(jd_path)

    result = analyze_candidate_against_job(resume_path, jd_path)
    ats = ats_screening(resume_path, jd_path)
    timeline = extract_timeline(resume_path)
    recommendations = reverse_job_match(resume_path)

    return render_template('candidate_results.html', result=result, ats=ats, timeline=timeline, recommendations=recommendations)
