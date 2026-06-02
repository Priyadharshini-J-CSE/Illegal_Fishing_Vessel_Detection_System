from ultralytics import YOLO
import torch
import os
from pathlib import Path

class VesselTrainer:
    def __init__(self, model_name='yolov8n.pt', data_config='processed_data/dataset.yaml'):
        self.model_name = model_name
        self.data_config = data_config
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        
    def train_model(self, epochs=100, imgsz=640, batch=16):
        """Train YOLOv8 model for vessel detection"""
        # Load model
        model = YOLO(self.model_name)
        
        # Train model
        results = model.train(
            data=self.data_config,
            epochs=epochs,
            imgsz=imgsz,
            batch=batch,
            device=self.device,
            project='runs/detect',
            name='vessel_detection',
            save=True,
            save_period=10,
            val=True,
            plots=True,
            verbose=True
        )
        
        return results
    
    def validate_model(self, model_path='runs/detect/vessel_detection/weights/best.pt'):
        """Validate trained model"""
        model = YOLO(model_path)
        results = model.val(data=self.data_config)
        return results
    
    def export_model(self, model_path='runs/detect/vessel_detection/weights/best.pt', format='onnx'):
        """Export model to different formats"""
        model = YOLO(model_path)
        model.export(format=format)

def main():
    # Check if preprocessed data exists
    if not Path('processed_data/dataset.yaml').exists():
        print("Running preprocessing first...")
        from preprocessing import DataPreprocessor
        preprocessor = DataPreprocessor()
        preprocessor.process_all()
    
    # Train model
    trainer = VesselTrainer()
    print(f"Training on device: {trainer.device}")
    
    results = trainer.train_model(epochs=50, batch=8)
    print("Training completed!")
    
    # Validate model
    print("Validating model...")
    val_results = trainer.validate_model()
    print(f"Validation mAP50: {val_results.box.map50}")

if __name__ == "__main__":
    main()