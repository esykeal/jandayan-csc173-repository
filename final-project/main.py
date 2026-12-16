import cv2
import mediapipe as mp
import time
from drawing import DrawingCanvas
from hand_tracking import create_landmarker, get_gesture
from preprocessing import adjust_gamma, preprocess_sketch
from gesture_controller import GestureController
from classifier import SketchClassifier
from game import GameController
from classifier import CATEGORIES

cap = cv2.VideoCapture(0)

# Camera Resolution A
# cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
# cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

# Camera Resolution B
# cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
# cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

# Camera Resolution C
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 360)

# Initialize Application Components
drawing = None
gesture_controller = GestureController(threshold=2)
classifier = SketchClassifier()

# Initialize Game Controller
game = GameController(
    categories=CATEGORIES,
    round_duration=30,
    confidence_threshold=0.75,
    required_matches=2
)

# Initialize Real-Time Prediction Settings

prediction_interval = 2
last_prediction_time = 0
live_predictions = []

# Initialize FPS timer
previous_time = time.perf_counter()

with create_landmarker() as landmarker:

    while cap.isOpened():
        success, frame = cap.read()

        if not success:
            break

        frame = cv2.flip(frame, 1)

        #frame = adjust_gamma(frame, gamma=0.7)

        # Prepare image for MediaPipe
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_frame
        )

        # Detect hand landmarks
        timestamp = time.monotonic_ns() // 1_000_000
        result = landmarker.detect_for_video(mp_image, timestamp)

        h, w = frame.shape[:2]

        if drawing is None:
            drawing = DrawingCanvas(w, h)

        pen_position = None
        mode = "IDLE"

        for hand in result.hand_landmarks:

            # Get index fingertip position
            x = int(hand[8].x * w)
            y = int(hand[8].y * h)

            pen_position = (x, y)

            # Determine gesture
            mode = get_gesture(hand)

            if mode == "DRAW":
                color = (0, 255, 0)

            elif mode == "MOVE":
                color = (0, 0, 255)

            else:
                color = (128, 128, 128)

            cv2.circle(frame, (x, y), 8, color, -1)

        # Stabilize gesture before drawing
        raw_mode = mode
        mode = gesture_controller.update(raw_mode)

        # Update Game Timer
        game.update()

        # Allow Drawing Only During an Active Round
        if game.status == "PLAYING":
            drawing.update(pen_position, mode)
        else:
            drawing.update(None, "IDLE")

        # Perform Real-Time Sketch Classification
        prediction_time = time.perf_counter()

        if game.status == "PLAYING":

            if prediction_time - last_prediction_time >= prediction_interval:

                processed = preprocess_sketch(drawing.canvas)

                if processed is not None:
                    live_predictions = classifier.predict(processed)
                else:
                    live_predictions = []

                # Evaluate the newly generated prediction
                game.update(live_predictions)

                last_prediction_time = prediction_time

        # Overlay drawing strokes onto camera feed
        frame[drawing.canvas > 0] = (255, 255, 255)

        # Calculate FPS
        current_time = time.perf_counter()
        fps = 1 / max(current_time - previous_time, 0.000001)
        previous_time = current_time

        # Display raw and stabilized gestures
        cv2.putText(
            frame, f"Raw: {raw_mode} | Pen: {mode}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8, (0, 255, 0), 2
        )

        # Display FPS and actual camera resolution
        cv2.putText(
            frame, f"FPS: {fps:.1f} | {w}x{h}",
            (20, 80),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8, (0, 255, 0), 2
        )

        # Display Real-Time CNN Predictions

        for rank, (label, confidence) in enumerate(live_predictions):

            prediction_text = (
                f"{rank + 1}. {label}: {confidence * 100:.1f}%"
            )

            cv2.putText(
                frame,
                prediction_text,
                (20, 120 + rank * 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

        # Display Game Information
        cv2.putText(
            frame, f"Round: {game.round_number} | Score: {game.score}",
            (20, 220),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7, (255, 255, 0), 2
        )

        cv2.putText(
            frame, f"Draw: {game.target or '-'}",
            (20, 250),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8, (255, 255, 0), 2
        )

        cv2.putText(
            frame, f"Time: {game.remaining_time:.1f}s",
            (20, 280),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8, (255, 255, 0), 2
        )

        # Display Game Status
        if game.status == "READY":
            message = "Press N to start"

        elif game.status == "WON":
            message = "Correct! Press N for next round"

        elif game.status == "LOST":
            message = "Time's up! Press N to retry"

        else:
            message = f"Correct guesses: {game.match_count}/{game.required_matches}"

        cv2.putText(
            frame, message,
            (20, 320),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6, (0, 255, 0), 2
        )

        cv2.imshow("Air Pictionary", frame)

        # Keyboard Controls
        key = cv2.waitKey(1) & 0xFF
        
        if key == ord("q"):
            break

        # Clear Drawing
        elif key == ord("c"):
            drawing.clear()
            live_predictions = []
            game.reset_matches()

        # Start Next Round
        elif key == ord("n"):

            if game.status != "PLAYING":
                drawing.clear()
                live_predictions = []

                last_prediction_time = time.perf_counter()

                game.start_round()

        # Preprocess and Classify Drawing
        elif key == ord("p"):

            processed = preprocess_sketch(drawing.canvas)

            if processed is not None:

                # Display CNN input preview
                preview = cv2.resize(
                    processed,
                    (280, 280),
                    interpolation=cv2.INTER_NEAREST
                )

                cv2.imshow("CNN Input Preview", preview)

                # Measure inference time
                start_time = time.perf_counter()

                predictions = classifier.predict(processed)

                inference_time = (time.perf_counter() - start_time) * 1000

                # Display predictions in terminal
                print("\n--- AI Predictions ---")

                for rank, (label, confidence) in enumerate(predictions, start=1):
                    print(f"{rank}. {label}: {confidence * 100:.2f}%")

                print(f"Inference time: {inference_time:.2f} ms")

            else:
                print("Canvas is empty!")

cap.release()
cv2.destroyAllWindows()