# Air Pictionary Game Controller

import random
import time


class GameController:

    def __init__(
        self,
        categories,
        round_duration=30,
        confidence_threshold=0.75,
        required_matches=3
    ):
        self.categories = categories
        self.round_duration = round_duration
        self.confidence_threshold = confidence_threshold
        self.required_matches = required_matches

        self.target = None
        self.score = 0
        self.round_number = 0

        self.start_time = None
        self.remaining_time = round_duration

        self.match_count = 0
        self.status = "READY"

    # Start a new round
    def start_round(self):

        available = [
            category for category in self.categories
            if category != self.target
        ]

        self.target = random.choice(available)
        self.round_number += 1

        self.start_time = time.perf_counter()
        self.remaining_time = self.round_duration

        self.match_count = 0
        self.status = "PLAYING"

    # Update timer and evaluate new predictions
    def update(self, predictions=None):

        if self.status != "PLAYING":
            return

        # Calculate remaining time
        elapsed = time.perf_counter() - self.start_time

        self.remaining_time = max(
            0,
            self.round_duration - elapsed
        )

        # Check whether time has expired
        if self.remaining_time <= 0:
            self.status = "LOST"
            return

        # No new prediction has been generated
        if predictions is None:
            return

        # Empty drawing
        if not predictions:
            self.match_count = 0
            return

        # Get the CNN's highest-ranked prediction
        label, confidence = predictions[0]

        # Check prediction validity
        if (
            label == self.target
            and confidence >= self.confidence_threshold
        ):
            self.match_count += 1

        else:
            self.match_count = 0

        # Check winning condition
        if self.match_count >= self.required_matches:
            self.score += 100
            self.status = "WON"

    # Reset the prediction counter
    def reset_matches(self):
        self.match_count = 0