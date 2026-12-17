import os
import pymysql

from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

from resume_parser import extract_text, extract_name, extract_email
from analyzer import analyze_resume

load_dotenv()

app = Flask(__name__)

app.config["UPLOAD_FOLDER"] = "uploads"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf", "docx"}


def get_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        cursorclass=pymysql.cursors.DictCursor
    )


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    if "resume" not in request.files:
        return "Resume file is missing", 400

    file = request.files["resume"]
    job_description = request.form.get(
        "job_description", ""
    ).strip()

    if not file or file.filename == "":
        return "Please select a resume", 400

    if not allowed_file(file.filename):
        return "Only PDF and DOCX files are allowed", 400

    if not job_description:
        return "Please enter a job description", 400

    filename = secure_filename(file.filename)

    if not filename:
        return "Invalid filename", 400

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"], filename
    )

    file.save(file_path)

    try:
        resume_text = extract_text(file_path)

        if not resume_text.strip():
            raise ValueError("No readable text found in resume")

        candidate_name = extract_name(resume_text)
        candidate_email = extract_email(resume_text)

        result = analyze_resume(
            resume_text, job_description
        )

        skills = ", ".join(result["skills"])
        missing = ", ".join(result["missing"])

        connection = get_connection()

        try:
            with connection.cursor() as cursor:
                sql = """
                INSERT INTO resume_records
                (candidate_name, email, resume_filename,
                 extracted_skills, job_description,
                 matching_score, missing_skills)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """

                cursor.execute(sql, (
                    candidate_name,
                    candidate_email,
                    filename,
                    skills,
                    job_description,
                    result["score"],
                    missing
                ))

            connection.commit()

        finally:
            connection.close()

        return render_template(
            "result.html",
            name=candidate_name,
            email=candidate_email,
            score=result["score"],
            skills=result["skills"],
            missing=result["missing"]
        )

    except Exception as e:
        app.logger.exception("Resume analysis failed")
        return f"Analysis failed: {str(e)}", 500


if __name__ == "__main__":
    app.run(debug=True)