# Camera Image Enhancement

import cv2
import numpy as np

def adjust_gamma(frame, gamma=0.5):
    table = np.array([
        ((i / 255.0) ** gamma) * 255
        for i in range(256)
    ]).astype(np.uint8)

    return cv2.LUT(frame, table)

# Sketch Preprocessing for CNN Classification

def preprocess_sketch(canvas):

    # Find all non-black pixels
    points = cv2.findNonZero(canvas)

    # Return nothing if the canvas is empty
    if points is None:
        return None

    # Find the bounding box
    x, y, w, h = cv2.boundingRect(points)

    # Crop the drawing
    cropped = canvas[y:y+h, x:x+w]

    # Determine square canvas size with padding
    size = max(w, h)
    padding = max(1, int(size * 0.10))
    square_size = size + 2 * padding

    # Create a black square canvas
    square = np.zeros(
        (square_size, square_size),
        dtype=np.uint8
    )

    # Calculate centered position
    offset_x = (square_size - w) // 2
    offset_y = (square_size - h) // 2

    # Place the cropped drawing in the center
    square[
        offset_y:offset_y+h,
        offset_x:offset_x+w
    ] = cropped

    # Resize to CNN input dimensions
    resized = cv2.resize(
        square,
        (28, 28),
        interpolation=cv2.INTER_AREA
    )

    # Normalize pixel values
    normalized = resized.astype(np.float32) / 255.0

    return normalized