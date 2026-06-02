import torch
import torch.nn as nn
from ultralytics import YOLO
import numpy as np
from sklearn.decomposition import PCA
from sklearn.feature_selection import SelectKBest, f_classif
import pickle

class FeatureReducer:
    def __init__(self, model_path='runs/detect/vessel_detection/weights/best.pt'):
        self.model = YOLO(model_path)
        self.pca = None
        self.selector = None
        
    def extract_features(self, image_paths):
        """Extract features from images using trained model"""
        features = []
        
        for img_path in image_paths:
            # Get model predictions
            results = self.model(img_path, verbose=False)
            
            # Extract feature vector from model backbone
            if hasattr(self.model.model, 'backbone'):
                with torch.no_grad():
                    img_tensor = self.model.predictor.preprocess([img_path])
                    backbone_features = self.model.model.backbone(img_tensor)
                    # Flatten and convert to numpy
                    feature_vector = backbone_features[-1].flatten().cpu().numpy()
                    features.append(feature_vector)
            else:
                # Fallback: use detection results as features
                if results[0].boxes is not None:
                    boxes = results[0].boxes.xyxy.cpu().numpy()
                    confs = results[0].boxes.conf.cpu().numpy()
                    # Create feature vector from detections
                    feature_vector = np.concatenate([
                        boxes.flatten() if len(boxes) > 0 else np.zeros(4),
                        confs.flatten() if len(confs) > 0 else np.zeros(1),
                        [len(boxes)]  # number of detections
                    ])
                    features.append(feature_vector)
                else:
                    features.append(np.zeros(6))  # default feature size
        
        return np.array(features)
    
    def apply_pca(self, features, n_components=50):
        """Apply PCA for dimensionality reduction"""
        self.pca = PCA(n_components=n_components)
        reduced_features = self.pca.fit_transform(features)
        
        print(f"PCA: Reduced from {features.shape[1]} to {reduced_features.shape[1]} features")
        print(f"Explained variance ratio: {self.pca.explained_variance_ratio_.sum():.3f}")
        
        return reduced_features
    
    def apply_feature_selection(self, features, labels, k=30):
        """Apply feature selection using statistical tests"""
        self.selector = SelectKBest(score_func=f_classif, k=k)
        selected_features = self.selector.fit_transform(features, labels)
        
        print(f"Feature Selection: Selected {selected_features.shape[1]} best features")
        
        return selected_features
    
    def save_reducers(self, pca_path='pca_reducer.pkl', selector_path='feature_selector.pkl'):
        """Save trained reducers"""
        if self.pca:
            with open(pca_path, 'wb') as f:
                pickle.dump(self.pca, f)
        
        if self.selector:
            with open(selector_path, 'wb') as f:
                pickle.dump(self.selector, f)
    
    def load_reducers(self, pca_path='pca_reducer.pkl', selector_path='feature_selector.pkl'):
        """Load trained reducers"""
        try:
            with open(pca_path, 'rb') as f:
                self.pca = pickle.load(f)
        except FileNotFoundError:
            print("PCA reducer not found")
        
        try:
            with open(selector_path, 'rb') as f:
                self.selector = pickle.load(f)
        except FileNotFoundError:
            print("Feature selector not found")
    
    def transform_features(self, features):
        """Transform features using trained reducers"""
        if self.pca:
            features = self.pca.transform(features)
        
        if self.selector:
            features = self.selector.transform(features)
        
        return features

def main():
    from pathlib import Path
    import glob
    
    # Get sample images for feature extraction
    image_paths = glob.glob('processed_data/train/images/*.jpg')[:100]  # Sample
    
    if not image_paths:
        print("No images found. Run preprocessing first.")
        return
    
    reducer = FeatureReducer()
    
    # Extract features
    print("Extracting features...")
    features = reducer.extract_features(image_paths)
    
    # Apply PCA
    print("Applying PCA...")
    reduced_features = reducer.apply_pca(features, n_components=min(50, features.shape[1]))
    
    # Create dummy labels for demonstration
    labels = np.random.randint(0, 2, len(features))
    
    # Apply feature selection
    print("Applying feature selection...")
    selected_features = reducer.apply_feature_selection(reduced_features, labels, k=min(30, reduced_features.shape[1]))
    
    # Save reducers
    reducer.save_reducers()
    
    print("Feature reduction complete!")
    print(f"Final feature shape: {selected_features.shape}")

if __name__ == "__main__":
    main()