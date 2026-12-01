
import os
from anthropic import Anthropic
from dotenv import load_dotenv

# Locate the main project folder
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Load the API key from the main project's .env file
ENV_PATH = os.path.join(BASE_DIR, ".env")
load_dotenv(ENV_PATH, override=True)

# Check whether the API key is available
api_key = os.getenv("ANTHROPIC_API_KEY")

print("ENV FILE EXISTS:", os.path.exists(ENV_PATH), flush=True)
print("CLAUDE API KEY DETECTED:", bool(api_key), flush=True)

# Initialize Claude
client = Anthropic(api_key=api_key) if api_key else None


def generate_ai_feedback(matching_results, parsing_results):

    """Generate AI-powered resume and job matching feedback."""

    if client is None:
        print("ERROR: Claude API key was not detected.", flush=True)
        return "AI feedback unavailable: API key not detected. Check your .env file."

    prompt = f"""
You are an AI career advisor.

Analyze the following resume and job matching results.

MATCHING RESULTS:
{matching_results}

RESUME PARSING RESULTS:
{parsing_results}

Provide feedback using these headings:

1. Overall Assessment
2. Candidate Strengths
3. Missing Skills and Skill Gaps
4. Areas for Improvement
5. Actionable Recommendations

IMPORTANT:
- Use only the information provided.
- Do not invent qualifications or experience.
- Explain matched and missing requirements clearly.
- Give practical recommendations.
- Use simple, professional English.
- Do not make hiring decisions.
"""

    try:
        print(">>> SENDING REQUEST TO CLAUDE API <<<", flush=True)

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1200,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        # Extract text from the response
        ai_review = "\n".join(
            block.text
            for block in response.content
            if getattr(block, "type", None) == "text"
        ).strip()

        if not ai_review:
            print("ERROR: Claude returned no text.", flush=True)
            return "Claude returned an empty response. Please try again."

        print(">>> CLAUDE AI FEEDBACK GENERATED SUCCESSFULLY <<<", flush=True)

        return ai_review

    except Exception as exc:

        print(">>> CLAUDE API ERROR <<<", flush=True)
        print("ERROR TYPE:", type(exc).__name__, flush=True)
        print("ERROR DETAILS:", str(exc), flush=True)

        return "AI feedback could not be generated. Please check the server terminal for the error."
