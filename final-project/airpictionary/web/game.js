import { createCamera } from './camera.js';
import { createSketch } from './canvas.js';
import { downloadTrials, recordedTrials, saveTrial } from './recording.js';

const cursor = document.querySelector('#hand-cursor');
const video = document.querySelector('#camera');
const notice = document.querySelector('#camera-status');
const canvas = document.querySelector('#drawing');
const startButton = document.querySelector('#start-button');
const clearButton = document.querySelector('#clear-button');
const toolButtons = document.querySelectorAll('.drawing-tools button');
const holdTime = document.querySelector('#hold-time');
const cameraButton = document.querySelector('#camera-button');
const gameSection = document.querySelector('#game');
const roundPanel = document.querySelector('#round-panel');
const debugPreview = document.querySelector('#sketch-preview');
const recordingPrompt = document.querySelector('#recording-prompt');
const recordingParticipant = document.querySelector('#recording-participant');
const recordingStart = document.querySelector('#recording-start');
const recordingExport = document.querySelector('#recording-export');
const recordingFinish = document.querySelector('.recording-finish');
const socket = new WebSocket(new URL('/ws/play', location.href.replace(/^http/, 'ws')));
const camera = createCamera(video, socket);
const sketch = createSketch(canvas);

let screen = 'home';
let roundStatus = 'READY';
let roundPaused = false;
let matchComplete = false;
let showCameraPreview = true;
let handTarget = null;
let holdStarted = 0;
let lastHand = 0;
let rearm = false;
let drawingTool = 'DRAW';

function send(action, extra = {}) {
  if (socket.readyState !== WebSocket.OPEN) return false;
  socket.send(JSON.stringify({ action, ...extra }));
  return true;
}

function isDrawingScreen() {
  return screen === 'game' || screen === 'playground' || screen === 'recording-run';
}

function show(name) {
  screen = name;
  const drawingScreen = isDrawingScreen();
  const sectionId = drawingScreen ? 'game' : name;
  document.querySelectorAll('.screen').forEach(section => {
    section.hidden = section.id !== sectionId;
  });
  if (drawingScreen) {
    gameSection.classList.toggle('no-game-footer', name !== 'game');
    gameSection.querySelectorAll('[data-view]').forEach(element => {
      element.hidden = element.dataset.view !== name;
    });
  }
  if (name !== 'game') debugPreview.hidden = true;
  syncCameraPreview();
  resetHover();
}

function syncCameraPreview() {
  const visible = isDrawingScreen() && showCameraPreview && camera.active;
  video.hidden = !visible;
}

function sendLayout() {
  if (!isDrawingScreen()) return;
  const box = canvas.getBoundingClientRect();
  video.style.setProperty('--camera-left', `${-box.left}px`);
  video.style.setProperty('--camera-top', `${-box.top}px`);
  send('layout', { bounds: [
    box.left / innerWidth, box.top / innerHeight,
    box.width / innerWidth, box.height / innerHeight,
  ] });
}

function resetHover() {
  handTarget?.classList.remove('is-target');
  handTarget = null;
  cursor.style.setProperty('--hold', '0turn');
}

function updateHand(point, drawing = false) {
  cursor.hidden = !point;
  if (!point) {
    resetHover();
    return;
  }

  const now = performance.now();
  if (now - lastHand > 350) resetHover();
  lastHand = now;

  const [x, y] = [point[0] * innerWidth, point[1] * innerHeight];
  cursor.style.setProperty('--x', `${x}px`);
  cursor.style.setProperty('--y', `${y}px`);
  const hit = drawing ? null : document.elementFromPoint(x, y)?.closest('button[data-action]:enabled');
  if (!hit) rearm = false;
  const target = rearm ? null : hit;

  if (target !== handTarget) {
    resetHover();
    handTarget = target;
    holdStarted = now;
    target?.classList.add('is-target');
  }
  if (!target) return;

  const progress = Math.min(1, (now - holdStarted) / Number(holdTime.value));
  cursor.style.setProperty('--hold', `${progress}turn`);
  if (progress >= 1) {
    rearm = true;
    resetHover();
    target.click();
  }
}

async function enableCamera() {
  if (cameraButton.disabled || camera.active) return;
  cameraButton.disabled = true;

  try {
    if (!await camera.enable()) return;

    notice.textContent = '';
    cameraButton.textContent = 'Disable camera';
    syncCameraPreview();
    updateTrialStart();
  } catch {
    stopCamera();
    notice.textContent = 'Camera unavailable. Enable it in Settings to draw.';
  } finally {
    cameraButton.disabled = false;
  }
}

function stopCamera() {
  camera.stop();
  cameraButton.textContent = 'Enable camera';
  syncCameraPreview();
  updateTrialStart();
  updateHand(null);
}

