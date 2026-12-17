# Air Pictionary browser game

From this folder, activate the existing environment and start the local server.

```bash
source ~/Desktop/AirPictionary/.venv/Scripts/activate
python -m uvicorn server:app
```

Open http://127.0.0.1:8000/ in Chrome or Edge and allow webcam access. Close the desktop game first if it is using the webcam.

- Hold the index-fingertip cursor over a button for one second to select it. Mouse and keyboard also control the menus.
- Choose Play, read the prompt, and select Start. Raise one finger to draw and two to move the pen.
- Choose **Playground** on the homepage to draw freely with the same hand gestures and tools. It has no prompts, timer, score, or AI guesses. Use **Back** or **Esc** to return to the homepage. Each Playground visit starts with a blank canvas.
- Choose **Draw** or **Erase** beside the canvas. The active tool grows larger. The same one-finger gesture applies either tool, and each round starts with Draw selected.
- Each match has three rounds with different prompts. A round ends when the AI guesses correctly or 60 seconds run out. Choose **Next round** or press **N** to reach the next prompt. The third result shows the final score.
- Choose **Clear** or press **C** to erase the sketch. Press **B** to undo the last draw or erase stroke. During a match, the timer and score continue.
- Press **Esc** to pause or resume the current round.
- The drawing screen starts with the full-opacity mirrored webcam background. Press **V** to switch between that view and the canvas alone.
- Keyboard shortcuts are **N** to open the prompt or start the next round, **C** to clear, **P** to toggle the CNN input preview, **F** for fullscreen, **Esc** to pause or resume, and **Q** to leave the round and turn off the webcam.
- The browser asks the existing CNN for a guess every two seconds. One top guess that matches the prompt at 75% confidence or higher ends the round and earns 100 points.

The browser uses the supplied title, paper plane, and hand artwork with HTML buttons. Gochi Hand is included. The browser uses KG Primary Penmanship for other text when the font is installed locally. The separate desktop demo starts with `python main.py`.

## Record air-drawing results

1. Open **Settings → Record trials**. Choose the target word and optionally enter a participant code such as `P01`.
2. Select **Start trial**. Draw for up to 60 seconds, or choose **Finish trial** when done. During a trial the app logs predictions in the background so an early correct guess does not end the drawing.
3. Select **Download CSV** from the trial setup screen. Finished and timed-out trials are saved in this browser. Leaving via **Q** saves an interrupted trial. Refreshing or closing the tab before a trial ends loses that active trial.

The CSV has one row per two-second checkpoint plus a final row per trial. Each row includes the target, top three labels and confidence scores (0 to 1), and top-1 and top-3 correctness (1 or 0). Blank guess columns indicate that the sketch had no ink at that sample. `checkpoint_seconds` is the scheduled time and `elapsed_seconds` is the actual sample time relative to **Start trial**. Missed checkpoints have no row. `first_correct_seconds` is the time of the first sampled top guess that matched the prompt and is blank when no top guess matched. Filter or group by `trial_id` to count distinct trials. No webcam frames or sketch images are included in the saved results.

## Code layout

- `server.py` starts FastAPI. `browser_routes.py` serves the site and WebSocket, `browser_session.py` manages each player's sketch and game, and `browser_api.py` provides the HTTP status, start, and camera preview endpoints. `trial_recording.py` collects prediction snapshots for each trial.
- `drawing.py`, `hand_tracking.py`, `gesture_controller.py`, `game.py`, `preprocessing.py`, and `classifier.py` are shared by the desktop and browser versions. `paths.py` resolves the model and artwork folders.
- `main.py` launches the OpenCV game. `desktop_app.py` runs the game loop, and `game_ui.py` renders its interface.
- `web/game.js` handles screens and controls, `web/camera.js` captures webcam frames, and `web/canvas.js` renders and replays strokes.
