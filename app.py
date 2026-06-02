from flask import Flask, request, jsonify, send_file, session
from flask_cors import CORS
import cv2
import numpy as np
from ultralytics import YOLO
import os
import base64
from io import BytesIO
from PIL import Image
import json
from datetime import datetime, timedelta
from pymongo import MongoClient
import bcrypt
import jwt
from functools import wraps

app = Flask(__name__)
CORS(app)
app.secret_key = 'vessel_detection_secret_key_2024'

# MongoDB connection
client = MongoClient('mongodb://localhost:27017/')
db = client['vessel_detection']
users_collection = db['project']  # Using your existing 'project' collection

# JWT secret
JWT_SECRET = 'vessel_jwt_secret_2024'

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'success': False, 'message': 'Token missing'}), 401
        
        try:
            token = token.split(' ')[1]  # Remove 'Bearer ' prefix
            data = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
            from bson import ObjectId
            current_user = users_collection.find_one({'_id': ObjectId(data['user_id'])})
            if not current_user:
                return jsonify({'success': False, 'message': 'User not found'}), 401
        except Exception as e:
            return jsonify({'success': False, 'message': 'Token invalid'}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated

class VesselDetectionSystem:
    def __init__(self):
        self.model = None
        self.load_model()
        
    def load_model(self):
        """Load the trained YOLO model"""
        try:
            # Priority order for model loading
            model_paths = [
                'runs/detect/ship_model/weights/best.pt',      # Quick trained model
                'runs/detect/ship_detection/weights/best.pt',  # Full trained model
                'runs/detect/train/weights/best.pt',
                'runs/detect/train5/weights/best.pt',
                'yolov8n.pt'  # Fallback to pretrained model
            ]
            
            for path in model_paths:
                if os.path.exists(path):
                    self.model = YOLO(path)
                    print(f"Model loaded from: {path}")
                    return
            
            # If no model found, train one
            print("No trained model found. Training new model...")
            self.train_model()
            
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = YOLO('yolov8n.pt')
    
    def train_model(self):
        """Train a new model if dataset exists"""
        try:
            if os.path.exists('dataset/v8'):
                print("Training ship detection model...")
                model = YOLO('yolov8n.pt')
                
                # Create dataset config
                import yaml
                config = {
                    'train': 'dataset/v8/train/images',
                    'val': 'dataset/v8/valid/images', 
                    'nc': 1,
                    'names': ['ship']
                }
                
                with open('ship_dataset.yaml', 'w') as f:
                    yaml.dump(config, f)
                
                # Train model
                results = model.train(
                    data='ship_dataset.yaml',
                    epochs=30,
                    imgsz=640,
                    batch=8,
                    name='ship_detection',
                    patience=5
                )
                
                self.model = YOLO('runs/detect/ship_detection/weights/best.pt')
                print("Model training completed!")
            else:
                print("Dataset not found, using pretrained model")
                self.model = YOLO('yolov8n.pt')
                
        except Exception as e:
            print(f"Training failed: {e}")
            self.model = YOLO('yolov8n.pt')
    
    def detect_vessels(self, image_path):
        """Perform vessel detection on the image"""
        try:
            # Run inference
            results = self.model(image_path, conf=0.25, iou=0.45)
            
            # Process results
            detections = []
            total_confidence = 0
            vessel_count = 0
            
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        # Get box coordinates
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = float(box.conf[0].cpu().numpy())
                        class_id = int(box.cls[0].cpu().numpy())
                        
                        # Get class name
                        class_name = self.model.names[class_id]
                        
                        # Check if it's a vessel-related class
                        vessel_classes = ['ship', 'boat', 'vessel']  # Ship detection classes
                        is_vessel = class_name.lower() in [c.lower() for c in vessel_classes]
                        
                        if is_vessel:  # Only process ship detections
                            vessel_count += 1
                            total_confidence += confidence
                            
                            # Determine if suspicious (you can add more logic here)
                            suspicious = confidence < 0.6 or self._check_suspicious_behavior(x1, y1, x2, y2)
                            
                            detections.append({
                                'id': vessel_count,
                                'type': self._classify_vessel_type(class_name),
                                'confidence': confidence,
                                'bbox': [int(x1), int(y1), int(x2-x1), int(y2-y1)],
                                'suspicious': suspicious,
                                'class_name': class_name
                            })
            
            # Calculate average confidence
            avg_confidence = (total_confidence / vessel_count) if vessel_count > 0 else 0
            
            # Determine risk level
            risk_level = self._calculate_risk_level(detections, avg_confidence)
            
            # Generate annotated image
            annotated_image = self._draw_annotations(image_path, detections)
            
            return {
                'success': True,
                'detectedVessels': vessel_count,
                'averageConfidence': round(avg_confidence * 100, 1),
                'riskLevel': risk_level,
                'detections': detections,
                'annotated_image': annotated_image
            }
            
        except Exception as e:
            print(f"Detection error: {e}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _classify_vessel_type(self, class_name):
        """Classify vessel type based on detection"""
        vessel_types = {
            'boat': 'Small Boat',
            'ship': 'Large Vessel',
            'person': 'Person on Vessel',
            'car': 'Vehicle on Vessel'
        }
        return vessel_types.get(class_name.lower(), 'Unknown Vessel')
    
    def _check_suspicious_behavior(self, x1, y1, x2, y2):
        """Check for suspicious behavior patterns"""
        # Simple heuristic - you can enhance this with more sophisticated logic
        width = x2 - x1
        height = y2 - y1
        aspect_ratio = width / height if height > 0 else 1
        
        # Flag unusual aspect ratios or very small detections
        return aspect_ratio > 5 or aspect_ratio < 0.2 or (width * height) < 1000
    
    def _calculate_risk_level(self, detections, avg_confidence):
        """Calculate overall risk level"""
        if not detections:
            return 'Low'
        
        suspicious_count = sum(1 for d in detections if d['suspicious'])
        suspicious_ratio = suspicious_count / len(detections)
        
        if suspicious_ratio > 0.5 or avg_confidence < 0.5:
            return 'High'
        elif suspicious_ratio > 0.2 or avg_confidence < 0.7:
            return 'Medium'
        else:
            return 'Low'
    
    def _draw_annotations(self, image_path, detections):
        """Draw bounding boxes and labels on the image"""
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                return None
            
            # Draw detections
            for detection in detections:
                x, y, w, h = detection['bbox']
                confidence = detection['confidence']
                vessel_type = detection['type']
                suspicious = detection['suspicious']
                
                # Choose color based on suspicion
                color = (0, 0, 255) if suspicious else (0, 255, 0)  # Red for suspicious, green for normal
                
                # Draw bounding box
                cv2.rectangle(image, (x, y), (x + w, y + h), color, 2)
                
                # Draw label
                label = f"{vessel_type}: {confidence:.2f}"
                if suspicious:
                    label += " (SUSPICIOUS)"
                
                # Calculate text size and position
                (text_width, text_height), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                cv2.rectangle(image, (x, y - text_height - 10), (x + text_width, y), color, -1)
                cv2.putText(image, label, (x, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Convert to base64 for web display
            _, buffer = cv2.imencode('.jpg', image)
            img_base64 = base64.b64encode(buffer).decode('utf-8')
            
            return img_base64
            
        except Exception as e:
            print(f"Annotation error: {e}")
            return None



@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        
        if not all([username, email, password]):
            return jsonify({'success': False, 'message': 'All fields required'})
        
        # Check if user exists
        if users_collection.find_one({'$or': [{'username': username}, {'email': email}]}):
            return jsonify({'success': False, 'message': 'User already exists'})
        
        # Hash password
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        # Create user
        user_data = {
            'username': username,
            'email': email,
            'password': hashed_password,
            'created_at': datetime.utcnow()
        }
        
        result = users_collection.insert_one(user_data)
        
        return jsonify({
            'success': True,
            'message': 'User registered successfully',
            'user_id': str(result.inserted_id)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not all([username, password]):
            return jsonify({'success': False, 'message': 'Username and password required'})
        
        # Find user
        user = users_collection.find_one({'username': username})
        
        if not user or not bcrypt.checkpw(password.encode('utf-8'), user['password']):
            return jsonify({'success': False, 'message': 'Invalid credentials'})
        
        # Generate JWT token
        token = jwt.encode({
            'user_id': str(user['_id']),
            'username': user['username'],
            'exp': datetime.utcnow() + timedelta(hours=24)
        }, JWT_SECRET, algorithm='HS256')
        
        return jsonify({
            'success': True,
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': str(user['_id']),
                'username': user['username'],
                'email': user['email']
            }
        })
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/detect', methods=['POST'])
@token_required
def detect_vessels(current_user):
    try:
        if 'image' not in request.files:
            return jsonify({'success': False, 'message': 'No image provided'})
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No image selected'})
        
        # Save uploaded image
        upload_dir = 'uploads'
        os.makedirs(upload_dir, exist_ok=True)
        
        filename = f"vessel_detection_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        filepath = os.path.join(upload_dir, filename)
        file.save(filepath)
        
        # Perform detection
        results = detection_system.detect_vessels(filepath)
        
        # Clean up uploaded file
        if os.path.exists(filepath):
            os.remove(filepath)
        
        return jsonify(results)
        
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

@app.route('/api/shutdown', methods=['POST'])
@token_required
def shutdown(current_user):
    """Shutdown the Flask application"""
    try:
        func = request.environ.get('werkzeug.server.shutdown')
        if func is None:
            return jsonify({'success': False, 'message': 'Not running with the Werkzeug Server'})
        func()
        return jsonify({'success': True, 'message': 'Server shutting down...'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})

# Initialize the detection system
detection_system = VesselDetectionSystem()

@app.route('/')
def index():
    """Serve the main HTML page"""
    return send_file('login.html')

@app.route('/login.html')
def login_page():
    return send_file('login.html')

@app.route('/register.html')
def register_page():
    return send_file('register.html')

@app.route('/index.html')
def main_app():
    return send_file('index.html')

@app.route('/auth.css')
def auth_css():
    return send_file('auth.css')

@app.route('/auth.js')
def auth_js():
    return send_file('auth.js')

@app.route('/style.css')
def style():
    """Serve CSS file"""
    return send_file('style.css')

@app.route('/script.js')
def script():
    """Serve JavaScript file"""
    return send_file('script.js')

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'model_loaded': detection_system.model is not None,
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    print("Starting Vessel Detection Server...")
    print("Access the application at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)