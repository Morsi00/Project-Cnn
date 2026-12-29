const $ = (id) => document.getElementById(id);
const dropZone = $('drop-zone'), fileInput = $('file-input'), analyzeBtn = $('analyze-btn');
const idleLabel = analyzeBtn.innerHTML;
let selected = null;

function showError(message) {
  $('error-box').textContent = message || '';
  $('error-box').classList.toggle('hidden', !message);
}

function reset() {
  selected = null;
  fileInput.value = '';
  $('preview-card').classList.add('hidden');
  showError();
}

function choose(file) {
  if (!file) return;
  reset();
  if (!['image/png', 'image/jpeg'].includes(file.type) || file.size > 20 * 1024 * 1024) {
    alert('Choose a PNG or JPG image up to 20 MB');
    return;
  }
  selected = file;
  const img = $('preview-img');
  img.onload = () => { $('meta-dims').textContent = `${img.naturalWidth} x ${img.naturalHeight} px`; };
  img.src = URL.createObjectURL(file);
  $('meta-filename').textContent = file.name;
  $('meta-size').textContent = (file.size / 1048576).toFixed(2) + ' MB';
  $('preview-card').classList.remove('hidden');
}

dropZone.addEventListener('click', (e) => { if (e.target !== fileInput) fileInput.click(); });
$('replace-btn').addEventListener('click', () => fileInput.click());
$('remove-btn').addEventListener('click', reset);
fileInput.addEventListener('change', () => choose(fileInput.files[0]));
dropZone.addEventListener('dragover', (e) => { e.preventDefault(); dropZone.classList.add('border-primary'); });
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('border-primary'));
dropZone.addEventListener('drop', (e) => {
  e.preventDefault();
  dropZone.classList.remove('border-primary');
  choose(e.dataTransfer.files[0]);
});

analyzeBtn.addEventListener('click', async () => {
  if (!selected) return;
  showError();
  analyzeBtn.disabled = true;
  analyzeBtn.textContent = 'Analyzing Scan...';
  const body = new FormData();
  body.append('image', selected);
  try {
    const res = await fetch('/api/inspection/analyze', { method: 'POST', body, signal: AbortSignal.timeout(60000) });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error);
    window.location.href = `/inspection/${data.inspection_id}`;
  } catch (err) {
    showError(`${err.message || 'Connection error'}. Press Analyze to retry.`);
    analyzeBtn.disabled = false;
    analyzeBtn.innerHTML = idleLabel;
  }
});
