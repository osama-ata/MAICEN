
import matplotlib.pyplot as plt
import cv2
import random
from pathlib import Path

class Visualizer:
    """Handles visualization of predictions and data."""
    def __init__(self, config):
        self.config = config

    def display_sample_predictions(self, model_path, test_images_dir, num_samples=3):
        """Runs inference on random test images and displays them."""
        # This assumes imports and trained model availability
        from ultralytics import YOLO
        
        model = YOLO(model_path)
        images = list(Path(test_images_dir).glob("*.png")) + list(Path(test_images_dir).glob("*.jpg"))
        
        if not images:
            print("No images found for visualization.")
            return

        selected = random.sample(images, min(len(images), num_samples))
        
        for img_path in selected:
            results = model.predict(source=str(img_path), conf=self.config.confidence_threshold)
            for r in results:
                # Plot results image
                im_array = r.plot()  # BGR numpy array
                im_rgb = cv2.cvtColor(im_array, cv2.COLOR_BGR2RGB)
                
                plt.figure(figsize=(10, 10))
                plt.imshow(im_rgb)
                plt.axis('off')
                plt.title(f"Prediction: {img_path.name}")
                plt.show()

    def compare_models(self, metrics_dict):
        """Plots a comparison of mAP50 scores across trained models."""
        if not metrics_dict:
            return

        model_names = []
        map_scores = []
        
        for name, metrics in metrics_dict.items():
            model_names.append(Path(name).stem)  # yolo26n.pt -> yolo26n
            map_scores.append(metrics.box.map50)
            
        plt.figure(figsize=(10, 6))
        bars = plt.bar(model_names, map_scores, color=['#4285F4', '#34A853', '#FBBC05', '#EA4335'])
        
        plt.title('Model Comparison - mAP@50')
        plt.ylabel('mAP@50 Score')
        plt.ylim(0, 1.0)
        
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                     f'{height:.3f}',
                     ha='center', va='bottom')
        
        save_path = Path(self.config.output_path) / 'model_comparison.png'
        plt.savefig(save_path)
        print(f"\\nComparison plot saved to: {save_path}")
        plt.show()
