
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename
from PyPDF2 import PdfReader
import os
import re

app = Flask(__name__)

UPLOAD_FOLDER = "upload"
ALLOWED_EXTENSIONS = {"pdf"}

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# Extract text from PDF
def extract_resume_text(file_path):
    text = ""

    reader = PdfReader(file_path)

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


# Detect resume information
def analyze_resume(text):

    text_lower = text.lower()

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    # Email detection
    email_match = re.search(
        r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}',
        text
    )

    email = email_match.group(0) if email_match else "Not found"

    # Phone number detection
    phone_pattern = (
        r'(?<!\d)(?:\+91[\s-]?)?'
        r'(?:[6-9]\d{9}|[6-9]\d{4}[\s-]\d{5})'
        r'(?!\d)'
    )

    phone_match = re.search(phone_pattern, text)

    phone = phone_match.group(0) if phone_match else "Not found"

    # Name detection
    name = "Not found"

    excluded_names = [
        "resume",
        "curriculum vitae",
        "profile",
        "education",
        "experience",
        "skills",
        "projects",
        "your name",
        "name",
        "student",
        "school name",
        "contact",
        "personal information"
    ]

    for line in lines[:10]:

        cleaned_line = line.strip()

        if cleaned_line.lower() in excluded_names:
            continue

        if "@" in cleaned_line:
            continue

        if re.search(r'\d', cleaned_line):
            continue

        if "|" in cleaned_line:
            continue

        if len(cleaned_line.split()) > 4:
            continue

        if re.fullmatch(r"[A-Za-z .'-]+", cleaned_line):

            if len(cleaned_line) < 3:
                continue

            name = cleaned_line
            break

    # Technical skills
    technical_skills = [
        "Python",
        "Java",
        "C++",
        "C",
        "SQL",
        "HTML",
        "CSS",
        "JavaScript",
        "React",
        "Flask",
        "Django",
        "Spring Boot",
        "MySQL",
        "MongoDB",
        "AWS",
        "Git",
        "Machine Learning",
        "Data Science",
        "Power BI",
        "Excel"
    ]

    # Soft skills
    soft_skills = [
        "Communication",
        "Teamwork",
        "Leadership",
        "Problem Solving",
        "Time Management",
        "Adaptability",
        "Creativity",
        "Critical Thinking"
    ]

    found_technical = []

    for skill in technical_skills:

        pattern = (
            r'\b' + re.escape(skill.lower()) + r'\b'
        )

        if re.search(pattern, text_lower):
            found_technical.append(skill)

    found_soft = []

    for skill in soft_skills:

        if skill.lower() in text_lower:
            found_soft.append(skill)

    # Combined skills
    skills = found_technical + found_soft

    # Education detection
    education = []

    education_pattern = (
        r'\b(bachelor|master|degree|b\.?tech|b\.?e\.?|'
        r'm\.?tech|m\.?e\.?|bca|mca|diploma|'
        r'high school diploma|sslc|hsc|'
        r'undergraduate|postgraduate|graduation)\b'
    )

    for line in lines:

        if re.search(
            education_pattern,
            line,
            re.IGNORECASE
        ):
            education.append(line)

    # Resume sections
    section_keywords = {
        "Profile": [
            "profile",
            "summary",
            "objective",
            "about me"
        ],

        "Education": [
            "education",
            "academic qualification"
        ],

        "Skills": [
            "skills",
            "technical skills"
        ],

        "Projects": [
            "projects",
            "project experience"
        ],

        "Experience": [
            "experience",
            "work experience"
        ],

        "Certifications": [
            "certification",
            "certificates"
        ],

        "Achievements": [
            "achievements",
            "awards"
        ]
    }

    found_sections = []

    for section, keywords in section_keywords.items():

        if any(
            re.search(
                r'\b' + re.escape(keyword) + r'\b',
                text_lower
            )
            for keyword in keywords
        ):
            found_sections.append(section)

    missing_sections = [
        section
        for section in section_keywords
        if section not in found_sections
    ]

    # Recommended skills
    recommended_skills = [
        "Python",
        "Java",
        "SQL",
        "Problem Solving",
        "Git",
        "HTML",
        "CSS"
    ]

    missing_skills = [
        skill
        for skill in recommended_skills
        if skill.lower() not in text_lower
    ]

    # Resume score
    score = 0

    if name != "Not found":
        score += 10

    if email != "Not found":
        score += 10

    if phone != "Not found":
        score += 10

    score += min(len(found_technical) * 5, 25)

    score += min(len(found_sections) * 5, 35)

    score = min(score, 100)

    # Suggested job roles
    job_roles = []

    if any(
        skill in found_technical
        for skill in ["Python", "Flask", "Django"]
    ):
        job_roles.append("Python Developer")

    if any(
        skill in found_technical
        for skill in ["Java", "Spring Boot"]
    ):
        job_roles.append("Java Developer")

    if any(
        skill in found_technical
        for skill in [
            "HTML",
            "CSS",
            "JavaScript",
            "React"
        ]
    ):
        job_roles.append("Web Developer")

    if any(
        skill in found_technical
        for skill in [
            "SQL",
            "Power BI",
            "Excel",
            "Data Science"
        ]
    ):
        job_roles.append("Data Analyst")

    if "Machine Learning" in found_technical:
        job_roles.append("Machine Learning Trainee")

    if not job_roles:
        job_roles.append("Software Trainee")

    # Improvement suggestions
    suggestions = []

    if name == "Not found":
        suggestions.append("Add your full name.")

    if email == "Not found":
        suggestions.append("Add a valid email address.")

    if phone == "Not found":
        suggestions.append("Add a valid mobile number.")

    if missing_skills:
        suggestions.append(
            "Develop relevant skills: "
            + ", ".join(missing_skills)
        )

    if "Certifications" in missing_sections:
        suggestions.append(
            "Include relevant course certificates."
        )

    if "Projects" in missing_sections:
        suggestions.append(
            "Add academic or personal projects."
        )

    if "Experience" in missing_sections:
        suggestions.append(
            "Include internship, volunteer or work experience if available."
        )

    if not suggestions:
        suggestions.append(
            "Keep updating your resume with new skills and achievements."
        )

    # Professional tips
    tips = [
        "Use a clear and professional resume format.",
        "Keep your resume information accurate and updated.",
        "Mention your technical skills and project experience.",
        "Use action words to describe your achievements.",
        "Check spelling and grammar before submitting."
    ]

    return {
        "name": name,
        "email": email,
        "phone": phone,
        "skills": skills,
        "technical_skills": found_technical,
        "soft_skills": found_soft,
        "education": education,
        "score": score,
        "job_roles": job_roles,
        "missing_skills": missing_skills,
        "missing_sections": missing_sections,
        "suggestions": suggestions,
        "tips": tips
    }


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Analyze uploaded resume
@app.route("/analyze", methods=["POST"])
def analyze():

    uploaded_file = (
        request.files.get("resume")
        or request.files.get("file")
    )

    if uploaded_file is None or uploaded_file.filename == "":
        return "Please select a PDF file."

    if not uploaded_file.filename.lower().endswith(".pdf"):
        return "Only PDF files are allowed."

    filename = secure_filename(uploaded_file.filename)

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    try:
        uploaded_file.save(file_path)

        resume_text = extract_resume_text(file_path)

        if not resume_text.strip():
            return (
                "No readable text found. "
                "Please upload a text-based PDF."
            )

        result = analyze_resume(resume_text)

        return render_template(
            "result.html",
            filename=filename,
            result=result,
            resume_text=resume_text
        )

    except Exception as e:
        return f"Error analyzing resume: {str(e)}"


if __name__ == "__main__":
    app.run(debug=True)
