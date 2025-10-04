from typing import List, Dict, Tuple
from .utils import clean_text, load_json
import re

try:
    import spacy
    try:
        _nlp = spacy.load('en_core_web_sm')
    except Exception:
        _nlp = spacy.blank('en')
    SPACY_AVAILABLE = True
except ImportError:
    spacy = None
    _nlp = None
    SPACY_AVAILABLE = False

# A minimal fallback skill lexicon; replace/expand via data file
FALLBACK_SKILLS = {
    'python', 'java', 'c++', 'javascript', 'typescript', 'react', 'node', 'flask', 'django',
    'sql', 'nosql', 'mongodb', 'postgresql', 'aws', 'azure', 'gcp', 'docker', 'kubernetes',
    'nlp', 'spacy', 'transformers', 'pytorch', 'tensorflow', 'scikit-learn', 'sklearn',
    'pandas', 'numpy', 'matplotlib', 'plotly', 'spark', 'hadoop', 'airflow', 'mlops',
    'communication', 'leadership', 'teamwork', 'problem solving', 'agile', 'scrum'
}

DATA_SKILLS = set([s.lower() for s in load_json('/workspace/data/skills.json', [])])


def _simple_tokens(text: str) -> List[str]:
    words = re.findall(r'[a-zA-Z][a-zA-Z+.#-]{1,}', text.lower())
    return words


def extract_skills(text: str, extra_skills: List[str] = None) -> List[str]:
    normalized = clean_text(text).lower()
    if SPACY_AVAILABLE and _nlp is not None:
        doc = _nlp(normalized)
        tokens = set([
            (t.lemma_.lower() if t.lemma_ else t.text.lower())
            for t in doc if (not t.is_stop and t.is_alpha and len(t.text) > 1)
        ])
    else:
        tokens = set(_simple_tokens(normalized))
    lexicon = set([s.lower() for s in (extra_skills or [])]) | FALLBACK_SKILLS | DATA_SKILLS
    skills = sorted(list(tokens & lexicon))
    return skills


def compute_skill_overlap(resume_text: str, jd_text: str) -> Dict[str, List[str]]:
    resume_skills = set(extract_skills(resume_text))
    jd_skills = set(extract_skills(jd_text))
    matched = sorted(list(resume_skills & jd_skills))
    missing = sorted(list(jd_skills - resume_skills))
    extra = sorted(list(resume_skills - jd_skills))
    return {
        'matched_skills': matched,
        'missing_skills': missing,
        'extra_skills': extra,
    }
