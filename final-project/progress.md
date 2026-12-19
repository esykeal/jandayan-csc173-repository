# CSC173 Deep Computer Vision Project Progress Report

**Student:** Vincee Ezekiel M. Jandayan, 2023-0284  
**Date:** December 13, 2026  
**Repository:** https://github.com/esykeal/jandayan-csc173-repository

## 📊 Current Status

| Milestone             | Status                      | Notes                                                        |
| --------------------- | --------------------------- | ------------------------------------------------------------ |
| Dataset Preparation   | ✅ Completed                | 40,000 images downloaded and preprocessed                    |
| Initial Training      | ✅ Completed                | Custom lightweight CNN trained from scratch                  |
| Baseline Evaluation   | ✅ Completed                | 88.83% validation accuracy                                   |
| Hyperparameter Tuning | ✅ Initial tuning completed | 17 training runs, with a best validation accuracy of 89.18%  |
| Hand Tracking         | ✅ Completed                | MediaPipe integrated with the built-in laptop camera         |
| Air Drawing           | ✅ Completed                | Gesture-based drawing and webcam drawing overlay implemented |
| CNN Integration       | ⏳ Pending                  | Integration of the trained CNN into the application          |

## 1. Dataset Progress

- **Total images:** 40,000
- **Train/Val/Test split:** 70%/15%/15% (28,000/6,000/6,000)
- **Classes implemented:** 20 categories: stairs, ice cream, chair, fan, mountain, envelope, mug, bucket, cat, fish, ladder, clock, rainbow, door, bird, mushroom, flower, spider, watermelon, and whale.
- **Preprocessing applied:** Reshaping into 28 × 28 grayscale images, pixel normalization, duplicate checking, and stratified dataset splitting.
- **Dataset source:** [Google Quick, Draw! Dataset](https://github.com/googlecreativelab/quickdraw-dataset)

**Sample data preview:**

![Dataset Sample](airpictionary/images/dataset_sample.png)

## 2. Training Progress

A custom lightweight Convolutional Neural Network (CNN) with 422,932 trainable parameters was developed and trained from scratch using PyTorch. A total of 17 training runs across 15 hyperparameter configurations were conducted to evaluate different optimizers, learning rates, batch sizes, dropout rates, and numbers of epochs.

**Best Model Configuration (Trial 12)**

| Hyperparameter       | Value         |
| -------------------- | ------------- |
| Optimizer            | Adam          |
| Learning Rate        | 0.001         |
| Epochs               | 15            |
| Batch Size           | 32            |
| Dropout              | 0.3           |
| Best Epoch           | 10            |
| Trainable Parameters | 422,932       |
| Training Duration    | 40.85 seconds |

**Training Curves (so far)**

![Loss Curve](airpictionary/images/loss_curve.png)

![Accuracy Curve](airpictionary/images/accuracy_curve.png)

The training loss continuously decreased, while the validation loss generally increased after Epoch 6, indicating signs of overfitting. The model achieved its highest validation accuracy of 89.18% at Epoch 10.

**Current Metrics:**

| Metric    |  Train |    Val |
| --------- | -----: | -----: |
| Loss      | 0.1185 | 0.4279 |
| Accuracy  | 96.79% | 89.18% |
| Precision | 96.83% | 89.38% |
| Recall    | 96.79% | 89.18% |
| F1-score  | 96.80% | 89.24% |

The metrics were obtained by evaluating the saved best-performing checkpoint. Precision, recall, and F1-score were calculated using macro averaging. Final test set evaluation has not yet been conducted.

## 3. Challenges Encountered & Solutions

| Issue                                                                    | Status       | Resolution                                                                                                           |
| ------------------------------------------------------------------------ | ------------ | -------------------------------------------------------------------------------------------------------------------- |
| Overfitting during training                                              | ⏳ Ongoing   | Experimented with different dropout rates and saved the checkpoint with the highest validation accuracy              |
| Colab runtime disconnection                                              | ✅ Addressed | Implemented automatic saving of model weights, training logs, configurations, and experiment results to Google Drive |
| Difficulty detecting pointing gestures using the built-in laptop camera  | ✅ Improved  | Reduced MediaPipe's minimum hand detection confidence from 0.5 to 0.3                                                |
| Limited camera coverage when using two hands                             | ✅ Addressed | Switched to single-handed drawing and movement gestures                                                              |
| Differences between conventional digital sketches and air-drawn sketches | ⏳ Pending   | Evaluate the CNN using actual air-drawn sketches and explore data augmentation                                       |

## 4. Next Steps (Before Final Submission)

- [ ] Improve drawing smoothness through coordinate smoothing.
- [ ] Implement sketch preprocessing for CNN classification.
- [ ] Integrate the trained CNN into the Air Pictionary application.
- [ ] Implement real-time AI guessing.
- [ ] Develop game mechanics, including random drawing prompts, timer, and scoring.
- [ ] Evaluate the model using the test dataset and actual air-drawn sketches.
- [ ] Measure model inference time.
- [ ] Conduct further model optimization if necessary.
- [ ] Record a 5-minute demonstration video.
- [ ] Write the complete README.md with results.

## Local browser version

- The browser game runs at /play. It uses the separate artwork files and built-in HTML controls.
- It uses the existing MediaPipe model, drawing logic, and CNN checkpoint. The OpenCV demo remains available through `python main.py` from `airpictionary/`.

## Browser gameplay updates

- The root URL opens the homepage, and /health is the server status page.
- Browser rounds last 60 seconds. Clear erases drawing and guesses and resets the matching streak while the round timer continues.
- The browser sends a new camera frame when ready and keeps one frame in flight. Tracking still uses 640 × 360.

- The browser game has keyboard shortcuts for clear, round start, CNN preview, fullscreen, pause, and quit. Show camera switches between a mirrored webcam background and the canvas alone during a round.

- Browser matches now contain three distinct prompts. One correct top guess at 75% confidence ends the round and awards 100 points. Timeouts also finish a round. After round three, the game shows the final score and offers a new match.

- Press B to undo one stroke. Undo updates the sketch used by the classifier while preserving the round timer and score. Clear (C) is the only visible button while drawing. Use Esc for pause and V to switch the webcam background.
- The browser prepares the newest camera frame while the server tracks the previous frame, keeping one tracking request in flight.
