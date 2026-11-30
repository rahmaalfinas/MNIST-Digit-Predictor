// Digit Predictor — Frontend Script

const API_BASE = '/api/v1';
const CANVAS_SIZE = 280;
const state = { mode: 'canvas', history: [], historyId: 0 };

// --- DOM refs ---
const canvas = document.getElementById('draw-canvas');
const ctx = canvas.getContext('2d');
const clearBtn = document.getElementById('clear-btn');
const predictBtn = document.getElementById('predict-btn');
const drawTab = document.getElementById('draw-tab');
const uploadTab = document.getElementById('upload-tab');
const canvasMode = document.getElementById('canvas-mode');
const uploadMode = document.getElementById('upload-mode');
const fileInput = document.getElementById('file-input');
const uploadZone = document.getElementById('upload-zone');
const previewImg = document.getElementById('preview-img');
const uploadPreview = document.getElementById('upload-preview');
const uploadPredictBtn = document.getElementById('upload-predict-btn');
const resultCard = document.getElementById('result-card');
const loadingSpinner = document.getElementById('loading-spinner');
const resultContent = document.getElementById('result-content');
const errorContent = document.getElementById('error-content');
const predictionDigit = document.getElementById('prediction-digit');
const confidenceFill = document.getElementById('confidence-fill');
const confidenceText = document.getElementById('confidence-text');
const latencyText = document.getElementById('latency-text');
const errorText = document.getElementById('error-text');
const retryBtn = document.getElementById('retry-btn');
const historyPanel = document.getElementById('history-panel');
const historyList = document.getElementById('history-list');
const historyEmpty = document.getElementById('history-empty');
const clearHistoryBtn = document.getElementById('clear-history-btn');
const uploadError = document.getElementById('upload-error');

// --- Canvas drawing ---
let drawing = false;

function initCanvas() {
  ctx.fillStyle = 'white';
  ctx.fillRect(0, 0, CANVAS_SIZE, CANVAS_SIZE);
  ctx.strokeStyle = '#374151';
  ctx.lineWidth = 14;
  ctx.lineCap = 'round';
  ctx.lineJoin = 'round';
}

function getPos(e) {
  const rect = canvas.getBoundingClientRect();
  const scaleX = CANVAS_SIZE / rect.width;
  const scaleY = CANVAS_SIZE / rect.height;
  const clientX = e.touches ? e.touches[0].clientX : e.clientX;
  const clientY = e.touches ? e.touches[0].clientY : e.clientY;
  return {
    x: (clientX - rect.left) * scaleX,
    y: (clientY - rect.top) * scaleY,
  };
}

function startDraw(e) {
  e.preventDefault();
  drawing = true;
  const pos = getPos(e);
  ctx.beginPath();
  ctx.moveTo(pos.x, pos.y);
}

function draw(e) {
  e.preventDefault();
  if (!drawing) return;
  const pos = getPos(e);
  ctx.lineTo(pos.x, pos.y);
  ctx.stroke();
}

function stopDraw(e) {
  e.preventDefault();
  drawing = false;
}

canvas.addEventListener('mousedown', startDraw);
canvas.addEventListener('mousemove', draw);
canvas.addEventListener('mouseup', stopDraw);
canvas.addEventListener('mouseleave', stopDraw);
canvas.addEventListener('touchstart', startDraw, { passive: false });
canvas.addEventListener('touchmove', draw, { passive: false });
canvas.addEventListener('touchend', stopDraw, { passive: false });

clearBtn.addEventListener('click', () => {
  initCanvas();
  hideResult();
  state.lastPixels = null;
});

// --- Canvas pixel extraction ---
function getCanvasPixels() {
  const tempCanvas = document.createElement('canvas');
  tempCanvas.width = 28;
  tempCanvas.height = 28;
  const tempCtx = tempCanvas.getContext('2d');
  tempCtx.drawImage(canvas, 0, 0, 28, 28);
  const imageData = tempCtx.getImageData(0, 0, 28, 28);
  const pixels = [];
  for (let i = 0; i < imageData.data.length; i += 4) {
    const gray = 0.299 * imageData.data[i] + 0.587 * imageData.data[i + 1] + 0.114 * imageData.data[i + 2];
    pixels.push(1.0 - gray / 255.0);
  }
  return pixels;
}

function isCanvasEmpty() {
  const pixels = ctx.getImageData(0, 0, CANVAS_SIZE, CANVAS_SIZE).data;
  for (let i = 3; i < pixels.length; i += 4) {
    if (pixels[i] > 0) return false;
  }
  return true;
}

// --- Mode switching ---
function setMode(mode) {
  state.mode = mode;
  drawTab.classList.toggle('bg-cute-blue', mode === 'draw');
  drawTab.classList.toggle('text-gray-500', mode === 'draw');
  drawTab.classList.toggle('bg-gray-100', mode !== 'draw');
  uploadTab.classList.toggle('bg-cute-blue', mode === 'upload');
  uploadTab.classList.toggle('text-gray-500', mode === 'upload');
  uploadTab.classList.toggle('bg-gray-100', mode !== 'upload');
  canvasMode.classList.toggle('hidden', mode !== 'draw');
  uploadMode.classList.toggle('hidden', mode !== 'upload');
}

