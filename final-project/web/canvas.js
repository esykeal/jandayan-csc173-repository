export function createSketch(canvas) {
  const paint = canvas.getContext('2d');
  let previousPoint = null;

  function endStroke() {
    previousPoint = null;
  }

  function drawPoint(point, tool) {
    if (!point) {
      endStroke();
      return;
    }
    if (previousPoint && point[0] === previousPoint[0] && point[1] === previousPoint[1]) return;

    const erasing = tool === 'ERASE';
    paint.globalCompositeOperation = erasing ? 'destination-out' : 'source-over';
    paint.strokeStyle = '#171513';
    paint.fillStyle = '#171513';
    paint.lineWidth = erasing ? 28 : 8;
    paint.lineCap = 'round';
    paint.beginPath();

    if (previousPoint) {
      paint.moveTo(...previousPoint);
      paint.lineTo(...point);
      paint.stroke();
    } else {
      paint.arc(point[0], point[1], paint.lineWidth / 2, 0, Math.PI * 2);
      paint.fill();
    }

    previousPoint = point;
  }

  function replaceStrokes(strokes) {
    paint.clearRect(0, 0, canvas.width, canvas.height);
    endStroke();
    for (const [tool, stroke] of strokes) {
      stroke.forEach(point => drawPoint(point, tool));
      endStroke();
    }
  }

  return { drawPoint, endStroke, replaceStrokes };
}
