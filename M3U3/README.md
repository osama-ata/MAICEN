# 🏗️ PPE Compliance Detection System (YOLO26n)

This project implements an advanced Personal Protective Equipment (PPE) detection system using **YOLOv8**. It is designed to detect and classify workers as either wearing a "Helmet" or just having an exposed "Head".

This repository has been refactored from a monolithic Jupyter Notebook into a production-ready, modular Python package.

## 🚀 Key Features

- **State-of-the-Art Detection**: Utilizes Ultralytics YOLOv8 (supporting Nano, Small, Medium architectures).
- **Multi-Model Training**: Can train and compare multiple model architectures (e.g., `yolo26n`, `yolov5nu`) in a single run.
- **Advanced Data Pipeline**:
    - **Leakage-Free Splitting**: Ensures no data leakage between Train, Validation, and Test sets.
    - **Imbalance Handling**: Automatically calculates class weights and oversamples minority classes.
    - **Robust Augmentation**: Simulates construction site conditions (dust, motion blur, lighting changes) using `Albumentations`.
- **Optimization**: Supports Automatic Mixed Precision (AMP) and RAM caching for high-speed training.
- **Modular Architecture**: Solid Object-Oriented design within the `src/` directory.

## 📂 Project Structure

```
.
├── data/                   # Dataset storage (images, xml annotations)
├── models/                 # Saved model weights (runs/detect/...)
├── outputs/                # Evaluation metrics, comparison plots, and temporary data
├── reports/                # Visual reports (markdown + images)
├── archive/                # Legacy code, old notebooks, and previous trials
├── src/                    # Source code package
│   ├── config.py           # Central configuration (Paths, Hyperparams, Models)
│   ├── main.py             # CLI Entrypoint
│   ├── data/               # Data processing modules
│   │   ├── preprocessing.py # XML Parsing & Cleaning
│   │   ├── dataset.py       # Splitting & Balancing logic
│   │   └── augmentation.py  # Albumentations pipeline
│   ├── training/           # Model training logic
│   │   └── trainer.py       # YOLO interaction & Data preparation
│   ├── evaluation/         # Model validation
│   │   └── evaluator.py     # Metric calculation
│   └── visualization/      # Plotting & Inference
│       └── visualizer.py    # Comparison plots & sample predictions
├── MAICEN_1125_M3_U3...ipynb # Interactive Jupyter Notebook (calls src modules)
└── README.md               # This documentation
```

## ⚙️ Configuration

The system is controlled via `src/config.py`. Key parameters include:

```python
@dataclass
class Config:
    # Training
    num_epochs: int = 10
    batch_size: int = 32       # Increased for speed
    image_size: int = 640
    
    # Optimization
    cache_images: bool = True  # Enable RAM caching for speed (requires ~4GB+ RAM)
    amp: bool = True           # Automatic Mixed Precision
    
    # Models Selection
    # Add model definitions here to train them sequentially
    models_to_train: List[str] = field(default_factory=lambda: ['yolo26n.pt', 'yolov5nu.pt'])
```

## 🏃 Usage

### Option 1: Command Line Interface (CLI)
The fastest way to run the full pipeline (Data Prep -> Training -> Eval -> Comparison).

```bash
# Make sure you are in the project root
python -m src.main
```

### Option 2: Jupyter Notebook
Open `MAICEN_1125_M3_U3 - Sam 2601262133.ipynb` in Jupyter/Lab/VSCode. The notebook imports the `src` modules and walks through the steps interactively.

## 📊 Outputs

After execution, check the `outputs/` and `models/` directories:
- **Trained Weights**: `models/ppe_detector_{model_name}/weights/best.pt`
- **Comparison Plots**: `outputs/model_comparison.png` (Performance comparison of all trained models)
- **Validation Metrics**: Precision, Recall, mAP50 printed to console and logs.
- **Detailed Report**: [Visual Model Report](reports/visual_report.md)

## 🛠️ Requirements

- Python 3.8+
- PyTorch (with CUDA or MPS support recommended)
- Ultralytics YOLO
- Albumentations
- Scikit-learn
- Matplotlib / Seaborn
