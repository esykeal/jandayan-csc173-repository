"""Run the OpenCV game with its standalone desktop interface."""

import time

import cv2
import mediapipe as mp

from guessing.classifier import CATEGORIES, SketchClassifier
from drawing.drawing import DrawingCanvas
from gameplay.game import GameController
from desktop.game_ui import (
    CANVAS_HEIGHT,
    CANVAS_WIDTH,
    WINDOW_NAME,
    buttons_for,
    render,
)
from drawing.gesture_controller import GestureController
from drawing.hand_tracking import create_landmarker, get_gesture
from guessing.preprocessing import preprocess_sketch

CAMERA_WIDTH, CAMERA_HEIGHT = 640, 360
PREDICTION_INTERVAL = 2


class Mouse:
    def __init__(self):
        self.position = (-1, -1)
        self.pressed = None

    def handle(self, event, x, y, flags, userdata):
        self.position = (x, y)
        if event == cv2.EVENT_LBUTTONUP:
            self.pressed = self.position

    def take_action(self, buttons):
        pressed, self.pressed = self.pressed, None

        if pressed is None:
            return None

        return next(
            (button.action for button in buttons if button.contains(pressed)),
            None,
        )


def canvas_position(tip):
    x = min(CANVAS_WIDTH - 1, max(0, int(tip.x * CANVAS_WIDTH)))
    y = min(CANVAS_HEIGHT - 1, max(0, int(tip.y * CANVAS_HEIGHT)))
    return x, y


def read_hand(frame, landmarker):
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
    timestamp_ms = time.monotonic_ns() // 1_000_000
    result = landmarker.detect_for_video(image, timestamp_ms)

    return result.hand_landmarks[0] if result.hand_landmarks else None


def read_gesture(frame, landmarker):
    hand = read_hand(frame, landmarker)
    if hand is None:
        return None, "IDLE"

    return canvas_position(hand[8]), get_gesture(hand)


def preview_prediction(drawing, classifier):
    processed = preprocess_sketch(drawing.canvas)
    if processed is None:
        print("Canvas is empty!")
        return

    preview = cv2.resize(processed, (280, 280), interpolation=cv2.INTER_NEAREST)
    cv2.imshow("CNN Input Preview", preview)

    started = time.perf_counter()
    predictions = classifier.predict(processed)
    elapsed_ms = (time.perf_counter() - started) * 1000

    print("\n--- AI Predictions ---")
    for rank, (label, confidence) in enumerate(predictions, start=1):
        print(f"{rank}. {label}: {confidence:.2%}")
    print(f"Inference time: {elapsed_ms:.2f} ms")


def play(cap, landmarker, classifier):
    drawing = DrawingCanvas(CANVAS_WIDTH, CANVAS_HEIGHT)
    drawing.thickness = round(8 * CANVAS_WIDTH / CAMERA_WIDTH)

    gestures = GestureController(threshold=2)
    game = GameController(
        categories=CATEGORIES,
        round_duration=30,
        confidence_threshold=0.75,
        required_matches=2,
    )

    live_predictions = []
    last_prediction_time = 0
    screen = "HOME"
    fullscreen = False

    mouse = Mouse()
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL | cv2.WINDOW_KEEPRATIO)
    cv2.resizeWindow(WINDOW_NAME, 1120, 630)
    cv2.setMouseCallback(WINDOW_NAME, mouse.handle)

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            raise RuntimeError("The webcam opened but stopped returning video frames.")

        frame = cv2.flip(frame, 1)
        position, mode = None, "IDLE"

        if screen == "GAME":
            position, raw_mode = read_gesture(frame, landmarker)
            mode = gestures.update(raw_mode)
            game.update()

            if game.status == "PLAYING":
                drawing.update(position, mode)
                now = time.perf_counter()

                if now - last_prediction_time >= PREDICTION_INTERVAL:
                    processed = preprocess_sketch(drawing.canvas)
                    live_predictions = classifier.predict(processed)
                    game.update(live_predictions)
                    last_prediction_time = now
            else:
                drawing.update(None, "IDLE")

        buttons = buttons_for(screen, game.status, fullscreen)
        image = render(
            frame, screen, drawing, game, live_predictions,
            position, mode, buttons, mouse.position,
        )

        cv2.imshow(WINDOW_NAME, image)
        key = cv2.waitKey(1) & 0xFF

        if key == ord("q") or cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) < 1:
            break

        action = mouse.take_action(buttons)
        round_finished = screen == "GAME" and game.status != "PLAYING"

        if key == ord("f"):
            action = "fullscreen"
        elif key == ord("n") and (screen == "HOME" or round_finished):
            action = "play"
        elif key == ord("c") and screen == "GAME":
            action = "clear"
        elif key == ord("p") and screen == "GAME":
            preview_prediction(drawing, classifier)
        elif key == 27 and (screen == "SETTINGS" or round_finished):
            action = "back"

        if action == "exit":
            break

        if action == "fullscreen":
            fullscreen = not fullscreen
            window_mode = cv2.WINDOW_FULLSCREEN if fullscreen else cv2.WINDOW_NORMAL
            cv2.setWindowProperty(WINDOW_NAME, cv2.WND_PROP_FULLSCREEN, window_mode)
        elif action == "settings":
            screen = "SETTINGS"
        elif action == "back":
            screen = "HOME"
        elif action == "play":
            drawing.clear()
            gestures.update("IDLE")
            live_predictions = []
            last_prediction_time = time.perf_counter()
            game.start_round()
            screen = "GAME"
        elif action == "clear":
            drawing.clear()
            live_predictions = []
            game.reset_matches()


def main():
    cap = cv2.VideoCapture(0)

    try:
        if not cap.isOpened():
            raise RuntimeError(
                "Could not open webcam 0. Close other apps using the camera and try again."
            )

        cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)

        classifier = SketchClassifier()
        with create_landmarker() as landmarker:
            play(cap, landmarker, classifier)
    finally:
        cap.release()
        cv2.destroyAllWindows()
