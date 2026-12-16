// Resume step (templates/screens/resume.html): drag-and-drop upload and the "5 quick questions" form.
// A file, not an inline script, so the Content-Security-Policy can block inline scripts (core/middleware.py).
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('resume-input');
const fileInfo = document.getElementById('file-info');
const uploadBtn = document.getElementById('upload-btn');
const fileName = document.getElementById('file-name');
const fileSize = document.getElementById('file-size');

// No upload box once a member has used their uploads
if (dropZone) {
  dropZone.addEventListener('click', () => fileInput.click());
  dropZone.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fileInput.click(); }
  });
  dropZone.addEventListener('dragover', e => { e.preventDefault(); dropZone.classList.add('border-bcn-green', 'bg-bcn-leaf/10'); });
  dropZone.addEventListener('dragleave', () => { dropZone.classList.remove('border-bcn-green', 'bg-bcn-leaf/10'); });
  dropZone.addEventListener('drop', e => {
    e.preventDefault();
    dropZone.classList.remove('border-bcn-green', 'bg-bcn-leaf/10');
    if (e.dataTransfer.files[0]) { fileInput.files = e.dataTransfer.files; showFile(e.dataTransfer.files[0]); }
  });
  fileInput.addEventListener('change', e => { if (e.target.files[0]) showFile(e.target.files[0]); });
}

function showFile(file) {
  // Say so before a big file uploads, not after
  const err = document.getElementById('file-error');
  if (file.size > 5 * 1024 * 1024) {
    err.textContent = 'This file is bigger than 5 MB. Choose a smaller PDF or .docx.';
    err.classList.remove('hidden');
    fileInput.value = '';
    return;
  }
  err.classList.add('hidden');
  fileName.textContent = file.name;
  fileSize.textContent = Math.round(file.size / 1024) + ' KB';
  fileInfo.classList.remove('hidden');
  uploadBtn.classList.remove('hidden');
  document.getElementById('upload-extras').classList.remove('hidden');
  dropZone.classList.add('hidden');
  document.getElementById('choose-again')?.focus();
}

function showManual() {
  document.getElementById('upload-section').classList.add('hidden');
  document.getElementById('manual-section').classList.remove('hidden');
}
function showUpload() {
  document.getElementById('manual-section').classList.add('hidden');
  document.getElementById('upload-section').classList.remove('hidden');
}
function toggleNoExperience() {
  const none = document.getElementById('no-experience').checked;
  document.getElementById('years-field').classList.toggle('hidden', none);
}

document.getElementById('choose-again')?.addEventListener('click', () => fileInput.click());
document.getElementById('show-manual')?.addEventListener('click', showManual);
document.getElementById('show-upload')?.addEventListener('click', showUpload);
document.getElementById('no-experience').addEventListener('change', toggleNoExperience);
toggleNoExperience();
if (document.getElementById('manual-section').hasAttribute('data-start-open')) showManual();

// While the file uploads, say what is happening instead of leaving a still button (design check, 2026-12-12)
const uploadForm = document.getElementById('upload-form');
const uploadSteps = document.getElementById('upload-steps');
if (uploadForm && uploadSteps) {
  const label = uploadBtn.textContent;
  uploadForm.addEventListener('submit', () => {
    uploadBtn.textContent = 'Reading your resume…';
    uploadSteps.classList.remove('hidden');
  });
  // Back button: show the form as it was
  window.addEventListener('pageshow', () => { uploadBtn.textContent = label; uploadSteps.classList.add('hidden'); });
}
