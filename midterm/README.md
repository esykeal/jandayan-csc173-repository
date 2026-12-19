# Boxing Punch Anticipation Using Pose Estimation and a Temporal Transformer

**CSC173 Intelligent Systems · Group midterm prototype**

This project investigated whether recent pose observations in boxing footage could support a binary prediction of **Punch Soon** or **No Punch Soon**. We used pretrained YOLOv8n-Pose to extract keypoints and trained our own PyTorch Temporal Transformer on labeled windows. Each observation contained 10 consecutive frames of two boxers.

The checkpoint selected during validation achieved **43.83% accuracy**, **50.27% F1**, and **0.4718 ROC AUC** on 162 windows from one recording excluded from that training split. The offline dashboard demonstrated how the model score could be displayed over a recorded match.

## Submission files

| File | Purpose |
| --- | --- |
| [Boxing_AI_Transformer.ipynb](Boxing_AI_Transformer.ipynb) | Training code, validation outputs, and the offline video demo. |
| [Data and model files](data/README.md) | Dataset source and links to the saved inputs and checkpoint. |
| [Results](results.md) | Validation metrics, confusion matrix, and demo statistics. |
| [Ethics and limitations](ethics-and-limitations.md) | Evaluation limits and considerations for using footage. |
| [Team contributions](roles-and-contributions.md) | Work contributed by each group member. |
| [Presentation](presentation/presentation-link.md) | Final slides and the saved filtered Transformer demo. |
| [Individual reflection](Jandayan_Vincee_Midterm_Reflection.md) | Vincee's account of his work and what he learned. |
| [Notebook location](notebooks/README.md) | Link to the single submission notebook. |

## Run the notebook

1. Open [Boxing_AI_Transformer.ipynb](Boxing_AI_Transformer.ipynb) in Google Colab. Run cells **01** and **02** to install the packages, mount Drive, and set the project path. The defaults use `/content/drive/MyDrive/Boxing_Project` and a video named `Copy of unseen 3`.
2. Use the [data guide](data/README.md) to locate the video, ring polygon, and checkpoint. The notebook needs access to these Drive files. Run the polygon check to verify that the polygon exists for the selected recording.
3. Run **Experiment 11** with the saved checkpoint to render the offline demo. **Experiment 10** is only needed to reproduce training. It writes a checkpoint to the configured model path, so use a separate working copy of the checkpoint if you want to preserve the saved version.

No training is required to view the [saved video and slides](presentation/presentation-link.md).

## AI Use Declaration

I used ChatGPT to help write and revise the boxing midterm project code, including the Colab notebook. I also used it to help draft and organize the project documentation, revise the wording of my individual reflection, and maintain records of the experiments and results. The experiences and lessons described in my reflection are my own. The scores reported here come from the saved model evaluation and recorded demo outputs.
