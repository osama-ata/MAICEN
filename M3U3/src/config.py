
import os
import random
import torch
import numpy as np
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict

@dataclass
class Config:
    # Paths
    dataset_path: str = "./data"
    output_path: str = "./outputs"
    model_save_path: str = "./models"

    # Classes
    class_names: List[str] = field(default_factory=lambda: ['Helmet', 'Head'])
    class_to_idx: Dict[str, int] = field(default_factory=lambda: {
        'Helmet': 0, 'Head': 1, 'helmet': 0, 'head': 1
    })
    idx_to_class: Dict[int, str] = field(default_factory=lambda: {0: 'Helmet', 1: 'Head'})

    # Hardware & Training
    image_size: int = 640
    batch_size: int = 32 # Increased for speed
    num_epochs: int = 10
    learning_rate: float = 0.01
    patience: int = 5
    workers: int = 8 # Increased per optimization plan
    confidence_threshold: float = 0.25 # Safety threshold for evaluation

    # Optimization
    cache_images: bool = True # Enabled for speed (requires RAM)
    amp: bool = True # Automatic Mixed Precision
    
    # Models to compare (Simpler architectures)
    models_to_train: List[str] = field(default_factory=lambda: ['yolo26n.pt', 'yolov5nu.pt'])

    # Reproducibility
    seed: int = 42
    
    device: str = field(init=False)

    def __post_init__(self):
        # Hardware Check
        if torch.backends.mps.is_available():
            self.device = "mps"
        elif torch.cuda.is_available():
            self.device = "cuda"
        else:
            self.device = "cpu"

        # Create directories
        Path(self.output_path).mkdir(parents=True, exist_ok=True)
        Path(self.model_save_path).mkdir(parents=True, exist_ok=True)
        
        # Seeding
        random.seed(self.seed)
        np.random.seed(self.seed)
        torch.manual_seed(self.seed)
        if self.device == "cuda":
            torch.cuda.manual_seed_all(self.seed)
