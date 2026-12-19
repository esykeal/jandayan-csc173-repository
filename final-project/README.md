# Air Pictionary

**CSC173 Intelligent Systems Final Project**  
Mindanao State University–Iligan Institute of Technology  
Vincee Ezekiel M. Jandayan, 2023-0284  
1st Semester, AY 2026-2027

## Abstract

Sketches created using webcam hand tracking may have gaps and irregularities which negatively affect classification of the sketch by methods trained on complete digital sketches. Air Pictionary was created to investigate how well and how soon such a classifier could recognize objects being drawn in the air. Using MediaPipe to track a player's fingertip to create strokes on a canvas, sketches were classified in real-time using a convolutional neural network trained on 28,000 sketches from 20 categories in the Quick, Draw! dataset. The network was evaluated on 6,000 withheld digital sketches, and in a pilot study of 15 air-drawing trials across 13 object prompts, predictions were made approximately every 2 seconds. On the withheld digital sketches, the network achieved 89.02% and 95.88% accuracy in the top 1 and 3 predictions, respectively. Of the 15 air drawings in the pilot, the correct object was in the top prediction 12 times (80.0%). Of those 12 drawings, the median time to the first correct prediction was 6.01 seconds. With more participants and varying lighting conditions, predictions made during sketch creation could be used to assess various aspects of a recognition system.

## Table of Contents

