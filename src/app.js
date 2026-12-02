// File handling + renders the JSON your backend returns.
//
// Backend endpoint expected: POST /api/analyze
//   Body: FormData with keys  →  'resume' (file), 'job_description' (string)
//   Response: the JSON structure from analyze_resume() in semantic_matching.py

const fileInput = document.getElementById('fileInput');
const dropzone = document.getElementById('dropzone');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const removeFile = document.getElementById('removeFile');
const jobDesc = document.getElementById('jobDesc');
const charCount = document.getElementById('charCount');
const analyzeBtn = document.getElementById('analyzeBtn');
const errorMsg = document.getElementById('errorMsg');
const results = document.getElementById('results');
const resultsPlaceholder = document.getElementById('resultsPlaceholder');
const resultsContent = document.getElementById('resultsContent');

let hasFile = false;
let hasText = false;

function checkReady() {
  analyzeBtn.disabled = !(hasFile && hasText);
}

// ── File input ──────────────────────────────────────────────
function setFile(file) {
  if (!file) return;
  fileName.textContent = file.name;
  fileInfo.classList.remove('hidden');
  hasFile = true;
  checkReady();
}

function clearFile() {
  fileInput.value = '';
  fileInfo.classList.add('hidden');
  hasFile = false;
  checkReady();
  resultsContent.classList.add('hidden');
  resultsPlaceholder.classList.remove('hidden');
  errorMsg.classList.add('hidden');
}

fileInput.addEventListener('change', () => {
  if (fileInput.files[0]) setFile(fileInput.files[0]);
});

dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('drag-over'); });
dropzone.addEventListener('dragleave', () => dropzone.classList.remove('drag-over'));
dropzone.addEventListener('drop', e => {
  e.preventDefault();
  dropzone.classList.remove('drag-over');
  if (e.dataTransfer.files[0]) setFile(e.dataTransfer.files[0]);
});

removeFile.addEventListener('click', clearFile);

// ── Textarea ────────────────────────────────────────────────
jobDesc.addEventListener('input', () => {
  const len = jobDesc.value.trim().length;
  charCount.textContent = `${len.toLocaleString()} character${len !== 1 ? 's' : ''}`;
  hasText = len > 0;
  checkReady();
});

// ── Analyze ─────────────────────────────────────────────────
analyzeBtn.addEventListener('click', async () => {
  errorMsg.classList.add('hidden');
  resultsContent.classList.add('hidden');
  resultsPlaceholder.classList.remove('hidden');
  analyzeBtn.disabled = true;
  analyzeBtn.textContent = 'Analyzing…';

  try {
    const form = new FormData();
    form.append('resume', fileInput.files[0]);
    form.append('job_description', jobDesc.value);

    const res = await fetch('/api/analyze', { method: 'POST', body: form });

    if (!res.ok) {
      let msg = `Server error: ${res.status}`;
      try {
        const errData = await res.json();
        if (errData.error) msg = errData.error;
      } catch (_) { }
      throw new Error(msg);
    }

  const data = await res.json();

console.log("FULL API RESPONSE:", data);
console.log("AI REVIEW RESPONSE:", data.ai_review);

renderResults(data);

  } catch (err) {
    errorMsg.textContent = `Error: ${err.message}`;
    errorMsg.classList.remove('hidden');
  } finally {
    analyzeBtn.textContent = 'Analyze Match';
    analyzeBtn.disabled = false;
  }
});

// ── Render results ───────────────────────────────────────────
function renderResults(data) {
  const m = data.matching_results;
  const p = data.parsing_results;

  // Score circle
  const pct = m.match_percentage;
  document.getElementById('scoreNum').textContent = pct + '%';
  const circle = document.getElementById('scoreCircle');
  circle.className = 'score-circle ' + scoreClass(pct);

  // Counts
  document.getElementById('countMatched').textContent = m.total_matched_skills;
  document.getElementById('countPartial').textContent = m.total_partial_skills;
  document.getElementById('countMissing').textContent = m.total_missing_skills;
  document.getElementById('countTotal').textContent = m.total_required_skills;

  // Breakdown table
  const tbody = document.getElementById('breakdownBody');
  tbody.innerHTML = m.requirement_details.map(r => `
    <tr>
      <td>${r.requirement}</td>
      <td><span class="status-badge ${r.status}">${capitalize(r.status)}</span></td>
      <td>${r.resume_evidence ?? '–'}</td>
      <td class="sim-col">
        <div class="sim-bar-wrap">
          <div class="sim-bar" style="width:${Math.round(r.similarity * 100)}%"></div>
        </div>
        <span>${(r.similarity * 100).toFixed(0)}%</span>
      </td>
    </tr>`).join('');

  // Resume skill tags
  const tagList = document.getElementById('resumeSkills');
  tagList.innerHTML = p.resume_skills.length
    ? p.resume_skills.map(s => `<span class="tag">${s}</span>`).join('')
    : '<span class="hint">No skills detected.</span>';

  // AI Review (written by classmate's AI review module)
  const aiReviewEl = document.getElementById('aiReview');
  const reviewText = (data.ai_review ?? m.ai_review ?? '').trim();
  if (reviewText) {
    aiReviewEl.textContent = reviewText;
  } else {
    aiReviewEl.innerHTML = '<span class="hint">AI review and feedback will appear here…</span>';
  }

  resultsPlaceholder.classList.add('hidden');
  resultsContent.classList.remove('hidden');
}

function scoreClass(pct) {
  if (pct >= 70) return 'high';
  if (pct >= 40) return 'mid';
  return 'low';
}

function capitalize(s) {
  return s.charAt(0).toUpperCase() + s.slice(1);
}
