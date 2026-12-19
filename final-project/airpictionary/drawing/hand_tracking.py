import mediapipe as mp

from paths import MODELS

BaseOptions = mp.tasks.BaseOptions
HandLandmarker = mp.tasks.vision.HandLandmarker
HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
VisionRunningMode = mp.tasks.vision.RunningMode

options = HandLandmarkerOptions(
    base_options=BaseOptions(
        model_asset_path=str(MODELS / "hand_landmarker.task")
    ),
    running_mode=VisionRunningMode.VIDEO,
    num_hands=1,
    min_hand_detection_confidence=0.3,
    min_hand_presence_confidence=0.5,
    min_tracking_confidence=0.5
)

def create_landmarker():
    return HandLandmarker.create_from_options(options)

def get_gesture(hand):
    index_up = hand[8].y < hand[6].y
    middle_up = hand[12].y < hand[10].y

    if index_up and not middle_up:
        return "DRAW"

    elif index_up and middle_up:
        return "MOVE"

    else:
        return "IDLE"
