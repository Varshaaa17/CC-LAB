import os
import re
import json
from typing import List
from bs4 import BeautifulSoup
from pdfminer.high_level import extract_text as pdf_extract_text
from docx import Document


def read_text_from_file(path: str) -> str:
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext == '.pdf':
            return pdf_extract_text(path)
        if ext == '.docx':
            doc = Document(path)
            return '\n'.join(p.text for p in doc.paragraphs)
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()
    except Exception:
        return ''


def clean_text(text: str) -> str:
    text = BeautifulSoup(text, 'html.parser').get_text(separator=' ')
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def load_json(path: str, default):
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default
