# Air Pictionary

**A Touchless Drawing and AI Guessing Game Using Computer Vision**  
**CSC173 Deep Computer Vision Final Project**  
Mindanao State University–Iligan Institute of Technology  
**Student** — Vincee Ezekiel M. Jandayan, 2023-0284  
**Project date** — December 2026

## Abstract

Air Pictionary is a browser-based guessing game in which a player draws in the air using a standard laptop webcam. MediaPipe tracks one hand, and fingertip movement becomes strokes on a digital canvas. A lightweight PyTorch convolutional neural network (CNN) classifies a grayscale version of the evolving sketch and returns its three highest-ranked guesses. The model was developed using 40,000 Google Quick, Draw! images across 20 categories. The best configuration reached 89.18% validation accuracy and 89.02% top-1 accuracy on the 6,000 held-out digital sketches. To examine recognition during air drawing, the application also records predictions every two seconds and at the end of each trial. In a live pilot with 15 trials across 13 prompts, the final top guess was correct in 12 trials (80.0%), and the target appeared in the final top three in 13 trials (86.7%). Among the 12 trials with a correct top guess, the median time to the first correct guess was 6.01 seconds after starting. These results describe this pilot and demonstrate how the app can measure when a guess becomes correct as the drawing develops.

## Table of Contents

- [Introduction](#introduction)
- [Related Work](#related-work)
- [Methodology](#methodology)
- [Experiments & Results](#experiments--results)
- [Discussion](#discussion)
- [Ethical Considerations](#ethical-considerations)
- [Conclusion](#conclusion)
- [Installation](#installation)
- [References](#references)

## Introduction

### Problem Statement

This project investigates whether a classifier developed on conventional digital sketches can recognize objects that a player draws in the air. Webcam tracking can produce incomplete or irregular strokes. In a guessing game, it matters both whether the final sketch can be recognized and how early the correct label appears.

### Objectives

1. Train a lightweight CNN to classify 20 selected Quick, Draw! categories, with a target of at least 80% classification accuracy.
2. Convert single-hand webcam gestures into visible strokes and integrate the classifier into a browser-based guessing game.
3. Record the top three predictions during live air drawing and measure accuracy at selected time checkpoints, final accuracy, and time to the first correct top guess.

## Related Work

Zhang et al. (2020) showed how MediaPipe can estimate hand landmarks from a single RGB camera. Nayak et al. (2020) implemented _PICASSO_, a webcam guessing game that tracks a blue pointer and uses a CNN to classify the developing drawing. Air Pictionary follows that interaction pattern with bare-hand landmark tracking and a browser interface.

Li et al. (2021) evaluated _Sketch-R2CNN_ on partial digital sketches using the first 25%, 50%, or 75% of the strokes. Singh et al. (2026) evaluated _Inklude_ on real MediaPipe air drawings, retaining completed trajectories for their evaluation. Together, these works motivate a question about **recognition as bare-hand webcam sketches develop**. Air Pictionary investigates how early and how accurately a Quick, Draw!-trained CNN recognizes those sketches by saving timestamped predictions throughout each trial.

## Methodology

### Dataset

The project sampled 2,000 sketches from each of 20 classes in Google Creative Lab's Quick, Draw! dataset. The resulting 40,000 grayscale 28 × 28 images were checked for duplicates, normalized to `[0, 1]`, and split with stratification by class.

| Split         |     Images | Images per class |
| ------------- | ---------: | ---------------: |
| Training      |     28,000 |            1,400 |
| Validation    |      6,000 |              300 |
| Held-out test |      6,000 |              300 |
| **Total**     | **40,000** |        **2,000** |

The categories are stairs, ice cream, chair, fan, mountain, envelope, mug, bucket, cat, fish, ladder, clock, rainbow, door, bird, mushroom, flower, spider, watermelon, and whale.

![Samples from the selected Quick, Draw! classes](images/dataset_sample.png)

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

The implementation is in [the CNN classifier](classifier.py) and [sketch preprocessing](preprocessing.py).

### Training Configuration

The [training progress report](progress.md) logs 17 runs across 15 configurations. Trial 12 produced the highest recorded validation accuracy.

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

The initial baseline reached 88.83% validation accuracy. The tuned model reached 89.18%, an increase of 0.35 percentage points. The progress report shows a widening train–validation gap and notes that validation loss generally increased after epoch 6. The held-out evaluation reconstructed the notebook's two stratified splits with seed `42` and used the saved model without retraining. The run reproduced the notebook's validation metrics before evaluating the test split. The model ranked the correct class first on 5,341 of 6,000 test sketches and in the top three on 5,753. End-to-end latency remains unmeasured.

![Recorded training and validation accuracy curves](images/accuracy_curve.png)

![Recorded training and validation loss curves](images/loss_curve.png)

### Live Air-Drawing Pilot

The December 17, 2026 export contains 15 distinct trials, 13 prompts, and 144 logged samples. The earlier seven-trial export is included in these totals. In **Record trials**, the player chooses a target prompt and can draw for up to 60 seconds. The app records the top three guesses about every two seconds and at the end. Guesses stay hidden during the trial, and the player can continue drawing after a correct guess. All 15 recorded trials were ended manually.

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

Times are measured from **Start trial**. Checkpoint counts describe the prediction at that checkpoint. The first-correct time describes the earliest sampled moment when the target ranked first, regardless of its score. Later checkpoints contain fewer trials because some trials ended early. One trial had a blank final prediction and is included in the denominator for both final accuracy metrics.

### Demo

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

Run these commands from the project folder containing `server.py`. The local setup was checked with Python 3.13.7.

```bash
python -m pip install -r requirements.txt
python -m uvicorn server:app
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) in Chrome or Edge on the same computer and allow camera access. Keep `best_model.pth` and `hand_landmarker.task` in `models/`. For the OpenCV desktop version, run `python main.py`. See the [browser guide](WEB-README.md) for gestures, keyboard shortcuts, and CSV columns.

## References

1. Google Creative Lab. (n.d.). _The Quick, Draw! dataset_. [Dataset repository](https://github.com/googlecreativelab/quickdraw-dataset).
2. Zhang, F., Bazarevsky, V., Vakunov, A., Tkachenka, A., Sung, G., Chang, C.-L., & Grundmann, M. (2020). _MediaPipe Hands: On-device real-time hand tracking_. arXiv. [https://doi.org/10.48550/arXiv.2006.10214](https://doi.org/10.48550/arXiv.2006.10214).
3. Nayak, R. V., Upadhya, M. R., Kruthika, K. R., & Jagadish, H. (2020). PICASSO — A smart AI guessing game. _International Research Journal of Engineering and Technology, 7_(7), 5275–5279. [Paper](https://www.irjet.net/archives/V7/i7/IRJET-V7I7915.pdf).
4. Li, L., Zou, C., Zheng, Y., Su, Q., Fu, H., & Tai, C.-L. (2021). Sketch-R2CNN: An RNN-rasterization-CNN architecture for vector sketch recognition. _IEEE Transactions on Visualization and Computer Graphics_. [https://doi.org/10.1109/TVCG.2020.2987626](https://doi.org/10.1109/TVCG.2020.2987626).
5. Singh, S., Kankanala, S. R., Chen, W., & Masum, M. (2026). Inklude: A conditional generative model for stylized air-drawing augmentation. _Machine Learning with Applications, 26_, 101027. [https://doi.org/10.1016/j.mlwa.2026.101027](https://doi.org/10.1016/j.mlwa.2026.101027).
