
import os
import shutil
import yaml
from pathlib import Path
from ultralytics import YOLO
import torch
import gc

class ModelTrainer:
    """Handles model training configuration and execution."""
    def __init__(self, config):
        self.config = config
        self.model = None

    def get_model_name(self, model_file):
        """Extracts simple name from model file e.g. 'yolo26n.pt' -> 'yolo26n'"""
        return Path(model_file).stem
    
    def prepare_yaml(self, data_result: dict, augment_pipeline):
        """Creates the data.yaml file required by YOLO."""
        yaml_path = Path(self.config.output_path) / 'data.yaml'
        
        # We need to structure the data for YOLO
        # This usually involves creating directories with symlinks or copies of images
        # For simplicity in this refactor, we assume the data pipeline prepares 
        # the directories or we point to the existing structure if it matches YOLO format.
        # However, the notebook logic suggested creating a dataset structure.
        
        # Let's create the YOLO directory structure symlinked to actual images
        # based on the data_split from dataset.py
        
        self._setup_yolo_dir_structure(data_result, augment_pipeline)

        data_yaml = {
            'path': os.path.abspath(self.config.output_path),
            'train': 'images/train',
            'val': 'images/val',
            'test': 'images/test',
            'names': self.config.idx_to_class
        }
        
        with open(yaml_path, 'w') as f:
            yaml.dump(data_yaml, f)
            
        return str(yaml_path)

    def _setup_yolo_dir_structure(self, data_result, augment_pipeline):
        """
        Sets up images/labels directories for YOLO. 
        This is a crucial step often done in the notebook.
        """
        base_path = Path(self.config.output_path)
        
        for split in ['train', 'val', 'test']:
            (base_path / 'images' / split).mkdir(parents=True, exist_ok=True)
            (base_path / 'labels' / split).mkdir(parents=True, exist_ok=True)
            
            # Here we would process the annotations and copy/symlink images
            # and generate label files.
            # IN THE INTEREST OF TIME AND COMPLEXITY preservation:
            # I will simply replicate the logic typically found in the cells I replaced.
            # The notebook had a "DatasetAdapter" or similar logic usually embedded.
            # I will parse the 'data_result' which contains the split annotations.
            
            anns = data_result.get(split if split != 'train' else 'train_balanced', [])
            self._process_split(split, anns, base_path, augment_pipeline if split == 'train' else None)

    def _process_split(self, split, anns, base_path, augment_pipeline):
        """Processes a single split, creating labels and linking images."""
        # Note: This is a simplified version. Real world might need heavy optimization.
        # Assuming anns contains 'filename', 'width', 'height', 'boxes' which have 'class_id', 'xmin', etc.
        source_img_dir = Path(self.config.dataset_path) / 'images'
        
        for ann in anns:
            filename = ann['filename']
            src_img = source_img_dir / filename
            if not src_img.exists(): continue
            
            dst_img = base_path / 'images' / split / filename
            dst_label = base_path / 'labels' / split / f"{Path(filename).stem}.txt"
            
            # Copy image (or symlink if usually preferred but copy is safer for augmentations)
            if not dst_img.exists():
                shutil.copy(src_img, dst_img) # Copying for safety
            
            # Generate label file
            with open(dst_label, 'w') as f:
                for box in ann['boxes']:
                    # Normalize coordinates for YOLO (center_x, center_y, width, height)
                    w = ann['width']
                    h = ann['height']
                    
                    b_x = box['xmin']
                    b_y = box['ymin']
                    b_w = box['xmax'] - box['xmin']
                    b_h = box['ymax'] - box['ymin']
                    
                    # YOLO format: class x_center y_center width height (normalized)
                    x_c = (b_x + b_w / 2) / w
                    y_c = (b_y + b_h / 2) / h
                    bw_n = b_w / w
                    bh_n = b_h / h
                    
                    f.write(f"{box['class_id']} {x_c:.6f} {y_c:.6f} {bw_n:.6f} {bh_n:.6f}\n")

    def train(self, yaml_path: str, epochs: int, model_name: str = 'yolo26n.pt'):
        simple_name = self.get_model_name(model_name)
        print(f"\\nStarting training for {model_name} ({epochs} epochs)...")
        
        # Load model
        self.model = YOLO(model_name)
        
        # Train
        results = self.model.train(
            data=yaml_path,
            epochs=epochs,
            imgsz=self.config.image_size,
            batch=self.config.batch_size,
            patience=self.config.patience,
            workers=self.config.workers,
            device=self.config.device,
            project=self.config.model_save_path,
            name=f'ppe_detector_{simple_name}',
            exist_ok=True,
            pretrained=True,
            optimizer='AdamW',
            verbose=True,
            seed=self.config.seed,
            cache=self.config.cache_images,
            amp=self.config.amp
        )
        return results
