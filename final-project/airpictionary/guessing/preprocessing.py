import cv2
import numpy as np

def adjust_gamma(frame, gamma=0.5):
    table = np.array([
        ((i / 255.0) ** gamma) * 255
        for i in range(256)
    ]).astype(np.uint8)

    return cv2.LUT(frame, table)


def preprocess_sketch(canvas):

    points = cv2.findNonZero(canvas)

    if points is None:
        return None

    x, y, w, h = cv2.boundingRect(points)

    cropped = canvas[y:y+h, x:x+w]

    size = max(w, h)
    padding = max(1, int(size * 0.10))
    square_size = size + 2 * padding

    square = np.zeros(
        (square_size, square_size),
        dtype=np.uint8
    )

    offset_x = (square_size - w) // 2
    offset_y = (square_size - h) // 2

    square[
        offset_y:offset_y+h,
        offset_x:offset_x+w
    ] = cropped

    resized = cv2.resize(
        square,
        (28, 28),
        interpolation=cv2.INTER_AREA
    )

    normalized = resized.astype(np.float32) / 255.0

    return normalized
