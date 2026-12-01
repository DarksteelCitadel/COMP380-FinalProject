import re
import json
import pdfplumber

# Focused technical, IT, systems, data, and development skills.
COMMON_SKILLS = [
    "python", "java", "c++", "c#", "javascript", "typescript", "html", "css",
    "sql", "mysql", "postgresql", "mongodb", "sqlite", "dax", "react",
    "node.js", "django", "flask", "fastapi", "git", "github", "docker",
    "kubernetes", "aws", "azure", "microsoft 365", "office 365",
    "windows server", "windows", "linux", "active directory",
    "microsoft entra id", "dns", "dhcp", "gpo", "vlans", "firewalls",
    "switching", "networking", "cybersecurity", "servicenow", "jira",
    "ticketing", "itsm", "troubleshoot", "ukg pro", "myschedule pro",
    "excel", "power bi", "tableau", "data analysis", "machine learning",
    "nlp", "rest api", "agile", "scrum"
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
    text = re.sub(r"[^\w\s\+\#\.\-/,]", " ", text)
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
    Returns a dictionary (JSON-ready) with cleaned text and extracted skills.
    """
    if is_pdf:
        raw_resume = extract_text_from_pdf(resume_source)
    else:
        raw_resume = resume_source if isinstance(resume_source, str) else resume_source.read().decode("utf-8")

    cleaned_resume = clean_text(raw_resume)
    cleaned_jd = clean_text(job_description_raw)

    return {
        "resume_text": cleaned_resume,
        "job_description_text": cleaned_jd,
        "resume_skills": extract_skills(cleaned_resume),
        "job_skills": extract_skills(cleaned_jd),
    }


if __name__ == "__main__":
    sample_resume = "Experienced in Python, SQL, Power BI, and Git."
    sample_jd = "Looking for a developer with Python, SQL, Docker, AWS, and React skills."

    result = parse_resume_and_job(sample_resume, sample_jd, is_pdf=False)
    print(json.dumps(result, indent=2))