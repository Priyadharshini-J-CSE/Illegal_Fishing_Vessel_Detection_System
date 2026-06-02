# Illegal Fishing & Vessel Detection System

An AI-powered maritime surveillance system that uses YOLOv8 for detecting and analyzing vessels in maritime images to identify potential illegal fishing activities.

## Features

- **Real-time Vessel Detection**: Upload images and get instant vessel detection results
- **Risk Assessment**: Automatic classification of detected activities as Low, Medium, or High risk
- **User Authentication**: Secure login/register with JWT tokens and MongoDB
- **Interactive Web Interface**: Modern, responsive web application with maritime theme
- **Detailed Analytics**: Confidence scores, vessel counts, and annotated detection images
- **Suspicious Activity Detection**: Flags potentially illegal fishing activities based on confidence and aspect ratio heuristics

## Technology Stack

- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Backend**: Python Flask + Flask-CORS
- **AI Model**: YOLOv8n (Ultralytics)
- **Computer Vision**: OpenCV, Pillow
- **Database**: MongoDB (user management)
- **Auth**: JWT (PyJWT) + bcrypt

## Dataset

Custom Maritime Vessel Detection Dataset (multi-version, sourced from Roboflow — CC BY 4.0, workspace: scalman).

- Format: YOLOv8-compatible (images + YOLO `.txt` labels)
- Class: `ship` (single class, `nc: 1`)
- 8 incremental versions (v1–v8), with **v8 used as final training set**

| Version | Train Images | Valid Images |
|---------|-------------|--------------|
| v1      | 426         | 28           |
| v2      | 2,276       | 178          |
| v3      | 4,126       | 328          |
| v4      | 1,063       | 70           |
| v5      | 10,861      | 70           |
| v6      | 635         | 17           |
| v7      | 446         | 8            |
| v8      | 13,106      | —            |
| **Total** | **~32,939** | **~699**   |

> Dataset not included in this repo due to size. Download from Roboflow and place under `dataset/v1` … `dataset/v8`.

## Key Metrics

| Metric | Value |
|--------|-------|
| Model Architecture | YOLOv8n (nano) |
| Training Epochs | 30 |
| Input Image Size | 640×640 |
| Batch Size | 8 |
| Confidence Threshold | 0.25 |
| IoU Threshold | 0.45 |
| API Response Time | ~200ms |
| Detection Classes | 1 (ship/vessel) |

## Components Built

- **Data Cleaning / Preprocessing** — `preprocessing.py`
- **Model Training** — `train.py` + `ship_dataset.yaml`
- **API / Backend** — `app.py` (Flask REST API)

## Installation

1. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Start MongoDB** (required for auth):
   ```bash
   mongod
   ```

3. **Add your dataset** under `dataset/v1` … `dataset/v8` (each with `train/images/` and `valid/images/`)

4. **Preprocess your data**:
   ```bash
   python preprocessing.py
   ```

5. **Train the model**:
   ```bash
   python train.py
   ```

6. **Run the application**:
   ```bash
   python app.py
   ```

7. **Access the application**:
   Open your browser at `http://localhost:5000`

## Usage

1. **Register / Login** at the landing page
2. **Upload Image**: Click "Choose Image" or drag and drop a maritime image (JPG, PNG, JPEG)
3. **Detect Vessels**: Click "Detect Vessels" to analyze
4. **View Results**: Annotated image with bounding boxes, vessel count, confidence, and risk level
5. **Clear**: Reset and analyze a new image

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET`  | `/` | Login page |
| `POST` | `/api/register` | Register new user |
| `POST` | `/api/login` | Login and receive JWT |
| `POST` | `/api/detect` | Upload image for vessel detection (JWT required) |
| `GET`  | `/health` | System health check |

## File Structure

```
AIML_FINAL1/
├── index.html          # Main web interface
├── login.html          # Login page
├── register.html       # Registration page
├── style.css           # Main styling
├── auth.css            # Authentication styling
├── script.js           # Frontend JavaScript
├── auth.js             # Authentication JavaScript
├── app.py              # Flask backend server
├── preprocessing.py    # Data preprocessing
├── train.py            # Model training
├── feature_reduction.py
├── ship_dataset.yaml   # YOLO dataset config (v8)
├── requirements.txt    # Python dependencies
├── README.md
├── dataset/            # Training datasets v1–v8 (not in repo)
├── processed_data/     # Preprocessed data (auto-created)
├── runs/               # YOLO training outputs (not in repo)
└── uploads/            # Temporary uploads (auto-created)
```

## Troubleshooting

1. **Model not found**: Run `python train.py` to train. Falls back to pretrained `yolov8n.pt` automatically.
2. **MongoDB connection error**: Ensure MongoDB is running on `localhost:27017`.
3. **Image upload fails**: Use JPG/PNG/JPEG under 10MB.

## License

Dataset: CC BY 4.0 (Roboflow / scalman workspace).  
Code: For educational and research purposes.

## Acknowledgments

- [Ultralytics YOLOv8](https://github.com/ultralytics/ultralytics)
- Roboflow for dataset hosting
- Font Awesome for UI icons
