import os
import cv2
import numpy as np
from pathlib import Path
import yaml
import shutil

class DataPreprocessor:
    def __init__(self, dataset_path="dataset", output_path="processed_data"):
        self.dataset_path = Path(dataset_path)
        self.output_path = Path(output_path)
        self.output_path.mkdir(exist_ok=True)
        
    def create_yolo_structure(self):
        """Create YOLO dataset structure"""
        for split in ['train', 'val', 'test']:
            (self.output_path / split / 'images').mkdir(parents=True, exist_ok=True)
            (self.output_path / split / 'labels').mkdir(parents=True, exist_ok=True)
    
    def resize_images(self, target_size=(640, 640)):
        """Resize images to target size"""
        for version_dir in self.dataset_path.glob('v*'):
            if version_dir.is_dir():
                for img_file in version_dir.glob('*.jpg'):
                    img = cv2.imread(str(img_file))
                    if img is not None:
                        resized = cv2.resize(img, target_size)
                        cv2.imwrite(str(img_file), resized)
    
    def split_dataset(self, train_ratio=0.7, val_ratio=0.2):
        """Split dataset into train/val/test"""
        all_images = []
        for version_dir in self.dataset_path.glob('v*'):
            if version_dir.is_dir():
                all_images.extend(list(version_dir.glob('*.jpg')))
        
        np.random.shuffle(all_images)
        n_total = len(all_images)
        n_train = int(n_total * train_ratio)
        n_val = int(n_total * val_ratio)
        
        splits = {
            'train': all_images[:n_train],
            'val': all_images[n_train:n_train+n_val],
            'test': all_images[n_train+n_val:]
        }
        
        for split, images in splits.items():
            for img_path in images:
                # Copy image
                dst_img = self.output_path / split / 'images' / img_path.name
                shutil.copy2(img_path, dst_img)
                
                # Copy corresponding label if exists
                label_path = img_path.with_suffix('.txt')
                if label_path.exists():
                    dst_label = self.output_path / split / 'labels' / label_path.name
                    shutil.copy2(label_path, dst_label)
    
    def create_yaml_config(self):
        """Create YOLO dataset configuration"""
        config = {
            'path': str(self.output_path.absolute()),
            'train': 'train/images',
            'val': 'val/images',
            'test': 'test/images',
            'nc': 1,
            'names': ['vessel']
        }
        
        with open(self.output_path / 'dataset.yaml', 'w') as f:
            yaml.dump(config, f)
    
    def process_all(self):
        """Run complete preprocessing pipeline"""
        print("Creating YOLO structure...")
        self.create_yolo_structure()
        
        print("Resizing images...")
        self.resize_images()
        
        print("Splitting dataset...")
        self.split_dataset()
        
        print("Creating YAML config...")
        self.create_yaml_config()
        
        print("Preprocessing complete!")

if __name__ == "__main__":
    preprocessor = DataPreprocessor()
    preprocessor.process_all()