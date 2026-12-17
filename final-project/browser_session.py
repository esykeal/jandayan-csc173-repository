"""Run the drawing tools and game rules for a single browser session."""

import base64
import math
import random
import re

import cv2
import mediapipe as mp
import numpy as np

from classifier import CATEGORIES, SketchClassifier
from drawing import DrawingCanvas
from game import GameController
from gesture_controller import GestureController
from hand_tracking import get_gesture
from preprocessing import preprocess_sketch

from trial_recording import PREDICTION_INTERVAL, RecordingTrial


WIDTH, HEIGHT = 960, 540
ROUND_SECONDS = 60
MATCH_ROUNDS = 3
ROUND_RESULTS = ("WON", "LOST")


class BrowserGame:
    def __init__(self):
        self.drawing = DrawingCanvas(WIDTH, HEIGHT)
        self.gestures = GestureController(threshold=2)
        self.classifier = None
        self.recording = None
        self.recorded_trial = None
        self.reset_match(0)

    def reset_match(self, now):
        self.game = GameController(
            CATEGORIES, round_duration=ROUND_SECONDS,
            confidence_threshold=0.75, required_matches=1,
        )
        self.prompts = []
        self.prompt_ready = False
        self.paused_at = None
        self.playground = False
        self.bounds = None
        self.tool = "DRAW"
        self.clear_sketch(now)

    @property
    def match_complete(self):
        return self.game.round_number == MATCH_ROUNDS and self.game.status in ROUND_RESULTS

    @property
    def active_round(self):
        return self.game.status == "PLAYING" and self.paused_at is None

    @property
    def can_draw(self):
        return self.recording is not None or self.playground or self.active_round

    def action(self, message, now):
        action = message.get("action")
        if self.recording and action not in ("layout", "clear", "tool", "finish_trial", "home"):
            return False

        if action == "layout":
            box = message.get("bounds")
            if (
                isinstance(box, list) and len(box) == 4
                and all(isinstance(value, (int, float)) and math.isfinite(value) for value in box)
                and box[2] > 0 and box[3] > 0
            ):
                self.bounds = box
        elif action == "start_trial":
            prompt = message.get("prompt")
            participant = message.get("participant", "")
            if (prompt in CATEGORIES and isinstance(participant, str) and
                    (not participant or re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,23}", participant))):
                self.reset_match(now)
                self.recording = RecordingTrial(prompt, participant, now)
                return True
        elif action == "finish_trial" and self.recording:
            self.finish_recording(now, "finished")
        elif action == "playground":
            self.reset_match(now)
            self.playground = True
            return True
        elif action == "prepare" and not self.prompt_ready and (
            self.game.status == "READY" or self.match_complete
        ):
            self.reset_match(now)
            self.prompts = random.sample(CATEGORIES, MATCH_ROUNDS)
            self.prompt_ready = True
        elif action == "next" and self.game.status in ROUND_RESULTS and not self.match_complete:
            self.prompt_ready = True
        elif action == "start" and self.prompt_ready:
            prompt = self.prompts[self.game.round_number]
            self.game.start_round()
            self.game.target = prompt
            self.prompt_ready = False
            self.tool = "DRAW"
            self.clear_sketch(now)
            return True
        elif action == "clear" and self.can_draw:
            self.clear_sketch(now)
            return True
        elif action == "tool" and self.can_draw:
            tool = message.get("tool")
            if tool in ("DRAW", "ERASE") and tool != self.tool:
                self.tool = tool
                self.reset_pen()
        elif action == "pause" and self.active_round:
            self.paused_at = now
            self.drawing.update(None, "IDLE")
        elif action == "resume" and self.paused_at is not None:
            self.game.start_time += now - self.paused_at
            self.paused_at = None
            self.last_prediction = now
        elif action == "home":
            if self.recording:
                self.finish_recording(now, "interrupted")
            self.reset_match(now)

        return False

    def track(self, frame, landmarker, timestamp, now):
        rgb = cv2.cvtColor(cv2.flip(frame, 1), cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        result = landmarker.detect_for_video(image, timestamp)
        if not result.hand_landmarks:
            self.wait_for_pen_up = False
            self.reset_pen()
            return None, None

        hand = result.hand_landmarks[0]
        cursor = (hand[8].x, hand[8].y)
        raw_mode = get_gesture(hand)
        if raw_mode != "DRAW":
            self.wait_for_pen_up = False
        mode = self.gestures.update(raw_mode)
        point = None
        within_trial = not self.recording or self.recording.elapsed(now) < ROUND_SECONDS
        if self.bounds and self.can_draw and within_trial:
            left, top, width, height = self.bounds
            x, y = (cursor[0] - left) / width, (cursor[1] - top) / height
            if mode == "DRAW" and not self.wait_for_pen_up and 0 <= x < 1 and 0 <= y < 1:
                point = (int(x * WIDTH), int(y * HEIGHT))

        if point is None:
            self.drawing.update(None, "IDLE")
        elif point != self.drawing.previous_point:
            if self.drawing.previous_point is None:
                self.strokes.append((self.tool, []))
            self.strokes[-1][1].append(point)
            self.drawing.update(point, self.tool)
            if self.recording and self.tool == "DRAW" and self.recording.first_stroke_seconds is None:
                self.recording.first_stroke_seconds = round(self.recording.elapsed(now), 3)
        return cursor, point

    def preview_image(self):
        sketch = preprocess_sketch(self.drawing.canvas)
        if sketch is None:
            return None

        success, image = cv2.imencode(".png", (sketch * 255).astype(np.uint8))
        return base64.b64encode(image.tobytes()).decode("ascii") if success else None

    def clear_sketch(self, now):
        self.drawing.clear()
        self.strokes = []
        self.wait_for_pen_up = False
        self.reset_pen()
        self.reset_guesses(now)

    def undo_stroke(self, now):
        if not self.can_draw or not self.strokes:
            return None

        self.strokes.pop()
        self.drawing.clear()
        for tool, stroke in self.strokes:
            for point in stroke:
                self.drawing.update(point, tool)
            self.drawing.update(None, "IDLE")

        self.reset_pen()
        self.wait_for_pen_up = True
        self.reset_guesses(now)
        return self.strokes

    def reset_guesses(self, now):
        self.game.reset_matches()
        self.predictions = []
        self.last_prediction = now

    def reset_pen(self):
        self.gestures.update("IDLE")
        self.drawing.update(None, "IDLE")

    def predict_sketch(self):
        sketch = preprocess_sketch(self.drawing.canvas)
        if sketch is None:
            return []
        if self.classifier is None:
            self.classifier = SketchClassifier()
        return self.classifier.predict(sketch)

    def finish_recording(self, now, reason):
        trial = self.recording
        if trial.elapsed(now) >= ROUND_SECONDS:
            reason = "timeout"
        trial.sample(now, self.predict_sketch(), ROUND_SECONDS if reason == "timeout" else None)
        self.recorded_trial = trial.result(reason)
        self.recording = None
        self.reset_pen()

    def snapshot(self, now):
        recording_state = None
        if self.recording:
            trial = self.recording
            remaining = math.ceil(ROUND_SECONDS - trial.elapsed(now))
            if remaining <= 0:
                self.finish_recording(now, "timeout")
            else:
                checkpoint = trial.checkpoint(now)
                if checkpoint is not None:
                    trial.sample(now, self.predict_sketch(), checkpoint)
                recording_state = {"prompt": trial.prompt, "remaining": remaining}
        elif not self.playground and self.paused_at is None:
            self.game.update()
            if self.game.status == "PLAYING" and now - self.last_prediction >= PREDICTION_INTERVAL:
                self.predictions = self.predict_sketch()
                self.game.update(self.predictions)
                self.last_prediction = now

        upcoming = self.game.round_number + 1 if self.prompt_ready else None

        state = {
            "prompt": self.prompts[upcoming - 1] if upcoming else self.game.target,
            "prompt_round": upcoming,
            "round": self.game.round_number,
            "total_rounds": MATCH_ROUNDS,
            "match_complete": self.match_complete,
            "remaining": math.ceil(self.game.remaining_time),
            "duration": self.game.round_duration,
            "score": self.game.score,
            "status": self.game.status,
            "paused": self.paused_at is not None,
            "playground": self.playground,
            "recording": recording_state,
            "tool": self.tool,
            "predictions": self.predictions,
        }
        if self.recorded_trial is not None:
            state["recorded_trial"] = self.recorded_trial
            self.recorded_trial = None
        return state
