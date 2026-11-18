// File handling + textarea validation
// Hook your backend into the analyzeBtn click handler below.

const fileInput = document.getElementById('fileInput');
const dropzone = document.getElementById('dropzone');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const removeFile = document.getElementById('removeFile');
const jobDesc = document.getElementById('jobDesc');
const charCount = document.getElementById('charCount');
const analyzeBtn = document.getElementById('analyzeBtn');
const results = document.getElementById('results');

let hasFile = false;
let hasText = false;

function checkReady() {
  analyzeBtn.disabled = !(hasFile && hasText);
}

// ── File input ──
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
  results.classList.add('hidden');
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

  // ── Job description textarea ──
  jobDesc.addEventListener('input', () => {
    const len = jobDesc.value.trim().length;
    charCount.textContent = `${len.toLocaleString()} character${len !== 1 ? 's' : ''}`;
    hasText = len > 0;
    checkReady();
  });

  // ── Analyze — replace body with your fetch() call ──
  analyzeBtn.addEventListener('click', () => {
    results.classList.remove('hidden');
    results.scrollIntoView({ behavior: 'smooth' });

    // TODO: send fileInput.files[0] + jobDesc.value to your backend
    // Example:
    // const form = new FormData();
    // form.append('resume', fileInput.files[0]);
    // form.append('job_description', jobDesc.value);
    // const res = await fetch('/api/analyze', { method: 'POST', body: form });
    // const data = await res.json();
    // renderResults(data);
  });
