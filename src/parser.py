import re
import json
import pdfplumber

# Starter skills list — easy to expand later
COMMON_SKILLS = [
    "python", "java", "c++", "c#", "javascript", "typescript", "html", "css",
    "sql", "mysql", "postgresql", "mongodb", "sqlite", "react", "node.js",
    "django", "flask", "fastapi", "git", "github", "docker", "aws", "azure",
    "linux", "excel", "power bi", "tableau", "machine learning", "nlp",
    "data analysis", "cybersecurity", "networking", "rest api", "agile",
    "scrum", "communication", "leadership", "problem solving", "teamwork",
    "project management"
]


def extract_text_from_pdf(file_path_or_obj) -> str:
    """Extracts raw text from a PDF file path or uploaded file object."""
    text_pages = []
    with pdfplumber.open(file_path_or_obj) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_pages.append(page_text)
    return "\n".join(text_pages)


def clean_text(raw_text: str) -> str:
    """Removes extra whitespace, weird line breaks, and noise."""
    if not raw_text:
        return ""
    text = raw_text.replace("\r", " ").replace("\n", " ")
    text = re.sub(r"[^\w\s\+\#\.\-/,]", " ", text)  # keep C++, C#, Node.js, etc.
    text = re.sub(r"\s+", " ", text).strip()
    return text


def extract_skills(cleaned_text: str, skills_list=COMMON_SKILLS) -> list:
    """Finds matching skills from the text using whole-word matching."""
    text_lower = cleaned_text.lower()
    found = []
    for skill in skills_list:
        pattern = r"(?<!\w)" + re.escape(skill.lower()) + r"(?!\w)"
        if re.search(pattern, text_lower):
            found.append(skill)
    return sorted(set(found))


def parse_resume_and_job(resume_source, job_description_raw: str, is_pdf: bool = True) -> dict:
    """
    Main function for d and Gurnoor to call.
    Returns a dictionary (JSON-ready) with cleaned text and extracted skills.
    """
    if is_pdf:
        raw_resume = extract_text_from_pdf(resume_source)
    else:
        # Fallback if a plain text resume is passed
        raw_resume = resume_source if isinstance(resume_source, str) else resume_source.read().decode("utf-8")

    cleaned_resume = clean_text(raw_resume)
    cleaned_jd = clean_text(job_description_raw)

    return {
        "resume_text": cleaned_resume,
        "job_description_text": cleaned_jd,
        "resume_skills": extract_skills(cleaned_resume),
        "job_skills": extract_skills(cleaned_jd),
    }


# Quick test when you run: python src/parser.py
if __name__ == "__main__":
    sample_resume = "Experienced in Python, SQL, Power BI, and Git. Strong problem solving."
    sample_jd = "Looking for a developer with Python, SQL, Docker, AWS, and React skills."

    result = parse_resume_and_job(sample_resume, sample_jd, is_pdf=False)
    print(json.dumps(result, indent=2))