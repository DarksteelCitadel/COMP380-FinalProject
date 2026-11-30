# COMP380 Final Project – ResumeAI

AI-based resume & job description skill matching tool.

## How to Run Locally

1. **Install dependencies** (from the project root):
   ```bash
   pip install -r src/requirements.txt
   ```

2. **Start the local server**:
   ```bash
   python src/server.py
   ```
   *(The first run will download the `all-MiniLM-L6-v2` model, which may take a few seconds.)*

3. **Open the app in your browser**:
   Go to **http://127.0.0.1:5000**

4. **Use the app**:
   - Upload a resume (`.pdf`, `.txt`, or `.docx`)
   - Paste a job description
   - Click **Analyze Match** (the full JSON output also prints in your terminal)

---

## Adding the AI Review

The UI has an **AI Review** section (`#aiReview`) ready to display feedback text. To populate it, include an `"ai_review"` string field in the JSON returned by `analyze_resume()` in `src/semantic_matching.py` (or in `src/server.py`):

```python
result["ai_review"] = "Your AI-generated feedback here..."
```
