import re
from sklearn.feature_extraction.text import TfidfVectorizer

SKILLS = [
    "Python", "Java", "C", "C++", "SQL", "MySQL",
    "HTML", "CSS", "JavaScript", "React",
    "Node.js", "Flask", "Django", "Spring Boot",
    "Machine Learning", "Deep Learning",
    "Data Structures", "Algorithms",
    "Communication", "Cloud Computing",
    "Git", "GitHub", "NLP", "DBMS"
]


def find_skills(text):
    found = []

    for skill in SKILLS:
        pattern = r'(?<!\w)' + re.escape(skill) + r'(?!\w)'

        if re.search(pattern, text, re.IGNORECASE):
            found.append(skill)

    return found


def analyze_resume(resume_text, job_description):

    if not resume_text.strip() or not job_description.strip():
        raise ValueError("Resume and job description cannot be empty")

    vectorizer = TfidfVectorizer(stop_words="english")

    vectors = vectorizer.fit_transform([
        resume_text,
        job_description
    ])

    row1 = vectors[0]
    row2 = vectors[1]

    dot = row1.multiply(row2).sum()
    norm1 = (row1.multiply(row1).sum()) ** 0.5
    norm2 = (row2.multiply(row2).sum()) ** 0.5

    if norm1 == 0 or norm2 == 0:
        score = 0
    else:
        score = (dot / (norm1 * norm2)) * 100

    resume_skills = find_skills(resume_text)
    job_skills = find_skills(job_description)

    missing = [
        skill for skill in job_skills
        if skill not in resume_skills
    ]

    return {
        "score": round(float(score), 2),
        "skills": resume_skills,
        "missing": missing
    }