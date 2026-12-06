import cv2
from pathlib import Path
from src.config import Config
from src.data.preprocessing import AnnotationParser, PersonLabelHandler
from src.data.dataset import DataSplitter, ClassImbalanceHandler
from src.data.augmentation import AugmentationPipeline
from src.training.trainer import ModelTrainer
from src.evaluation.evaluator import Evaluator
from src.visualization.visualizer import Visualizer

def main():
    # 1. Configuration
    config = Config()
    print(f"Running on: {config.device}")
    
    # 2. Data Preparation
    print("\\n--- Task 1: Data Preparation ---")
    # Parse
    parser = AnnotationParser(config)
    anns = parser.parse_dataset(str(config.dataset_path + '/annotations'))
    if not anns:
        print("No annotations found. Creating a dummy annotation for testing structure if needed or exiting.")
        # In real scenario, return or error out. 
        # return

    # Filter
    handler = PersonLabelHandler()
    ns = [handler.process(a) for a in anns]
    anns = [a for a in anns if a['boxes']]
    print(f"Filtered {handler.removed} Person labels.")

    # Split
    splitter = DataSplitter(config)
    train_data, val_data, test_data = splitter.split(anns)

    # Balance
    balancer = ClassImbalanceHandler(config)
    _ = balancer.compute_weights(train_data)
    train_balanced = balancer.oversample_minority(train_data)
    
    data_result = {
        'train': train_data,
        'train_balanced': train_balanced,
        'val': val_data,
        'test': test_data
    }

    # 3. Model Training
    print("\\n--- Task 2: Model Training ---")
    trainer = ModelTrainer(config)
    augmenter = AugmentationPipeline()
    
    # Prepare YOLO data.yaml and structure
    yaml_path = trainer.prepare_yaml(data_result, augmenter)
    
    # Train Loop
    training_results = {}
    for model_name in config.models_to_train:
        res = trainer.train(yaml_path, epochs=config.num_epochs, model_name=model_name)
        training_results[model_name] = res
    
    # 4. Evaluation
    print("\\n--- Task 3: Evaluation ---")
    evaluator = Evaluator(config)
    
    eval_metrics = {}
    for model_name in config.models_to_train:
        simple_name = Path(model_name).stem
        best_model_path = f"{config.model_save_path}/ppe_detector_{simple_name}/weights/best.pt"
        metrics = evaluator.evaluate(best_model_path, yaml_path)
        eval_metrics[model_name] = metrics
    
    # 5. Visualization
    print("\\n--- Task 4: Visualization ---")
    visualizer = Visualizer(config)
    # Comparative visualization
    visualizer.compare_models(eval_metrics)
    
    test_images_path = config.output_path + '/images/test'
    # Display sample prediction for the first model
    first_model_simple = Path(config.models_to_train[0]).stem
    first_best_path = f"{config.model_save_path}/ppe_detector_{first_model_simple}/weights/best.pt"
    # visualizer.display_sample_predictions(first_best_path, test_images_path)

if __name__ == "__main__":
    main()
