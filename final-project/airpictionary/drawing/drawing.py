import cv2
import numpy as np

class DrawingCanvas:
    def __init__(self, width, height):
        self.canvas = np.zeros((height, width), dtype=np.uint8)
        self.previous_point = None
        self.thickness = 8
        self.alpha = 0.5
        self.smoothed_position = None

    def update(self, position, mode):
        if mode in ("DRAW", "ERASE") and position is not None:
            color = 0 if mode == "ERASE" else 255
            thickness = 28 if mode == "ERASE" else self.thickness

            if self.previous_point is not None:
                cv2.line(
                    self.canvas,
                    self.previous_point,
                    position,
                    color,
                    thickness,
                    cv2.LINE_AA
                )
            else:
                cv2.circle(
                    self.canvas, position,
                    thickness // 2, color, -1
                )

            self.previous_point = position

        else:
            self.previous_point = None

    def smooth(self, position):
        if position is None:
            self.smoothed_position = None
            return None

        if self.smoothed_position is None:
            self.smoothed_position = position

        else:
            px, py = self.smoothed_position
            x, y = position

            self.smoothed_position = (
                self.alpha * x + (1 - self.alpha) * px,
                self.alpha * y + (1 - self.alpha) * py
            )

        return tuple(map(int, self.smoothed_position))

    def clear(self):
        self.canvas[:] = 0
        self.previous_point = None
