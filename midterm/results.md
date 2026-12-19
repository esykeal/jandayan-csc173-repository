# Midterm Results

These are the saved outputs from [Experiment 10 and Experiment 11](Boxing_AI_Transformer.ipynb). They describe the binary **Punch Soon** prototype used in the final presentation.

## Experiment 10 — Validation

The dataset contained 574 labeled windows from four recordings, with 263 positive and 311 negative windows. During validation, 412 windows were used for training and 162 from GH129681 were held out. The validation results below came from the checkpoint selected at epoch 1. The notebook then trained a demo checkpoint on all 574 windows for five epochs.

| Metric | Validation result |
| --- | ---: |
| Accuracy | 43.83% |
| Balanced accuracy | 43.67% |
| Punch Soon precision | 45.54% |
| Punch Soon recall | 56.10% |
| Punch Soon F1 | 50.27% |
| ROC AUC | 0.4718 |

| Actual class | Predicted No Punch Soon | Predicted Punch Soon |
| --- | ---: | ---: |
| No Punch Soon | 25 | 55 |
| Punch Soon | 36 | 46 |

The model missed 36 positive windows and flagged 55 negative windows. Its ROC AUC was below 0.5 on the validation recording, so the result provides no evidence of reliable discrimination on that recording. These metrics come from the validation-stage checkpoint. The refit demo checkpoint was trained using all four recordings.

## Experiment 11 — Offline demo

The saved filtered demo processed 508 frames. It tracked the pair in 335 frames, produced a score for 223 frames (43.9%), and displayed three alert episodes. Sixteen raw scores crossed the 0.60 threshold, and ten frames displayed a filtered alert after the five-score median was applied. These counters show how the dashboard behaved. The saved run did not check the alerts against ground-truth punch onsets. The slides mention 44.3% coverage for a sample run. The 43.9% reported here is the value in the saved notebook and CSV for the filtered demo.

- [Included copy of the per-frame predictions CSV](experiment-11-predictions.csv)
- [Saved per-frame predictions CSV](https://drive.google.com/file/d/1lhN9IJ9KqV8GtmOs5V39Fu1Qy527KCSp/view?usp=sharing)
- [Saved filtered demo clip](https://drive.google.com/file/d/1epLClnaYLqjWE4oB6o54WJjkrqR4sG4j/view?usp=sharing)
