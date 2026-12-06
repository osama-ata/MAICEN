
from ultralytics import YOLO
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix
import numpy as np
from pathlib import Path

class Evaluator:
    """Handles model evaluation and metric calculation."""
    def __init__(self, config):
        self.config = config

    def evaluate(self, model_path, test_data_path):
        """Runs validation on the test set."""
        print(f"\\nValidating model from: {model_path}")
        model = YOLO(model_path)
        
        # Validate
        metrics = model.val(
            data=test_data_path,
            split='test',
            device=self.config.device,
            project=self.config.output_path,
            name='evaluation'
        )
        
        print(f"\\nTest Metrics:")
        print(f"  • Precision: {metrics.box.mp:.3f}")
        print(f"  • Recall:    {metrics.box.mr:.3f}")
        print(f"  • mAP50:     {metrics.box.map50:.3f}")
        print(f"  • mAP50-95:  {metrics.box.map:.3f}")
        
        return metrics

    def plot_confusion_matrix(self, metrics):
        """Plots confusion matrix from metrics if available."""
        # YOLOv8 automatically generates confusion matrix in the output dir.
        # This method can be used if custom plotting is needed.
        pass