drawTab.addEventListener('click', () => setMode('draw'));
uploadTab.addEventListener('click', () => setMode('upload'));

// --- File upload ---
uploadZone.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', (e) => {
  const file = e.target.files[0];
  if (!file) return;
  if (!['image/png', 'image/jpeg'].includes(file.type)) {
    uploadError.textContent = 'Please select a PNG or JPEG image.';
    uploadError.classList.remove('hidden');
    return;
  }
  uploadError.classList.add('hidden');
  const reader = new FileReader();
  reader.onload = (ev) => {
    previewImg.src = ev.target.result;
    uploadPreview.classList.remove('hidden');
    uploadPredictBtn.classList.remove('hidden');
    state.uploadDataUrl = ev.target.result;
    state.uploadFile = file;
  };
  reader.readAsDataURL(file);
});

// --- Predict ---
async function predictCanvas() {
  if (isCanvasEmpty()) {
    showError('Please draw something first! ✏️');
    return;
  }
  const pixels = getCanvasPixels();
  await doPredict({ source: 'canvas', pixels });
}

async function predictUpload() {
  if (!state.uploadFile) {
    showError('Please upload an image first! 📁');
    return;
  }
  const formData = new FormData();
  formData.append('source', 'upload');
  formData.append('file', state.uploadFile);
  await doPredict(formData, true);
}

predictBtn.addEventListener('click', predictCanvas);
uploadPredictBtn.addEventListener('click', predictUpload);
retryBtn.addEventListener('click', () => {
  if (state.mode === 'draw') predictCanvas();
  else predictUpload();
});

async function doPredict(body, isFormData) {
  showLoading();
  try {
    const endpoint = isFormData ? `${API_BASE}/predict/upload` : `${API_BASE}/predict/canvas`;
    const opts = { method: 'POST' };
    if (isFormData) {
      opts.body = body;
    } else {
      opts.headers = { 'Content-Type': 'application/json' };
      opts.body = JSON.stringify(body);
    }
    const res = await fetch(endpoint, opts);
    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.detail || `Server error (${res.status})`);
    }
    const data = await res.json();
    showResult(data);
    addHistory(data);
  } catch (err) {
    showError(err.message || 'Could not reach the predictor. Is the server running?');
  }
}

// --- UI helpers ---
function hideResult() {
  resultCard.classList.add('hidden');
  loadingSpinner.classList.add('hidden');
  resultContent.classList.add('hidden');
  errorContent.classList.add('hidden');
}

function showLoading() {
  resultCard.classList.remove('hidden');
  loadingSpinner.classList.remove('hidden');
  resultContent.classList.add('hidden');
  errorContent.classList.add('hidden');
}

function showResult(data) {
  loadingSpinner.classList.add('hidden');
  resultContent.classList.remove('hidden');
  errorContent.classList.add('hidden');

  const digit = data.prediction;
  const conf = Math.max(...data.probabilities);
  const confPct = Math.round(conf * 100);
  const predIdx = data.probabilities.indexOf(conf);

  predictionDigit.textContent = digit;
  confidenceFill.style.width = `${confPct}%`;

  let barColor, emoji;
  if (confPct >= 80) { barColor = 'bg-green-400'; emoji = '😄'; }
  else if (confPct >= 50) { barColor = 'bg-yellow-400'; emoji = '🤔'; }
  else { barColor = 'bg-red-400'; emoji = '😕'; }

  confidenceFill.className = `h-full rounded-full transition-all duration-500 ease-out ${barColor}`;
  confidenceText.textContent = `${emoji} ${confPct}% confident`;
  latencyText.textContent = data.latency_ms ? `⚡ ${data.latency_ms.toFixed(1)} ms` : '';
}

function showError(msg) {
  loadingSpinner.classList.add('hidden');
  resultContent.classList.add('hidden');
  errorContent.classList.remove('hidden');
  errorText.textContent = msg;
}

// --- History (P3) ---
function addHistory(result) {
  if (!result) return;
  state.history.unshift({ id: ++state.historyId, ...result });
  if (state.history.length > 20) state.history.pop();
  renderHistory();
}

function renderHistory() {
  historyPanel.classList.remove('hidden');
  if (state.history.length === 0) {
    historyEmpty.classList.remove('hidden');
    historyList.innerHTML = '';
    return;
  }
  historyEmpty.classList.add('hidden');
  historyList.innerHTML = state.history.map(h => {
    const conf = Math.max(...h.probabilities);
    const confPct = Math.round(conf * 100);
    return `<div class="flex items-center gap-3 p-3 bg-white rounded-xl shadow-sm border border-gray-100">
      <div class="w-10 h-10 bg-gray-100 rounded-lg flex items-center justify-center text-gray-400 text-xs">#${h.id}</div>
      <div class="flex-1">
        <span class="text-xl font-bold text-gray-700">${h.prediction}</span>
        <span class="text-sm text-gray-400 ml-2">${confPct}%</span>
      </div>
      <span class="text-xs text-gray-300">${h.latency_ms ? h.latency_ms.toFixed(0) + 'ms' : ''}</span>
    </div>`;
  }).join('');
}

clearHistoryBtn.addEventListener('click', () => {
  state.history = [];
  renderHistory();
});

// --- Init ---
initCanvas();
setMode('draw');
