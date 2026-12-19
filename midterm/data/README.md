# Data and Model Files

The prototype used recordings from the [Olympic Boxing Punch Classification Video Dataset](https://www.kaggle.com/datasets/piotrstefaskiue/olympic-boxing-punch-classification-video-dataset) by Stefański and Kozak. The project used annotated recordings to build binary windows. The derivative dataset of labeled short clips described in the slides is background context. The Transformer training input was the project’s 574 labeled windows from four full recordings.

Each window contains 10 consecutive frames and 17 pose keypoints for each of two boxers. During validation, the GH129681 recording supplied the held-out windows. See [Results](../results.md) for the split and metrics.

## Files used in Colab

| File | Purpose |
| --- | --- |
| [Project Drive folder](https://drive.google.com/drive/folders/14FatVbKqqSIepqAiMzyWsDCBfbPn3XN_) | Project assets and folder layout. |
| [boxing_multivideo_train_candidates.npz](https://drive.google.com/file/d/1AzmtedHTLWLm7Ua4_Ib3DoIvaZYjRru7/view?usp=sharing) | Saved labeled skeleton windows for Experiment 10. |
| [boxing_temporal_transformer.pt](https://drive.google.com/file/d/1uOtTOh2vbaahZKbZS0MLjUKZn37QgJxQ/view?usp=sharing) | Transformer checkpoint used for rendering in Experiment 11. |
| [Copy of unseen 3_ring_polygon.json](https://drive.google.com/file/d/1mRc-SFcge-H4LX0XgwOloh80YSDNavbL/view?usp=sharing) | Ring polygon for the notebook’s default demo video. |

The notebook expects the NPZ, checkpoint, and polygon under `data/olympic_boxing/skeletons/` within `Boxing_Project`. It searches for the selected source MP4 inside the dataset folder set in cell 02. Set the file locations in that cell if your Drive layout differs. Access to the Drive files depends on the owner’s sharing settings.
