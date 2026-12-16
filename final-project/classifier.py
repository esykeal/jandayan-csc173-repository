# Air Pictionary CNN Classifier

import torch
import torch.nn as nn
import numpy as np
from pathlib import Path


# Define CNN architecture
class AirPictionaryCNN(nn.Module):

    def __init__(self):
        super().__init__()

        self.model = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),

            nn.Flatten(),
            nn.Linear(64 * 7 * 7, 128),
            nn.ReLU(),
            nn.Dropout(0.3),
            nn.Linear(128, 20)
        )

    def forward(self, x):
        return self.model(x)


# Class labels in original training order
CATEGORIES = [
    "stairs", "ice cream", "chair", "fan",
    "mountain", "envelope", "mug", "bucket",
    "cat", "fish", "ladder", "clock",
    "rainbow", "door", "bird", "mushroom",
    "flower", "spider", "watermelon", "whale"
]


# Sketch classifier
class SketchClassifier:

    def __init__(self):
        self.device = torch.device("cpu")
        self.model = AirPictionaryCNN().to(self.device)

        model_path = (
            Path(__file__).resolve().parent
            / "models"
            / "best_model.pth"
        )

        # Load trained weights
        self.model.load_state_dict(
            torch.load(
                model_path,
                map_location=self.device,
                weights_only=True
            )
        )

        # Enable evaluation mode
        self.model.eval()

        print("CNN model loaded successfully!")

    def predict(self, sketch, top_k=3):

        # Handle empty canvas
        if sketch is None:
            return []

        # Convert NumPy image into PyTorch tensor
        tensor = torch.from_numpy(
            sketch.astype(np.float32)
        ).unsqueeze(0).unsqueeze(0)

        tensor = tensor.to(self.device)

        # Perform inference
        with torch.inference_mode():

            logits = self.model(tensor)

            probabilities = torch.softmax(logits, dim=1)

            scores, indices = torch.topk(
                probabilities, top_k, dim=1
            )

        # Convert predictions into category names
        predictions = []

        for score, index in zip(scores[0], indices[0]):

            predictions.append(
                (CATEGORIES[index.item()], score.item())
            )

        return predictions