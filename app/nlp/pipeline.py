from typing import Dict, List
import numpy as np
from .utils import read_text_from_file, clean_text
from .skills import compute_skill_overlap, extract_skills
from .embeddings import EmbeddingService
from .fairness import neutralize_for_matching

_embedding_service: EmbeddingService = None

def get_embedding_service() -> EmbeddingService:
    global _embedding_service
    if _embedding_service is None:
        _embedding_service = EmbeddingService()
    return _embedding_service


def compute_semantic_similarity(a: str, b: str) -> float:
    svc = get_embedding_service()
    a_vec = svc.encode([clean_text(neutralize_for_matching(a))])[0]
    b_vec = svc.encode([clean_text(neutralize_for_matching(b))])[0]
    return float(np.dot(a_vec, b_vec))


def analyze_candidate_against_job(resume_path: str, jd_path: str) -> Dict:
    resume_text = clean_text(read_text_from_file(resume_path))
    jd_text = clean_text(read_text_from_file(jd_path))

    skills = compute_skill_overlap(resume_text, jd_text)
    semantic = compute_semantic_similarity(resume_text, jd_text)

    # weighted scoring
    skill_score = len(skills['matched_skills']) / max(1, len(skills['matched_skills']) + len(skills['missing_skills']))
    semantic_score = semantic
    total_score = round(100 * (0.6 * skill_score + 0.4 * semantic_score), 2)

    suggestions: List[str] = []
    if skills['missing_skills']:
        suggestions.append(f"Consider learning: {', '.join(skills['missing_skills'][:10])}")
    if total_score < 70:
        suggestions.append('Tailor your resume to highlight relevant achievements and keywords')

    return {
        'matched_skills': skills['matched_skills'],
        'missing_skills': skills['missing_skills'],
        'extra_skills': skills['extra_skills'],
        'semantic_similarity': round(semantic_score, 3),
        'skill_match': round(skill_score, 3),
        'match_score': total_score,
        'suggestions': suggestions,
    }

# Mock job library for reverse matching; can be replaced with DB
JOB_LIBRARY = [
    {
        'title': 'Data Scientist',
        'description': 'Python, statistics, machine learning, scikit-learn, pandas, SQL, visualization',
    },
    {
        'title': 'Machine Learning Engineer',
        'description': 'Python, deep learning, TensorFlow/PyTorch, MLOps, AWS, Kubernetes, CI/CD',
    },
    {
        'title': 'Full-Stack Developer',
        'description': 'JavaScript, React, Node.js, REST APIs, databases, AWS, CI/CD',
    },
]


def reverse_job_match(resume_path: str) -> List[Dict]:
    resume_text = clean_text(read_text_from_file(resume_path))
    results = []
    for job in JOB_LIBRARY:
        s = analyze_candidate_against_job_text(resume_text, job['description'])
        results.append({'title': job['title'], 'score': s['match_score']})
    results.sort(key=lambda x: x['score'], reverse=True)
    return results


def analyze_candidate_against_job_text(resume_text: str, jd_text: str) -> Dict:
    skills = compute_skill_overlap(resume_text, jd_text)
    semantic = compute_semantic_similarity(resume_text, jd_text)
    skill_score = len(skills['matched_skills']) / max(1, len(skills['matched_skills']) + len(skills['missing_skills']))
    total_score = round(100 * (0.6 * skill_score + 0.4 * semantic), 2)
    return {'match_score': total_score}


def rank_resumes_for_job(resume_paths: List[str], jd_path: str) -> List[Dict]:
    jd_text = clean_text(read_text_from_file(jd_path))
    ranking = []
    for p in resume_paths:
        resume_text = clean_text(read_text_from_file(p))
        res = analyze_candidate_against_job_text(resume_text, jd_text)
        ranking.append({'resume': p.split('/')[-1], 'score': res['match_score']})
    ranking.sort(key=lambda x: x['score'], reverse=True)
    return ranking
