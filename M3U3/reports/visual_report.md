# 📊 PPE Detection Model Report (YOLOv8n)

This report summarizes the performance of the `ppe_detector_yolo26n` model trained using the `MAICEN_1125_M3_U3` notebook pipeline.

## 1. Executive Summary

The model was trained for **10 epochs** using the **YOLOv8 Nano** architecture (`yolo26n.pt`). It achieved high performance on the validation set, demonstrating the effectiveness of the data preparation and augmentation pipeline.

| Metric | Score | Description |
| :--- | :--- | :--- |
| **mAP@50** | **0.902** | Excellent detection accuracy at 50% IoU overlap. |
| **Precision** | **0.887** | High reliability (few false positives). |
| **Recall** | **0.831** | Good sensitivity (few missed detections). |
| **mAP@50-95** | **0.573** | Solid localization accuracy across strict IoU thresholds. |

---

## 2. Training Performance

The training curves below show stable convergence. Box loss and Classification loss decreased steadily, while Precision and Recall metrics improved consistently.

![Training Results](results.png)

> **Observation**: The model converges quickly (within ~5 epochs) and maintains stability, indicating appropriate learning rate and batch size settings.

---

## 3. Classification Accuracy

The confusion matrix highlights the model's ability to distinguish between "Helmet" and "No Helmet" (Head) classes.

![Confusion Matrix](confusion_matrix.png)

> **Analysis**: The specific class breakdown shows low overlap between classes, meaning the model effectively learned the visual distinction between a helmet and a bare head.

---

## 4. Visual Validation

Below is a comparison of **Ground Truth Labels** vs. **Model Predictions** on a validation batch.

````carousel
![Ground Truth](val_batch0_labels.jpg)
<!-- slide -->
![Model Predictions](val_batch0_pred.jpg)
````

> **Visual Inspection**: The predictions closely match the ground truth, with tight bounding boxes around the subjects.

---

## 5. Pipeline Overview

This result was achieved using the following workflow defined in `MAICEN_1125_M3_U3 - Sam 2601262133.ipynb`:

1.  **Data Ingestion**: Parsed XML annotations from the raw dataset.
2.  **Preprocessing**: Removed extraneous "Person" labels to focus on PPE.
3.  **Splitting**: Used Stratified Shuffle Split to ensure balanced classes in Train/Val/Test.
4.  **Balancing**: Applied oversampling to minority classes to prevent bias.
5.  **Training**: Fine-tuned `yolov8n` with Automatic Mixed Precision (AMP) and RAM caching.

## 6. Next Steps

- **Comparison**: Compare these results against the simpler `yolov5nu` architecture.
- **Deployment**: Export the model to ONNX or TFLite for edge deployment.
