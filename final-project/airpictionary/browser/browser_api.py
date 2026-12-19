import time

import cv2
import mediapipe as mp
from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from guessing.classifier import CATEGORIES
from gameplay.game import GameController
from drawing.hand_tracking import create_landmarker, get_gesture


router = APIRouter()

game = GameController(
    categories=CATEGORIES,
    round_duration=30,
    confidence_threshold=0.75,
    required_matches=2
)

@router.get("/health")
def health():
    return {"message": "Air Pictionary backend is running!"}

@router.get("/game/status")
def game_status():

    game.update()

    return {
        "target": game.target,
        "score": game.score,
        "round": game.round_number,
        "remaining_time": game.remaining_time,
        "status": game.status,
        "match_count": game.match_count
    }

@router.post("/game/start")
def start_game():

    game.update()

    if game.status != "PLAYING":
        game.start_round()

    return game_status()

def generate_frames():

    cap = cv2.VideoCapture(0)

    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    try:
        with create_landmarker() as landmarker:

            while cap.isOpened():

                success, frame = cap.read()

                if not success:
                    break

                frame = cv2.flip(frame, 1)

                rgb_frame = cv2.cvtColor(
                    frame, cv2.COLOR_BGR2RGB
                )

                mp_image = mp.Image(
                    image_format=mp.ImageFormat.SRGB,
                    data=rgb_frame
                )

                timestamp = time.monotonic_ns() // 1_000_000
                result = landmarker.detect_for_video(
                    mp_image, timestamp
                )

                h, w = frame.shape[:2]
                mode = "IDLE"

                for hand in result.hand_landmarks:

                    x = int(hand[8].x * w)
                    y = int(hand[8].y * h)

                    mode = get_gesture(hand)

                    if mode == "DRAW":
                        color = (0, 255, 0)
                    elif mode == "MOVE":
                        color = (0, 0, 255)
                    else:
                        color = (128, 128, 128)

                    cv2.circle(frame, (x, y), 8, color, -1)

                cv2.putText(
                    frame, f"Mode: {mode}",
                    (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.8, (0, 255, 0), 2
                )

                success, buffer = cv2.imencode(".jpg", frame)

                if not success:
                    continue

                yield (
                    b"--frame\r\n"
                    b"Content-Type: image/jpeg\r\n\r\n"
                    + buffer.tobytes()
                    + b"\r\n"
                )

    finally:
        cap.release()

@router.get("/video_feed")
def video_feed():

    return StreamingResponse(
        generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )
