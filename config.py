"""
ALPR System Configuration
"""
import os

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Upload settings
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'uploads')
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
ALLOWED_IMAGE_EXT = {'png', 'jpg', 'jpeg', 'bmp', 'webp'}
ALLOWED_VIDEO_EXT = {'mp4', 'avi', 'mov', 'mkv'}

# YOLOv5 settings
YOLO_MODEL = 'yolov5s'  # Small model for speed
YOLO_CONFIDENCE = 0.4
VEHICLE_CLASSES = ['car', 'truck', 'bus', 'motorcycle']

# Plate detection settings
PLATE_MIN_ASPECT = 1.5
PLATE_MAX_ASPECT = 6.0
PLATE_MIN_AREA = 1000
PLATE_MAX_AREA = 100000

# Video processing
FRAME_SKIP = 5  # Process every Nth frame

# Tesseract settings (update path if needed)
TESSERACT_CMD = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# OCR settings
OCR_CHAR_WHITELIST = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
OCR_PSM = 7  # Treat image as a single text line

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
