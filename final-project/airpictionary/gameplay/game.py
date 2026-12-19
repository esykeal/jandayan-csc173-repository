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


    def update(self, predictions=None):

        if self.status != "PLAYING":
            return


        elapsed = time.perf_counter() - self.start_time

        self.remaining_time = max(
            0,
            self.round_duration - elapsed
        )


        if self.remaining_time <= 0:
            self.status = "LOST"
            return


        if predictions is None:
            return


        if not predictions:
            self.match_count = 0
            return


        label, confidence = predictions[0]


        if (
            label == self.target
            and confidence >= self.confidence_threshold
        ):
            self.match_count += 1

        else:
            self.match_count = 0


        if self.match_count >= self.required_matches:
            self.score += 100
            self.status = "WON"


    def reset_matches(self):
        self.match_count = 0
