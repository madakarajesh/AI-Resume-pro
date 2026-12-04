from flask import Flask, render_template, request
import pdfplumber
import os
import re

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def extract_resume_text(pdf_path):

    text = ""

    with pdfplumber.open(pdf_path) as pdf:

        for page in pdf.pages:

            page_text = page.extract_text()

            if page_text:
                text += page_text + " "

    return text


def extract_keywords(text):

    words = re.findall(
        r'\b[A-Za-z][A-Za-z+#.]{2,25}\b',
        text.lower()
    )

    stop_words = {
        "the", "and", "for", "with", "are", "you",
        "your", "this", "that", "from", "have",
        "has", "will", "our", "job", "role",
        "looking", "candidate", "required",
        "years", "year", "experience",
        "must", "should", "good", "strong",
        "knowledge", "skills"
    }

    keywords = []

    for word in words:

        if word not in stop_words:
            keywords.append(word)

    return list(set(keywords))


def calculate_score(jd_skills, resume_skills):

    matched_skills = list(
        set(jd_skills) & set(resume_skills)
    )

    missing_skills = list(
        set(jd_skills) - set(resume_skills)
    )

    if len(jd_skills) == 0:
        score = 0
    else:
        score = round(
            (len(matched_skills) / len(jd_skills)) * 100,
            2
        )

    return score, matched_skills, missing_skills


def get_rating(score):

    if score >= 90:
        return "Excellent"

    elif score >= 75:
        return "Very Good"

    elif score >= 60:
        return "Good"

    elif score >= 40:
        return "Average"

    else:
        return "Poor"


@app.route("/")
def home():

    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    job_title = request.form["job_title"]

    company_name = request.form["company_name"]

    job_description = request.form["job_description"]

    resume = request.files["resume"]

    filepath = os.path.join(
        UPLOAD_FOLDER,
        resume.filename
    )

    resume.save(filepath)

    resume_text = extract_resume_text(filepath)

    jd_skills = extract_keywords(job_description)

    resume_skills = extract_keywords(resume_text)

    score, matched_skills, missing_skills = calculate_score(
        jd_skills,
        resume_skills
    )

    rating = get_rating(score)
    review = generate_review(
    score,
    missing_skills
)

    return render_template(
    "index.html",
    score=score,
    rating=rating,
    matched_skills=matched_skills,
    missing_skills=missing_skills,
    review=review,
    job_title=job_title,
    company_name=company_name
)
def generate_review(score, missing_skills):

    reviews = []

    if score >= 80:
        reviews.append("Your resume is strongly aligned with the job requirements.")

    elif score >= 60:
        reviews.append("Your resume matches many requirements but needs improvement.")

    else:
        reviews.append("Your resume needs significant improvements for this role.")

    if len(missing_skills) > 0:

        reviews.append(
            "Consider adding these skills if you have experience with them: "
            + ", ".join(missing_skills[:10])
        )

    reviews.append(
        "Add measurable achievements and project outcomes."
    )

    reviews.append(
        "Include certifications relevant to the role."
    )

    reviews.append(
        "Ensure your resume contains relevant keywords from the job description."
    )

    return reviews


if __name__ == "__main__":
    app.run(debug=True)
