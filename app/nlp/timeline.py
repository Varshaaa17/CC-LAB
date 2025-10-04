import re
from datetime import datetime
from typing import List, Dict
from .utils import clean_text, read_text_from_file

DATE_PATTERNS = [
    r'(\b\d{4}\b)',  # year only
    r'(\b\w+\s+\d{4}\b)',  # Month YYYY
    r'(\b\d{1,2}/\d{4}\b)',  # mm/yyyy
]

ROLE_TITLES = [
    'intern', 'engineer', 'developer', 'manager', 'lead', 'scientist', 'analyst', 'consultant', 'architect', 'student', 'researcher', 'assistant'
]

MONTHS = {m.lower(): i for i, m in enumerate(['January','February','March','April','May','June','July','August','September','October','November','December'], start=1)}


def parse_date(token: str):
    token = token.strip()
    m = re.match(r'^(\d{1,2})/(\d{4})$', token)
    if m:
        return datetime(int(m.group(2)), int(m.group(1)), 1)
    m = re.match(r'^(\w+)\s+(\d{4})$', token)
    if m:
        month = MONTHS.get(m.group(1).lower(), 1)
        return datetime(int(m.group(2)), month, 1)
    m = re.match(r'^(\d{4})$', token)
    if m:
        return datetime(int(m.group(1)), 1, 1)
    return None


def extract_timeline(path: str) -> Dict:
    # Use robust reader for pdf/docx/txt
    text = clean_text(read_text_from_file(path))
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    events = []
    for line in lines:
        for pattern in DATE_PATTERNS:
            for found in re.findall(pattern, line):
                date = parse_date(found)
                if date:
                    # crude role detection
                    role = None
                    for t in ROLE_TITLES:
                        if t in line.lower():
                            role = t
                            break
                    events.append({'date': date.isoformat(), 'text': line[:200], 'role_hint': role})
    # sort
    events.sort(key=lambda e: e['date'])
    return {'events': events}
