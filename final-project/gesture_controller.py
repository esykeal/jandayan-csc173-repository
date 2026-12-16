# Gesture Debouncing Controller

class GestureController:

    def __init__(self, threshold=3):
        self.threshold = threshold
        self.draw_count = 0

    def update(self, raw_mode):

        if raw_mode == "DRAW":
            self.draw_count += 1

            if self.draw_count >= self.threshold:
                return "DRAW"

            return "MOVE"

        else:
            self.draw_count = 0
            return raw_mode