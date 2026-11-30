import io
import json
import os
from flask import Flask, jsonify, request, send_from_directory

from semantic_matching import analyze_resume

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(__name__, static_folder=BASE_DIR, static_url_path="")


@app.route("/")
def index():
    return send_from_directory(BASE_DIR, "index.html")


@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    if "resume" not in request.files:
        return jsonify({"error": "No resume file provided."}), 400

    resume_file = request.files["resume"]
    job_description = request.form.get("job_description", "").strip()

    if not resume_file.filename:
        return jsonify({"error": "Empty resume filename."}), 400
    if not job_description:
        return jsonify({"error": "Job description cannot be empty."}), 400

    ext = os.path.splitext(resume_file.filename)[1].lower()
    raw_bytes = resume_file.read()

    try:
        if ext == ".pdf":
            result = analyze_resume(io.BytesIO(raw_bytes), job_description, is_pdf=True)
        elif ext == ".txt":
            text = raw_bytes.decode("utf-8", errors="replace")
            result = analyze_resume(text, job_description, is_pdf=False)
        elif ext == ".docx":
            try:
                import docx
            except ImportError:
                return jsonify({"error": "DOCX support requires python-docx. Please upload a PDF or TXT file."}), 400
            doc = docx.Document(io.BytesIO(raw_bytes))
            text = "\n".join(p.text for p in doc.paragraphs)
            result = analyze_resume(text, job_description, is_pdf=False)
        else:
            return jsonify({"error": f"Unsupported file type '{ext}'. Please upload a PDF, DOCX, or TXT file."}), 400
    except Exception as exc:
        return jsonify({"error": f"Failed to analyze resume: {exc}"}), 500

    print("\n--- Analysis Result ---")
    print(json.dumps(result, indent=2))
    return jsonify(result)


if __name__ == "__main__":
    print("Starting local ResumeAI server at http://127.0.0.1:5000")
    app.run(host="127.0.0.1", port=5000, debug=False)
