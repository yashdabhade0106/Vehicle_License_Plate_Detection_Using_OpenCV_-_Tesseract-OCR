# PlateVision — Automatic License Plate Recognition System

A real-time ALPR system that detects and reads vehicle license plates from images and video streams using a dual-path pipeline: **YOLOv5** for vehicle detection + **classical computer vision** for plate localization + **Tesseract OCR** for character recognition.

## 🚀 Features

- **Dual Detection Pipeline**: YOLOv5 vehicle detection + contour-based plate finding
- **Perspective Correction**: Auto-warps skewed plates for better OCR accuracy
- **Smart OCR**: Tesseract with preprocessing (CLAHE, Otsu binarization, denoising)
- **Video Support**: Frame-by-frame processing with plate deduplication
- **Premium Web UI**: Dark-themed drag-and-drop interface with real-time results

## 📋 Prerequisites

### 1. Python 3.10+
### 2. Tesseract OCR

Download and install from: https://github.com/UB-Mannheim/tesseract/wiki

Default install path (Windows): `C:\Program Files\Tesseract-OCR\tesseract.exe`

> If Tesseract is installed elsewhere, update `TESSERACT_CMD` in `config.py`

## 🔧 Setup

```bash
# Clone / navigate to project directory
cd d:\Project\VLPD

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## 🏃 Running

```bash
# Activate virtual environment
.\venv\Scripts\activate

# Start the Flask server
python app.py
```

Open **http://localhost:5000** in your browser.

## 📁 Project Structure

```
VLPD/
├── app.py                 # Flask web application
├── config.py              # Configuration constants
├── requirements.txt       # Python dependencies
│
├── core/
│   ├── preprocessor.py    # Image preprocessing (CLAHE, Canny, filtering)
│   ├── plate_detector.py  # Contour-based plate detection
│   ├── yolo_detector.py   # YOLOv5 vehicle detection
│   ├── ocr_engine.py      # Tesseract OCR with post-processing
│   └── pipeline.py        # Full ALPR pipeline orchestrator
│
├── static/
│   ├── css/style.css      # Premium dark theme
│   ├── js/app.js          # Client-side upload & results
│   └── uploads/           # Temporary file storage
│
└── templates/
    └── index.html         # Main web interface
```

## 🔬 How It Works

1. **Image Upload** → Flask receives the file
2. **YOLOv5 Detection** → Identifies vehicles (car, truck, bus) in the scene
3. **Preprocessing** → Grayscale → CLAHE → Bilateral filter → Canny edges
4. **Plate Localization** → Contour detection → Aspect ratio filtering → 4-corner polygon match
5. **Perspective Transform** → Warps skewed plate to flat rectangle
6. **OCR** → Otsu binarization → Tesseract → Character cleaning
7. **Results** → JSON response with plate text, confidence, and cropped plate image

## ⚙️ Configuration

Edit `config.py` to adjust:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `YOLO_CONFIDENCE` | 0.4 | Min detection confidence |
| `FRAME_SKIP` | 5 | Process every Nth video frame |
| `PLATE_MIN_ASPECT` | 1.5 | Min plate aspect ratio |
| `PLATE_MAX_ASPECT` | 6.0 | Max plate aspect ratio |
| `TESSERACT_CMD` | `C:\Program Files\...` | Tesseract executable path |

## 🛠 Tech Stack

- **OpenCV** — Image processing & edge detection
- **YOLOv5** — Deep learning vehicle detection
- **Tesseract OCR** — Character recognition
- **Flask** — Web server & REST API
- **PyTorch** — YOLOv5 inference runtime
