
import io
import json
import os

from flask import Flask, jsonify, request, send_from_directory

from semantic_matching import analyze_resume
from ai_feedback import generate_ai_feedback


# --------------------------------------------------
# PROJECT CONFIGURATION
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    static_folder=BASE_DIR,
    static_url_path=""
)


# --------------------------------------------------
# HOMEPAGE
# --------------------------------------------------

@app.route("/")
def index():

    print(
        ">>> RESUMEAI HOMEPAGE REQUEST RECEIVED <<<",
        flush=True
    )

    return send_from_directory(BASE_DIR, "index.html")


# --------------------------------------------------
# RESUME ANALYSIS API
# --------------------------------------------------

@app.route("/api/analyze", methods=["POST"])
def api_analyze():

    print("\n>>> UPDATED SERVER.PY IS RECEIVING THE REQUEST <<<",
          flush=True)

    try:

        # STEP 1: CHECK UPLOADED RESUME

        resume_file = request.files.get("resume")

        if resume_file is None:
            return jsonify({
                "error": "No resume file provided."
            }), 400

        if not resume_file.filename:
            return jsonify({
                "error": "Empty resume filename."
            }), 400

        # STEP 2: GET JOB DESCRIPTION

        job_description = request.form.get(
            "job_description", ""
        ).strip()

        if not job_description:
            return jsonify({
                "error": "Job description cannot be empty."
            }), 400

        # STEP 3: READ RESUME FILE

        ext = os.path.splitext(
            resume_file.filename
        )[1].lower()

        raw_bytes = resume_file.read()

        print("Uploaded file:", resume_file.filename, flush=True)
        print("File extension:", ext, flush=True)

        # STEP 4: EXTRACT AND ANALYZE RESUME

        if ext == ".pdf":

            result = analyze_resume(
                io.BytesIO(raw_bytes),
                job_description,
                is_pdf=True
            )

        elif ext == ".txt":

            text = raw_bytes.decode(
                "utf-8",
                errors="replace"
            )

            result = analyze_resume(
                text,
                job_description,
                is_pdf=False
            )

        elif ext == ".docx":

            try:
                import docx

            except ImportError:

                return jsonify({
                    "error": (
                        "DOCX support requires python-docx. "
                        "Please upload a PDF or TXT file."
                    )
                }), 400

            document = docx.Document(
                io.BytesIO(raw_bytes)
            )

            text = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

            result = analyze_resume(
                text,
                job_description,
                is_pdf=False
            )

        else:

            return jsonify({
                "error": (
                    f"Unsupported file type '{ext}'. "
                    "Please upload a PDF, DOCX, or TXT file."
                )
            }), 400

        # STEP 5: VERIFY ANALYSIS RESULT

        if not isinstance(result, dict):

            raise TypeError(
                "Resume analysis did not return a valid dictionary."
            )

        print(
            "\n>>> RESUME ANALYSIS COMPLETED SUCCESSFULLY <<<",
            flush=True
        )

        matching_results = result.get(
            "matching_results", {}
        )

        parsing_results = result.get(
            "parsing_results", {}
        )

        # STEP 6: GENERATE CLAUDE AI FEEDBACK

        print(
            "\n>>> GENERATING CLAUDE AI FEEDBACK <<<",
            flush=True
        )

        ai_review = generate_ai_feedback(
            matching_results,
            parsing_results
        )

        # STEP 7: ENSURE AI REVIEW IS INCLUDED

        if not isinstance(ai_review, str) or not ai_review.strip():

            ai_review = (
                "AI feedback could not be generated. "
                "Please check your Claude API configuration "
                "and try again."
            )

        result["ai_review"] = ai_review.strip()

        print(
            "\n>>> AI REVIEW GENERATED SUCCESSFULLY <<<",
            flush=True
        )

        # STEP 8: FINAL API RESPONSE DIAGNOSTICS

        print(
            "\n--- FINAL API RESPONSE CHECK ---",
            flush=True
        )

        print(
            "RESULT KEYS:",
            list(result.keys()),
            flush=True
        )

        print(
            "AI REVIEW VALUE:",
            result.get("ai_review"),
            flush=True
        )

        print(
            "AI REVIEW EXISTS:",
            "ai_review" in result,
            flush=True
        )

        # STEP 9: DISPLAY FINAL RESULT

        print(
            "\n--- COMPLETE ANALYSIS RESULT ---",
            flush=True
        )

        print(
            json.dumps(result, indent=2, ensure_ascii=False),
            flush=True
        )

        # STEP 10: SEND RESULT TO FRONTEND

        print(
            "\n>>> SENDING RESPONSE TO RESUMEAI WEBSITE <<<",
            flush=True
        )

        return jsonify(result), 200

    except Exception as exc:

        print(
            "\n!!! RESUME ANALYSIS ERROR !!!",
            flush=True
        )

        print(
            str(exc),
            flush=True
        )

        app.logger.exception(
            "An error occurred during resume analysis."
        )

        return jsonify({
            "error": f"Failed to analyze resume: {str(exc)}"
        }), 500


# --------------------------------------------------
# START LOCAL FLASK SERVER
# --------------------------------------------------

if __name__ == "__main__":

    print(
        "\n========================================",
        flush=True
    )

    print(
        "       RESUMEAI SERVER STARTING",
        flush=True
    )

    print(
        "========================================",
        flush=True
    )

    print(
        "Server file:",
        __file__,
        flush=True
    )

    print(
        "Starting local ResumeAI server at "
        "http://127.0.0.1:5000",
        flush=True
    )

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
