from typing import Dict, List
import re
from .utils import read_text_from_file, clean_text

BAD_FORMATTING = [
    r'\t{2,}',  # too many tabs
    r'\.{5,}',  # long dot leaders
]

BANNED_ELEMENTS = [
    'photo', 'image', 'picture', 'headshot'
]

SECTION_HEADERS = [
    'education', 'experience', 'work experience', 'skills', 'projects', 'certifications', 'summary', 'contact'
]


def ats_screening(resume_path: str, jd_path: str = None) -> Dict:
    text = read_text_from_file(resume_path)
    raw = clean_text(text)
    warnings: List[str] = []

    # formatting issues
    for pat in BAD_FORMATTING:
        if re.search(pat, raw):
            warnings.append('Potential formatting issue detected')

    # sections presence
    missing_sections = [s for s in SECTION_HEADERS if s not in raw.lower()]

    # keyword alignment
    jd_keywords = []
    if jd_path:
        jd_text = clean_text(read_text_from_file(jd_path)).lower()
        words = set(w for w in re.findall(r'[a-zA-Z]{3,}', jd_text))
        jd_keywords = sorted(list(words))[:200]
        missing_keywords = [w for w in jd_keywords if w not in raw.lower()]
    else:
        missing_keywords = []

    return {
        'warnings': warnings,
        'missing_sections': missing_sections,
        'missing_keywords': missing_keywords[:50],
    }