function updateTrialStart() {
  recordingStart.disabled = !camera.active || !recordingPrompt.value || socket.readyState !== WebSocket.OPEN;
}

function updateTrialExport() {
  const count = recordedTrials().length;
  recordingExport.disabled = count === 0;
  recordingExport.textContent = count ? `Download CSV (${count})` : 'Download CSV';
}

function startTrial() {
  const participant = recordingParticipant.value.trim();
  if (participant && !/^[a-z0-9][a-z0-9_-]{0,23}$/i.test(participant)) {
    setText('#recording-result', 'Start the code with a letter or number. Use letters, numbers, dashes, or underscores.');
    recordingParticipant.focus();
    return;
  }
  if (recordingStart.disabled || !send('start_trial', { prompt: recordingPrompt.value, participant })) return;

  setText('#recording-word', `Draw ${recordingPrompt.value}`);
  setText('#recording-timer', '60s');
  sketch.endStroke();
  roundPanel.hidden = true;
  recordingFinish.disabled = true;
  show('recording-run');
  sendLayout();
}

function saveRecordingResult(trial) {
  const savedLocally = saveTrial(trial);
  const summary = trial.first_correct_seconds === null
    ? 'No correct top guess.'
    : `First correct guess at ${trial.first_correct_seconds.toFixed(1)}s.`;
  const outcome = trial.end_reason === 'interrupted' ? 'Interrupted trial saved.' : 'Trial saved.';
  setText('#recording-result', `${outcome} ${summary}${savedLocally ? '' : ' Download it before closing this tab.'}`);
  updateTrialExport();
  if (screen === 'recording-run') show('recording-setup');
}

document.addEventListener('click', event => {
  const button = event.target.closest('button[data-action]');
  if (button?.dataset.action === 'tool') send('tool', { tool: button.dataset.tool });
  else if (button) handleAction(button.dataset.action);
});

function handleAction(action) {
  if (action === 'settings') show('settings');
  if (action === 'recording-setup') {
    show('recording-setup');
    if (!recordingPrompt.value) send('recording_options');
    if (!camera.active) enableCamera();
    updateTrialStart();
    updateTrialExport();
  }
  if (action === 'start-trial') startTrial();
  if (action === 'finish-trial') send('finish_trial');
  if (action === 'download-trials') downloadTrials(recordedTrials());
  if (action === 'camera') camera.active ? stopCamera() : enableCamera();
  if (action === 'hold') holdTime.selectedIndex = (holdTime.selectedIndex + 1) % holdTime.length;
  if (action === 'camera-preview') {
    showCameraPreview = !showCameraPreview;
    syncCameraPreview();
  }
  if (action === 'home') {
    send('home');
    show('home');
  }

  if ((action === 'play' || action === 'next') &&
      send(action === 'play' ? 'prepare' : 'next')) {
    startButton.disabled = true;
    setText('#word', '');
    setText('#prompt-round', '');
    show('prompt');
  }
  if ((action === 'start' || action === 'playground') && send(action)) {
    sketch.endStroke();
    roundPanel.hidden = true;
    show(action === 'start' ? 'game' : 'playground');
    sendLayout();
    if (action === 'playground' && !camera.active) enableCamera();
  }
  if (action === 'pause' || action === 'resume' || action === 'clear' || action === 'undo') send(action);
}

