# CSC173 Deep Computer Vision Project Proposal

**Student:** Vincee Ezekiel M. Jandayan, 2023-0284  
**Date:** December 04, 2026

## 1. Project Title

Air Pictionary: A Touchless Drawing and AI Guessing Game Using Computer Vision

## 2. Problem Statement

Drawing and guessing games such as Google Quick, Draw! allow users to interact with artificial intelligence through digital sketches. This project aims to explore an alternative way of playing these games by using hand movements instead of a mouse or touchscreen. Air Pictionary will use a webcam to track the player's hand movements and translate them into visible drawings on a digital canvas. A trained deep learning model will then attempt to recognize and guess the drawing in real time.

## 3. Objectives

- Develop and train a convolutional neural network (CNN) capable of recognizing 20 selected drawing categories from the Google Quick, Draw! dataset, targeting a classification accuracy of at least 80%.
- Implement a complete deep learning pipeline, including data preprocessing, model training, validation, and evaluation.
- Integrate webcam-based hand tracking using MediaPipe to enable users to draw on a digital canvas through hand movements.
- Develop an interactive Pictionary-style game that generates random drawing prompts and provides real-time AI guesses.
- Evaluate the model's performance using accuracy, precision, recall, F1-score, and inference time.

## 4. Dataset Plan

- **Source:** Google Quick, Draw! Dataset, which contains over 50 million drawings across 345 categories. The project uses a subset of 40,000 grayscale drawing images with a resolution of 28 × 28 pixels.
- **Classes:** 20 selected categories: stairs, ice cream, chair, fan, mountain, envelope, mug, bucket, cat, fish, ladder, clock, rainbow, door, bird, mushroom, flower, spider, watermelon, and whale.
- **Acquisition:** The dataset was downloaded from the official Quick, Draw! repository in NumPy (.npy) format. A total of 2,000 drawings were randomly sampled from each category to ensure a balanced class distribution.

## 5. Technical Approach

- **Architecture Sketch:** Webcam Input → MediaPipe Hand Tracking → Digital Drawing Canvas → Image Preprocessing → CNN Classification → Real-Time AI Guess → Game Feedback
- **Model:** A lightweight custom Convolutional Neural Network (CNN) trained on the Google Quick, Draw! dataset to recognize sketches across 20 selected drawing categories.
- **Framework:** PyTorch for model development and training, MediaPipe for hand tracking, and OpenCV for webcam input and image processing.
- **Hardware:** Google Colab with GPU acceleration for model training and a local laptop with a standard webcam for application development and testing.

## 6. Expected Challenges & Mitigations

- **Challenge:** Low-quality built-in laptop camera and unstable hand tracking.
  - **Solution:** Ensure adequate lighting and apply coordinate smoothing to reduce shaky drawing strokes.

- **Challenge:** Drawing in the air vs. drawing with a mouse.
  - **Solution:** Apply data augmentation that will add small distortions and evaluate the model using actual air-drawn sketches.

- **Challenge:** Visually similar sketches might lead to inaccurate predictions.
  - **Solution:** Improve model performance through training, hyperparameter tuning, and confidence thresholding.

- **Challenge:** Accidental strokes during air drawing.
  - **Solution:** Implement specific hand gestures for drawing and moving without drawing.

- **Challenge:** Maintaining real-time performance on a standard laptop.
  - **Solution:** Use a lightweight CNN and optimize the frequency of sketch predictions.
