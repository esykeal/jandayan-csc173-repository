export function createCamera(video, socket) {
  const capture = document.createElement('canvas');
  capture.width = 640;
  capture.height = 360;
  const paint = capture.getContext('2d');
  let stream = null;
  let requestId = 0;
  let framePending = false;
  let encoding = false;
  let encodedFrame = null;
  let newFrame = false;
  let lastVideoCallback = 0;
  let lastFallbackTime = -1;

  async function enable() {
    const request = ++requestId;

    try {
      if (!navigator.mediaDevices) throw new Error('Camera unavailable');
      const candidate = await navigator.mediaDevices.getUserMedia({
        video: {
          width: { ideal: 640 }, height: { ideal: 360 },
          frameRate: { ideal: 30 },
        },
        audio: false,
      });
      if (request !== requestId) {
        candidate.getTracks().forEach(track => track.stop());
        return false;
      }

      stream = candidate;
      video.srcObject = stream;
      await video.play();
      return request === requestId;
    } catch (error) {
      if (request !== requestId) return false;
      throw error;
    }
  }

  function stop() {
    requestId += 1;
    stream?.getTracks().forEach(track => track.stop());
    stream = null;
    encodedFrame = null;
    newFrame = false;
    video.srcObject = null;
  }

  function sendEncodedFrame() {
    if (framePending || !encodedFrame || !stream || socket.readyState !== WebSocket.OPEN) return;

    framePending = true;
    socket.send(encodedFrame);
    encodedFrame = null;
  }

  function acknowledgeFrame() {
    framePending = false;
    sendEncodedFrame();
  }

  function encodeLatestFrame() {
    if (!newFrame || encoding || !stream || video.readyState < 2 ||
        socket.readyState !== WebSocket.OPEN) return;

    newFrame = false;
    encoding = true;
    const source = stream;
    paint.drawImage(video, 0, 0, capture.width, capture.height);
    capture.toBlob(blob => {
      encoding = false;
      if (blob && source === stream) {
        encodedFrame = blob;
        sendEncodedFrame();
      }
      encodeLatestFrame();
    }, 'image/jpeg', .74);
  }

  if ('requestVideoFrameCallback' in video) {
    function onVideoFrame() {
      video.requestVideoFrameCallback(onVideoFrame);
      lastVideoCallback = performance.now();
      newFrame = true;
      encodeLatestFrame();
    }
    video.requestVideoFrameCallback(onVideoFrame);
  }

  // Some browsers stop delivering callbacks for hidden video elements.
  setInterval(() => {
    if (!stream || performance.now() - lastVideoCallback < 150 ||
        video.currentTime === lastFallbackTime) return;
    lastFallbackTime = video.currentTime;
    newFrame = true;
    encodeLatestFrame();
  }, 33);

  return {
    enable,
    stop,
    acknowledgeFrame,
    get active() { return !!stream; },
    get ready() { return !!stream && video.readyState >= 2; },
  };
}
