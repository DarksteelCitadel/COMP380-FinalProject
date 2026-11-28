
import re
import json
import pdfplumber

from sentence_transformers import SentenceTransformer, util



# 1. COMMON SKILLS


# Starter skills list from Harsh's parser.
# This can be expanded as the project develops.

COMMON_SKILLS = [
    "python", "java", "c++", "c#", "javascript", "typescript",
    "html", "css", "sql", "mysql", "postgresql", "mongodb",
    "sqlite", "react", "node.js", "django", "flask", "fastapi",
    "git", "github", "docker", "aws", "azure", "linux",
    "excel", "power bi", "tableau", "machine learning", "nlp",
    "data analysis", "cybersecurity", "networking", "rest api",
    "agile", "scrum", "communication", "leadership",
    "problem solving", "teamwork", "project management"
]



# 2. SEMANTIC MATCHING MODEL


# Loads the model once when the program starts.
# It converts text into numerical embeddings.

model = SentenceTransformer("all-MiniLM-L6-v2")


# Common abbreviations and alternative terms.
# This helps the model recognize common variations.

ALIASES = {
    "ml": "machine learning",
    "ai": "artificial intelligence",
    "nlp": "natural language processing",
    "js": "javascript",
    "aws": "amazon web services",
    "c++": "c++",
    "c#": "c#"
}



# 3. PDF TEXT EXTRACTION


def extract_text_from_pdf(file_path_or_obj) -> str:
    """
    Extracts text from a PDF file path or uploaded file object.
    """

    text_pages = []

    with pdfplumber.open(file_path_or_obj) as pdf:

        for page in pdf.pages:

            page_text = page.extract_text()

            if page_text:
                text_pages.append(page_text)

    return "\n".join(text_pages)



# 4. TEXT CLEANING


def clean_text(raw_text: str) -> str:
    """
    Removes extra whitespace, line breaks, and unnecessary noise.
    """

    if not raw_text:
        return ""

    text = raw_text.replace("\r", " ")
    text = text.replace("\n", " ")

    # Preserve programming-related characters.
    text = re.sub(
        r"[^\w\s\+\#\.\-/,]",
        " ",
        text
    )

    text = re.sub(r"\s+", " ", text).strip()

    return text



# 5. SKILL EXTRACTION


def extract_skills(
    cleaned_text: str,
    skills_list=COMMON_SKILLS
) -> list:
    """
    Finds skills from the text using whole-word matching.
    """

    text_lower = cleaned_text.lower()

    found = []

    for skill in skills_list:

        pattern = (
            r"(?<!\w)"
            + re.escape(skill.lower())
            + r"(?!\w)"
        )

        if re.search(pattern, text_lower):
            found.append(skill)

    return sorted(set(found))



# 6. RESUME AND JOB DESCRIPTION PARSING


def parse_resume_and_job(
    resume_source,
    job_description_raw: str,
    is_pdf: bool = True
) -> dict:
    
    """
    Parses a resume and job description.

    Resume can be:
    - A PDF file path or uploaded PDF file object
    - Plain text when is_pdf=False

    Returns a dictionary containing:
    - Cleaned resume text
    - Cleaned job description text
    - Extracted resume skills
    - Extracted job skills
    """

    if is_pdf:

        raw_resume = extract_text_from_pdf(
            resume_source
        )

    else:

        if isinstance(resume_source, str):

            raw_resume = resume_source

        else:

            raw_resume = (
                resume_source.read()
                .decode("utf-8")
            )

    cleaned_resume = clean_text(raw_resume)

    cleaned_jd = clean_text(
        job_description_raw
    )

    return {
        "resume_text": cleaned_resume,
        "job_description_text": cleaned_jd,
        "resume_skills": extract_skills(
            cleaned_resume
        ),
        "job_skills": extract_skills(
            cleaned_jd
        )
    }


# 7. SKILL NORMALIZATION


def normalize_skill(skill: str) -> str:
    """
    Converts common abbreviations into standard terms.
    """

    skill = skill.lower().strip()

    return ALIASES.get(skill, skill)



# 8. SEMANTIC MATCHING