- [Introduction](#introduction)
- [Related Work](#related-work)
- [Methodology](#methodology)
- [Experiments & Results](#experiments--results)
- [Demonstration](#demonstration)
- [Discussion](#discussion)
- [Ethical Considerations](#ethical-considerations)
- [Conclusion](#conclusion)
- [Installation](#installation)
- [How to Play](#how-to-play)
- [Record Air-Drawing Trials](#record-air-drawing-trials)
- [Code Layout](#code-layout)
- [AI Use Declaration](#ai-use-declaration)
- [References](#references)

## Introduction

### Problem Statement

This project investigates whether a classifier developed on conventional digital sketches can recognize objects that a player draws in the air. Webcam tracking can produce incomplete or irregular strokes. In a guessing game, it matters both whether the final sketch can be recognized and how early the correct label appears.

### Objectives

1. Train a lightweight CNN to classify 20 selected Quick, Draw! categories, with a target of at least 80% classification accuracy.
2. Convert single-hand webcam gestures into visible strokes and integrate the classifier into a browser-based guessing game.
3. Record the top three predictions during live air drawing and measure accuracy at selected time checkpoints, final accuracy, and time to the first correct top guess.

## Related Work

Zhang et al. (2020) introduced MediaPipe Hands, a pipeline for estimating hand landmarks from a single RGB camera. Nayak et al. (2020) used webcam input for _PICASSO_, a guessing game that tracks a colored pointer and uses a CNN to classify the sketch. Air Pictionary uses bare-hand landmarks in a browser-based game so the player can draw with an index finger.

Li et al. (2021) tested Sketch-R2CNN using the first 25%, 50%, and 75% of the strokes in digital sketches. Their experiment shows how recognition can be evaluated at different stages of a drawing. Singh et al. (2026) used MediaPipe to capture air-drawn trajectories in _Inklude_, which recognizes the sketch category before generating a stylized image.

These studies motivate the evaluation in this project. Air Pictionary records predictions as bare-hand webcam drawings develop, then measures final accuracy and the time to the first correct top guess. The evaluation uses a classifier trained on digital sketches, which lets the pilot examine how it performs on drawings made through a different input method.

## Methodology

### Dataset

The project sampled 2,000 sketches from each of 20 classes in the Quick, Draw! dataset (Google Creative Lab, n.d.). The resulting 40,000 grayscale 28 × 28 images were checked for duplicates, normalized to `[0, 1]`, and split with stratification by class.

| Split         |     Images | Images per class |
| ------------- | ---------: | ---------------: |
| Training      |     28,000 |            1,400 |
| Validation    |      6,000 |              300 |
| Held-out test |      6,000 |              300 |
| **Total**     | **40,000** |        **2,000** |

The categories are stairs, ice cream, chair, fan, mountain, envelope, mug, bucket, cat, fish, ladder, clock, rainbow, door, bird, mushroom, flower, spider, watermelon, and whale.

![Samples from the selected Quick, Draw! classes](airpictionary/images/dataset_sample.png)

### Architecture

The browser captures webcam frames and sends them over a WebSocket to a local FastAPI server. MediaPipe tracks one hand. A raised index finger draws, and raising the index and middle fingers together moves the cursor without drawing. The canvas preserves the sketch independently of the webcam background.

For inference, OpenCV crops the ink to its bounding box, centers it in a padded square, and resizes it to 28 × 28. The normalized image goes to the PyTorch CNN running on the CPU. The browser receives the three highest-ranked class labels and their softmax scores.

| CNN stage                | Configuration                                                                                  |
| ------------------------ | ---------------------------------------------------------------------------------------------- |
| Input                    | 1 × 28 × 28 grayscale sketch                                                                   |
| Convolutional block 1    | 3 × 3 convolution, 1 → 32 channels, ReLU, and 2 × 2 max pooling                                |
| Convolutional block 2    | 3 × 3 convolution, 32 → 64 channels, ReLU, and 2 × 2 max pooling                               |
| Classifier               | Flatten 3,136 features, dense layer with 128 units, ReLU, dropout, and a 20-class output layer |
| **Trainable parameters** | **422,932**                                                                                    |

The implementation is in [the CNN classifier](airpictionary/guessing/classifier.py) and [sketch preprocessing](airpictionary/guessing/preprocessing.py).

### Training Configuration

The [training progress report](progress.md) records 17 runs across 15 configurations. Trial 12 produced the highest recorded validation accuracy. The progress report describes the training stage, and this README includes the later held-out evaluation and air-drawing pilot.

| Setting               | Trial 12 |
| --------------------- | -------: |
| Optimizer             |     Adam |
| Learning rate         |    0.001 |
| Batch size            |       32 |
| Dropout               |     0.30 |
| Epochs scheduled      |       15 |
| Best validation epoch |       10 |

## Experiments & Results

### Quick, Draw! Evaluation

| Metric          | Training | Validation | Held-out test |
| --------------- | -------: | ---------: | ------------: |
| Loss            |   0.1185 |     0.4279 |        0.4152 |
| Top-1 accuracy  |   96.79% | **89.18%** |    **89.02%** |
| Top-3 accuracy  |        — |     95.28% |    **95.88%** |
| Macro precision |   96.83% |     89.38% |        89.13% |
| Macro recall    |   96.79% |     89.18% |        89.02% |
| Macro F1        |   96.80% |     89.24% |        89.03% |

The initial baseline reached 88.83% validation accuracy. Trial 12 reached 89.18%, a gain of 0.35 percentage points. Validation loss generally rose after epoch 6 while training loss continued to fall, suggesting overfitting. The checkpoint was selected using validation accuracy.

The held-out evaluation reconstructed the notebook's two stratified splits with seed `42` and evaluated the saved checkpoint without retraining. The run reproduced the recorded validation metrics, then evaluated the 6,000 held-out sketches. The correct category ranked first for 5,341 sketches and appeared in the top three for 5,753.

![Recorded training and validation accuracy curves](airpictionary/images/accuracy_curve.png)

![Recorded training and validation loss curves](airpictionary/images/loss_curve.png)

### Live Air-Drawing Pilot

The final December 17, 2026 export contains 15 distinct trials across 13 prompts and 144 logged samples. These totals already include the earlier seven-trial export. In **Record trials**, the player chooses a target and can draw for up to 60 seconds. The app records the top three guesses about every two seconds and at the end, with guesses hidden during the trial. The player can continue drawing after a correct guess. All 15 trials ended manually.

| Pilot measure                                                          |        Result |
| ---------------------------------------------------------------------- | ------------: |
| Correct final top guess                                                | 12/15 (80.0%) |
| Target in final top three                                              | 13/15 (86.7%) |
| Median time to first correct top guess, among the 12 trials with one   |        6.01 s |
| Range of first-correct times, among those same trials                  |  2.02–14.04 s |
| Correct top guess reached the game's 75% score threshold at least once |  9/15 (60.0%) |

| Scheduled checkpoint | Trials with a sample | Correct top guess | Target in top three |
| -------------------- | -------------------: | ----------------: | ------------------: |
| 2 s                  |                   15 |                 1 |                   2 |
| 4 s                  |                   15 |                 4 |                   6 |
| 6 s                  |                   15 |                 7 |                   9 |
| 8 s                  |                   14 |                 8 |                  11 |
| 10 s                 |                   13 |                 8 |                  10 |

Times are measured from **Start trial**. The first-correct time is the earliest sampled moment when the target ranked first at any score. It includes the time the player spent drawing. End-to-end system latency was not measured. Some trials ended before the later checkpoints. Both final-accuracy calculations include one trial with a blank final prediction.

## Demonstration

- **Demo video** — [Watch the gameplay demo](https://drive.google.com/file/d/1bCcAzIIzdKeVfD6N84kc1pCuL1I8HMOH/view?usp=sharing)
- **Project presentation** — [Watch the recorded presentation](https://drive.google.com/file/d/1WCFJaESJ0F9ZpPb5Jie7pqcs-ISUlSFf/view?usp=sharing)
- **PowerPoint slides** — [View the slide deck in Canva](https://canva.link/d8149evlor7cewn)

### Game modes

- **Play** runs three rounds of up to 60 seconds each. A correct top guess with a score of at least 75% ends the round and awards 100 points.
- **Playground** provides an untimed canvas with drawing, erasing, and undo.
- **Settings → Record trials** runs the evaluation mode. Select **Finish trial** or let the timer expire, then use **Download CSV** to export the saved predictions.

## Discussion

- **Early recognition and game success measure different outcomes.** In one ice cream trial, the target ranked first at 8.07 seconds and reached the game's score threshold at 30.05 seconds. Both measures help describe what a player experiences.
- **The pilot reflects a limited set of drawings.** It covers 13 of the 20 supported prompts, and only one distinct participant code appears in the export. Two trials lack a participant code. The results support an initial observation about these trials. Repeating the prompts across more players would support a broader estimate.
- **Predictions can change mid-sketch.** In the clock trial, the model guessed correctly early, switched to other labels, and later returned to the correct answer. Keeping the full time series captures changes that final accuracy alone would miss.

## Ethical Considerations

The browser uses webcam frames for live hand tracking on the local server. The trial CSV contains prediction data, timestamps, prompts, and optional participant codes. It contains no webcam video or sketch images. Participant codes can be used in place of names. Any repeat study with additional participants should explain what is recorded before collecting trials and keep the exported data private.

## Conclusion

Air Pictionary combines webcam hand tracking and a lightweight sketch classifier in a playable browser demo. The best training configuration reached 89.18% validation accuracy and 89.02% held-out test accuracy on Quick, Draw!. The live air-drawing pilot had 12 correct final top guesses in 15 trials. The pilot also showed that correct guesses can appear before a drawing is finished and can change as the player adds strokes. A larger, balanced trial set would help estimate how performance varies across players and prompts.

## Installation

Clone or download the repository, then open its root folder in VS Code. You need Python 3.13, a webcam, and a recent version of Chrome or Edge. The local Windows setup used Python 3.13.7. The model files are included in `final-project/airpictionary/models/`.

From the repository root, run these commands in **Git Bash**:

```bash
cd final-project/airpictionary
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python -m uvicorn server:app
```

In **Windows PowerShell**, you can run the virtual environment's Python directly:

```powershell
Set-Location final-project/airpictionary
python -m venv .venv
& ./.venv/Scripts/python.exe -m pip install -r requirements.txt
& ./.venv/Scripts/python.exe -m uvicorn server:app
```

Leave the terminal running and open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) on the same device. Allow camera access in the browser. If the camera is busy, close any other app using it and try again. On a later visit, start Uvicorn from the same folder using the existing virtual environment. Press **Ctrl+C** in the terminal to stop the server.

### Desktop version

From `final-project/airpictionary/`, run `python main.py` with the virtual environment active in Git Bash, or `& ./.venv/Scripts/python.exe main.py` in PowerShell. Close the browser app or turn off its camera before opening the desktop game.

## How to Play

1. Select **Play**, read the prompt, and choose **Start**. You can click a menu button or hold the index-fingertip cursor over it for one second.
2. Raise one index finger to draw. Raise your index and middle fingers together to move the cursor without making a stroke. Use **Draw** or **Erase** to choose the active tool.
3. Each match has three rounds of up to 60 seconds. A correct top guess with a score of at least 75% earns 100 points and ends the round. Select **Next round** to continue.

Choose **Playground** for a blank canvas with no time limit, prompts, or guesses. Select **Back** or press **Esc** to return to the homepage.

| Key     | Action                                            |
| ------- | ------------------------------------------------- |
| **N**   | Open the prompt or start the next round.          |
| **C**   | Clear the canvas.                                 |
| **B**   | Undo the last draw or erase stroke.               |
| **Esc** | Pause or resume a round.                          |
| **V**   | Show or hide the mirrored webcam background.      |
| **P**   | Toggle the preview of the sketch sent to the CNN. |
| **F**   | Toggle fullscreen.                                |
| **Q**   | Leave the current round and turn off the webcam.  |

## Record Air-Drawing Trials

1. Open **Settings → Record trials**, choose a prompt, and optionally enter a participant code.
2. Choose **Start trial** and draw for up to 60 seconds. The app records guesses in the background so an early correct guess can be followed by more drawing. Select **Finish trial** when done.
3. Select **Download CSV** from the setup screen. Finished and timed-out trials are saved in the current browser. Pressing **Q** saves an interrupted trial. Refreshing or closing the tab before the trial ends loses that active trial.

The CSV contains the top three labels and scores, correctness flags, and timestamps. `checkpoint_seconds` is the scheduled checkpoint. `elapsed_seconds` is the actual time since **Start trial**. `first_correct_seconds` records when the target first ranked first, and `trial_id` identifies which rows belong to the same trial. Webcam frames and sketch images are excluded from the export.

## Code Layout

| Path inside `airpictionary/` | Purpose                                                                     |
| ---------------------------- | --------------------------------------------------------------------------- |
| `server.py`                  | Starts the FastAPI browser app.                                             |
| `browser/`                   | Browser routes, HTTP endpoints, and the state of each player’s session.     |
| `drawing/`                   | Hand tracking, gesture filtering, and the drawing canvas.                   |
| `guessing/`                  | Sketch preprocessing and CNN inference.                                     |
| `gameplay/`                  | Shared rules for prompts, timers, wins, and scoring.                        |
| `evaluation/`                | Trial logging and time to the first correct guess.                          |
| `paths.py`                   | Shared paths to the app files and saved models.                             |
| `desktop/`                   | OpenCV desktop app and interface. Run it through `main.py`.                 |
| `web/`                       | Browser pages, styles, camera capture, drawing interface, and CSV download. |
| `test_game.py`               | Checks the game rules using simulated guesses.                              |

## AI Use Declaration

I used ChatGPT to help write and revise the Air Pictionary application code, including the website. I also used it to help draft and organize the project documentation and maintain records of the experiments and results. The scores reported here come from the saved model evaluation and the recorded air-drawing trials.

## References

Google Creative Lab. (n.d.). _The Quick, Draw! dataset_ [Data set]. GitHub. https://github.com/googlecreativelab/quickdraw-dataset

Li, L., Zou, C., Zheng, Y., Su, Q., Fu, H., & Tai, C.-L. (2021). Sketch-R2CNN: An RNN-rasterization-CNN architecture for vector sketch recognition. _IEEE Transactions on Visualization and Computer Graphics, 27_(9), 3745–3754. https://doi.org/10.1109/TVCG.2020.2987626

Nayak, R. V., Upadhya, M. R., Kruthika, K. R., & Jagadish, H. (2020). PICASSO: A smart AI guessing game. _International Research Journal of Engineering and Technology, 7_(7), 5275–5279. https://www.irjet.net/archives/V7/i7/IRJET-V7I7915.pdf

Singh, S., Kankanala, S. R., Chen, W., & Masum, M. (2026). Inklude: A conditional generative model for stylized air-drawing augmentation. _Machine Learning with Applications, 26_, Article 101027. https://doi.org/10.1016/j.mlwa.2026.101027

Zhang, F., Bazarevsky, V., Vakunov, A., Tkachenka, A., Sung, G., Chang, C.-L., & Grundmann, M. (2020). _MediaPipe Hands: On-device real-time hand tracking_ [Preprint]. arXiv. https://doi.org/10.48550/arXiv.2006.10214

## Github page

[GitHub Page](https://esykeal.github.io/jandayan-csc173-repository/final-project/)
