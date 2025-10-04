from typing import Tuple
import re

# Simple fairness preprocessor: neutralize names and gendered terms from scoring inputs
# This does not remove content from output; only reduces bias in embeddings/scoring.

GENDERED_TERMS = {
    r'\bhe\b': 'they', r'\bshe\b': 'they', r'\bhim\b': 'them', r'\bher\b': 'them',
    r'\bhis\b': 'their', r'\bhers\b': 'theirs', r'\bmr\.?\b': '', r'\bmrs\.?\b': '', r'\bms\.?\b': ''
}

NAME_PREFIXES = [r'Name\s*:', r'Candidate\s*:', r'Contact\s*:', r'Address\s*:']


def neutralize_for_matching(text: str) -> str:
    lowered = text
    for pat, repl in GENDERED_TERMS.items():
        lowered = re.sub(pat, repl, lowered, flags=re.IGNORECASE)
    for pref in NAME_PREFIXES:
        lowered = re.sub(pref + r'.*?(\n|$)', '\n', lowered, flags=re.IGNORECASE)
    return lowered