def match_resume_to_job(
    parser_result: dict
) -> dict:
    """
    Compares resume skills against job requirements.

    Uses Sentence Transformers and cosine similarity
    to identify semantically similar skills.

    Returns:
    - Matched skills
    - Partially matched skills
    - Missing skills
    - Similarity scores
    - Resume evidence
    - Overall match percentage
    """

    # Obtain the skills extracted by Harsh's parser.

    resume_skills = parser_result.get(
        "resume_skills", []
    )

    job_skills = parser_result.get(
        "job_skills", []
    )

    # Normalize the skills before comparison.

    resume_skills = [
        normalize_skill(skill)
        for skill in resume_skills
    ]

    job_skills = [
        normalize_skill(skill)
        for skill in job_skills
    ]

    # Remove duplicates while preserving order.

    resume_skills = list(
        dict.fromkeys(resume_skills)
    )

    job_skills = list(
        dict.fromkeys(job_skills)
    )

    # --------------------------------------------------------
    # Handle empty job requirements
    # --------------------------------------------------------

    if not job_skills:

        return {
            "matched_skills": [],
            "partially_matched_skills": [],
            "missing_skills": [],
            "total_required_skills": 0,
            "total_matched_skills": 0,
            "total_partial_skills": 0,
            "total_missing_skills": 0,
            "match_percentage": 0,
            "requirement_details": []
        }

    # --------------------------------------------------------
    # Handle empty resume skills
    # --------------------------------------------------------

    if not resume_skills:

        return {
            "matched_skills": [],
            "partially_matched_skills": [],
            "missing_skills": job_skills,
            "total_required_skills": len(job_skills),
            "total_matched_skills": 0,
            "total_partial_skills": 0,
            "total_missing_skills": len(job_skills),
            "match_percentage": 0,
            "requirement_details": [
                {
                    "requirement": skill,
                    "status": "missing",
                    "similarity": 0,
                    "resume_evidence": None
                }
                for skill in job_skills
            ]
        }

    # --------------------------------------------------------
    # Convert resume skills into embeddings
    # --------------------------------------------------------

    resume_embeddings = model.encode(
        resume_skills,
        convert_to_tensor=True
    )

    # Convert job requirements into embeddings.

    job_embeddings = model.encode(
        job_skills,
        convert_to_tensor=True
    )

    # --------------------------------------------------------
    # Calculate cosine similarity
    # --------------------------------------------------------

    similarity_matrix = util.cos_sim(
        job_embeddings,
        resume_embeddings
    )

    matched = []
    partial = []
    missing = []

    requirement_details = []

    # --------------------------------------------------------
    # Compare each job requirement
    # --------------------------------------------------------

    for index, requirement in enumerate(job_skills):

        similarities = similarity_matrix[index]

        # Find the closest resume skill.

        best_index = similarities.argmax().item()

        best_score = similarities[
            best_index
        ].item()

        evidence = resume_skills[
            best_index
        ]

        # Initial thresholds.
        # These should be tested and adjusted.

        if best_score >= 0.70:

            status = "matched"

            matched.append(requirement)

        elif best_score >= 0.50:

            status = "partial"

            partial.append(requirement)

        else:

            status = "missing"

            missing.append(requirement)

        # Store detailed results for Gurnoor.

        requirement_details.append({

            "requirement": requirement,

            "status": status,

            "similarity": round(
                best_score,
                3
            ),

            "resume_evidence": evidence

        })

    # --------------------------------------------------------
    # Calculate overall match percentage
    # --------------------------------------------------------

    total_required = len(job_skills)

    # Full match = 1 point
    # Partial match = 0.5 points
    # Missing match = 0 points

    score = (
        len(matched)
        + 0.5 * len(partial)
    ) / total_required * 100

    # --------------------------------------------------------
    # Return matching results
    # --------------------------------------------------------

    return {

        "matched_skills": matched,

        "partially_matched_skills": partial,

        "missing_skills": missing,

        "total_required_skills": total_required,

        "total_matched_skills": len(matched),

        "total_partial_skills": len(partial),

        "total_missing_skills": len(missing),

        "match_percentage": round(
            score,
            2
        ),

        "requirement_details": requirement_details

    }



# 9. COMPLETE RESUME MATCHING PIPELINE


def analyze_resume(
    resume_source,
    job_description_raw: str,
    is_pdf: bool = True
) -> dict:
    """
    Runs the complete process:

    1. Extract resume text
    2. Clean resume and job description
    3. Extract skills
    4. Perform semantic matching
    5. Return all results in one dictionary
    """

    # Run Harsh's parsing component.

    parser_result = parse_resume_and_job(
        resume_source,
        job_description_raw,
        is_pdf
    )

    # Run the semantic matching component.

    matching_result = match_resume_to_job(
        parser_result
    )

    # Combine the results.

    return {

        "parsing_results": parser_result,

        "matching_results": matching_result

    }



# 10. TESTING


if __name__ == "__main__":

    # Example resume text.

    sample_resume = """
    Experienced in Python, SQL, Power BI, and Git.
    Strong problem solving and teamwork skills.
    """

    # Example job description.

    sample_job_description = """
    Looking for a developer with Python, SQL,
    Docker, AWS, React, and machine learning skills.
    """

    # Run the complete pipeline using plain text.

    result = analyze_resume(
        sample_resume,
        sample_job_description,
        is_pdf=False
    )

    # Print the complete results as JSON.

    print(
        json.dumps(
            result,
            indent=4
        )
    )
