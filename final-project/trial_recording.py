"""Collect prediction snapshots for one air-drawing trial."""

from datetime import datetime, timezone
from uuid import uuid4


PREDICTION_INTERVAL = 2


class RecordingTrial:
    def __init__(self, prompt, participant, now):
        self.id = uuid4().hex
        self.prompt = prompt
        self.participant = participant
        self.started_at = datetime.now(timezone.utc).isoformat()
        self.started = now
        self.first_stroke_seconds = None
        self.samples = []

    def elapsed(self, now):
        return now - self.started

    def checkpoint(self, now):
        """Return the latest due checkpoint without inventing missed samples."""
        scheduled = int(self.elapsed(now) // PREDICTION_INTERVAL) * PREDICTION_INTERVAL
        last = self.samples[-1]["checkpoint_seconds"] if self.samples else 0
        return scheduled if scheduled > last else None

    def sample(self, now, predictions, checkpoint=None):
        self.samples.append({
            "checkpoint_seconds": checkpoint,
            "elapsed_seconds": round(self.elapsed(now), 3),
            "predictions": predictions,
        })

    def result(self, reason):
        first_correct = next((
            sample["elapsed_seconds"] for sample in self.samples
            if sample["predictions"] and sample["predictions"][0][0] == self.prompt
        ), None)
        return {
            "id": self.id,
            "participant": self.participant,
            "prompt": self.prompt,
            "started_at": self.started_at,
            "end_reason": reason,
            "first_stroke_seconds": self.first_stroke_seconds,
            "first_correct_seconds": first_correct,
            "samples": self.samples,
        }
