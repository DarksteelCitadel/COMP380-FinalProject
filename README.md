# COMP380 Final Project – ResumeAI
 
An explainable AI tool that matches a resume against a job description. Upload a resume, paste a job posting, and ResumeAI shows an overall match percentage, a requirement-by-requirement skill breakdown, the skills detected in the resume, and an AI-written review with feedback.
 
## How It Works
 
1. **Parsing** (`parser.py`, `semantic_matching.py`): Text is extracted from the resume (PDF, DOCX, or TXT), cleaned, and scanned for skills using a technical skills list.
2. **Semantic matching** (`semantic_matching.py`): Each job requirement is compared to the resume's skills using Sentence-BERT embeddings (`all-MiniLM-L6-v2`) and cosine similarity. Requirements are labeled:
   - **Matched** (similarity ≥ 0.68)
   - **Partial** (similarity ≥ 0.40)
   - **Missing** (below 0.40)
3. **Scoring**: Match % = (matched + 0.5 × partial) ÷ total required skills × 100.
4. **AI review** (`ai_feedback.py`): The computed results are sent to the Claude API, which writes a short plain-language review (assessment, strengths, gaps, and recommendations). It is generated only after scoring, so the feedback stays grounded in the real results.
5. **Frontend** (`index.html`, `app.js`, `styles.css`): Displays everything in a two-panel dashboard.
 
## Project Structure
 
```
src/
├── server.py             # Flask server and /api/analyze endpoint
├── semantic_matching.py  # Skill extraction, embeddings, scoring
├── parser.py             # Standalone text/skill parsing helpers
├── ai_feedback.py        # Claude API feedback generation
├── index.html            # Frontend page
├── app.js                # Frontend logic
├── styles.css            # Styling
├── requirements.txt      # Python dependencies
└── .env                  # Your API key (you create this, see below)
```
 
## How to Run Locally
 
### 1. Install dependencies
 
From the project root:
 
```bash
pip install -r src/requirements.txt
```
 
### 2. Add your Claude API key
 
The AI Review feature needs an Anthropic API key. Create a file named `.env` **inside the `src/` folder** (next to `ai_feedback.py`) containing:
 
```
ANTHROPIC_API_KEY=your_api_key_here
```
 
- Replace `your_api_key_here` with your own key from the [Anthropic Console](https://console.anthropic.com/).
- No quotes or spaces around the `=`.
- Do **not** commit `.env` to Git or share it. Anyone with the key can use your account.
- The `.env` file is not included in the project ZIP, so each person running the project must create their own.
 
If no key is found, the app still runs and the skill matching works, but the AI Review section will show a message that feedback is unavailable.
 
### 3. Start the local server
 
```bash
python src/server.py
```
 
The first run downloads the `all-MiniLM-L6-v2` model, which may take a few seconds. On startup, the terminal prints whether the `.env` file and API key were detected.
 
### 4. Open the app in your browser
 
Go to **http://127.0.0.1:5000**
 
### 5. Use the app
 
1. Upload a resume (`.pdf`, `.docx`, or `.txt`)
2. Paste the job description
3. Click **Analyze Match**
 
The results panel will show the match score, skill breakdown, detected resume skills, and the AI review. The full JSON output also prints in the terminal for debugging.
 
## Troubleshooting
 
| Problem | Likely cause and fix |
|---|---|
| AI Review says "API key not detected" | The `.env` file is missing, is not in the `src/` folder, or the variable name is not exactly `ANTHROPIC_API_KEY`. Restart the server after fixing it. |
| AI Review says "could not be generated" | The API call failed (invalid key, no credits, or no internet). Check the server terminal for the error details. |
| "Unsupported file type" error | Only `.pdf`, `.docx`, and `.txt` are supported. Older `.doc` files will be rejected, so save the resume as `.docx` or PDF. |
| Skills list looks incomplete | Skills are detected from a fixed list (`COMMON_SKILLS` in `semantic_matching.py`). Add terms there to detect more. |
| Port 5000 already in use | Close the other program using the port, or change the `port` value at the bottom of `server.py`. |
 
## Limitations
 
- Skill detection is limited to the predefined technical skills list, so skills outside it will not be recognized.
- The match score is based on skills only; experience and education are not scored.
- The tool is meant to support, not replace, human judgment. The AI review does not make hiring decisions.
 
