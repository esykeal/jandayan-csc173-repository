# Midterm Project Reflection

**Vincee Ezekiel M. Jandayan**  
**CSC173 Intelligent Systems**  
**Boxing Punch Anticipation Using Pose Estimation and a Temporal Transformer**

I proposed our boxing punch anticipation project and checked that datasets were available. I helped prepare the preliminary work and worked on the model implementation. When we got further into development, I realized I had checked whether the data existed without looking closely enough at whether the annotations could support our prediction task. I found a different dataset, and our group shifted to using it close to the presentation.

I had trouble dividing the work and following up when group members were unavailable. Near the deadline, I took on more of the implementation than I had planned. I used ChatGPT for help with the code and understanding the implementation. The experience showed me that even when I understood the idea of predicting an upcoming punch from body movements, I still needed time to understand how the data, model, and evaluation fit together.

Our prototype produced an offline demo, but the validation results were weak. It achieved 43.83% accuracy and a 50.27% F1 score on the validation recording, with both missed events and false alarms. Presenting those results helped me see the difference between having a pipeline that runs and having a model that can make dependable predictions.

My main lesson was to validate the dataset before committing to an idea. Next time, I would check several sample clips against their labels, verify that the labels match what the model is supposed to predict, and run a small end-to-end experiment early. I would also set earlier checkpoints for the group so we can spot problems while there is still time to address them.