socket.onmessage = event => {
  const state = JSON.parse(event.data);
  if (state.recording_categories) {
    const selection = recordingPrompt.value;
    recordingPrompt.replaceChildren(...state.recording_categories.map(label => new Option(label, label)));
    if (selection) recordingPrompt.value = selection;
    recordingPrompt.disabled = false;
    updateTrialStart();
  }
  if (state.recorded_trial) saveRecordingResult(state.recorded_trial);

  const playground = screen === 'playground';
  const recording = screen === 'recording-run';
  const drawingModeMatches = recording ? !!state.recording : !state.recording && state.playground === playground;
  if (state.frame) camera.acknowledgeFrame();

  roundStatus = state.status;
  roundPaused = state.paused;
  matchComplete = state.match_complete;
  if (state.tool !== drawingTool) {
    drawingTool = state.tool;
    sketch.endStroke();
    toolButtons.forEach(button => {
      button.setAttribute('aria-pressed', button.dataset.tool === drawingTool);
    });
  }
  if (state.paused) sketch.endStroke();
  if (screen === 'game' && Object.hasOwn(state, 'preview')) {
    const image = document.querySelector('#preview-image');
    image.hidden = !state.preview;
    document.querySelector('#preview-empty').hidden = !!state.preview;
    if (state.preview) image.src = `data:image/png;base64,${state.preview}`;
    debugPreview.hidden = false;
  }

  if (state.clear || Array.isArray(state.strokes)) {
    debugPreview.hidden = true;
    sketch.replaceStrokes(state.strokes ?? []);
  }
  if (screen === 'prompt' && state.prompt_round) {
    setText('#prompt-round', `Round ${state.prompt_round} of ${state.total_rounds}`);
    setText('#word', state.prompt.toUpperCase());
    setText('#round-duration', `in ${state.duration} seconds`);
    startButton.disabled = !camera.active;
    if (!camera.active && !notice.textContent) notice.textContent = 'Enable the camera in Settings to draw.';
  }
  if (isDrawingScreen()) {
    clearButton.disabled = !drawingModeMatches ||
      (!playground && !recording && (state.paused || state.status !== 'PLAYING'));
    toolButtons.forEach(button => { button.disabled = clearButton.disabled; });
  }
  if (recording && state.recording) {
    recordingFinish.disabled = false;
    setText('#recording-timer', `${state.recording.remaining}s`);
  }
  if (screen === 'game' && drawingModeMatches && !state.prompt_round) {
    setText('#game-round', `Round ${state.round} of ${state.total_rounds}`);
    setText('#game-word', `Draw ${state.prompt ?? ''}`);
    setText('#timer', `${state.remaining}s`);
    setText('#score', `Score ${state.score}`);
    setText('#guesses', state.predictions.length
      ? `AI guesses ${state.predictions.map(([label, confidence]) => label + ' (' + (confidence * 100).toFixed(1) + '%)').join(', ')}`
      : 'AI is waiting for a sketch.');
    const result = state.status === 'WON' || state.status === 'LOST';
    roundPanel.hidden = !state.paused && !result;
    document.querySelector('#resume').hidden = !state.paused;
    document.querySelector('#next-round').hidden = !result || state.match_complete;
    document.querySelector('#again').hidden = !state.match_complete;
    document.querySelector('#round-summary').hidden = !result;
    const outcome = state.status === 'WON' ? 'Correct! +100' : 'Time is up!';
    setText('#round-message', state.paused ? 'Paused' : state.match_complete ? 'Match complete' : outcome);
    setText('#round-summary', state.match_complete
      ? `${outcome} Final score ${state.score}`
      : `Score ${state.score}`);
  }
  if (state.frame && camera.active) {
    if (isDrawingScreen() && drawingModeMatches) sketch.drawPoint(state.point, drawingTool);
    updateHand(state.cursor, !!state.point);
  }
};

socket.onopen = () => {
  enableCamera();
  if (screen === 'recording-setup') send('recording_options');
};
socket.onclose = () => {
  stopCamera();
  if (screen === 'recording-run') {
    setText('#recording-result', 'Connection lost before the trial was saved.');
    show('recording-setup');
  }
  notice.textContent = 'Game disconnected. Reload with the server running.';
};

window.addEventListener('resize', sendLayout);
window.addEventListener('keydown', event => {
  if (event.repeat || event.altKey || event.ctrlKey || event.metaKey ||
      event.target.matches('select, input, textarea, [contenteditable]')) return;

  const key = event.key.toLowerCase();
  const roundFinished = roundStatus === 'WON' || roundStatus === 'LOST';
  if (key === 'c' && isDrawingScreen() && !clearButton.disabled) {
    handleAction('clear');
  } else if (key === 'b' && isDrawingScreen() && !clearButton.disabled) {
    handleAction('undo');
  } else if (key === 'v' && isDrawingScreen()) {
    handleAction('camera-preview');
  } else if (key === 'n') {
    if (screen === 'home') handleAction('play');
    else if (screen === 'game' && roundFinished) handleAction(matchComplete ? 'play' : 'next');
    else if (screen === 'prompt' && !startButton.disabled) handleAction('start');
  } else if (key === 'p' && screen === 'game') {
    if (debugPreview.hidden) send('preview');
    else debugPreview.hidden = true;
  } else if (key === 'q') {
    handleAction('home');
    stopCamera();
    notice.textContent = 'Camera off. Enable it in Settings to play again.';
  } else if (key === 'f') {
    const fullscreen = document.fullscreenElement
      ? document.exitFullscreen() : document.documentElement.requestFullscreen();
    fullscreen.catch(() => { notice.textContent = 'Fullscreen is unavailable.'; });
  } else if (key === 'escape') {
    if (screen === 'recording-run') {
      handleAction('finish-trial');
    } else if (screen === 'recording-setup') {
      show('settings');
    } else if (screen === 'playground' || screen === 'prompt' || screen === 'settings' ||
        (screen === 'game' && roundFinished)) {
      handleAction('home');
    } else if (screen === 'game') {
      handleAction(roundPaused ? 'resume' : 'pause');
    }
  }
});
window.addEventListener('pagehide', () => {
  stopCamera();
  socket.close();
});

function setText(selector, value) {
  const element = document.querySelector(selector);
  if (element.textContent !== value) element.textContent = value;
}

setInterval(() => {
  if (!camera.ready) send('tick');
}, 250);
