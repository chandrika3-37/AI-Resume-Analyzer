import pdfplumber
from docx import Document
import re


def extract_text(file_path):
    text = ""

    if file_path.lower().endswith(".pdf"):
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""

    elif file_path.lower().endswith(".docx"):
        doc = Document(file_path)
        for paragraph in doc.paragraphs:
            text += paragraph.text + "\n"

    else:
        raise ValueError("Only PDF and DOCX files are supported")

    return text


def extract_email(text):
    emails = re.findall(
        r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}', text
    )
    return emails[0] if emails else "Not Found"


def extract_name(text):
    for line in text.splitlines():
        line = line.strip()
        if line and "@" not in line and len(line) < 60:
            return line
    return "Unknown"