"""
ALPR Flask Web Application

Provides REST API endpoints for image/video upload and plate recognition,
with a premium dark-themed web interface.
"""

import os
import uuid
import logging
from flask import Flask, request, jsonify, render_template
from werkzeug.utils import secure_filename

import config
from core.pipeline import ALPRPipeline

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = config.MAX_FILE_SIZE
app.config['UPLOAD_FOLDER'] = config.UPLOAD_FOLDER

# Initialize ALPR pipeline (lazy-loaded on first request)
pipeline = None


def get_pipeline():
    """Lazy-load the ALPR pipeline."""
    global pipeline
    if pipeline is None:
        logger.info("Initializing ALPR pipeline...")
        pipeline = ALPRPipeline()
        logger.info("ALPR pipeline ready")
    return pipeline


def allowed_file(filename: str, file_type: str = 'image') -> bool:
    """Check if file extension is allowed."""
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    if file_type == 'image':
        return ext in config.ALLOWED_IMAGE_EXT
    elif file_type == 'video':
        return ext in config.ALLOWED_VIDEO_EXT
    return False


def get_file_type(filename: str) -> str:
    """Determine if file is image or video based on extension."""
    if '.' not in filename:
        return 'unknown'
    ext = filename.rsplit('.', 1)[1].lower()
    if ext in config.ALLOWED_IMAGE_EXT:
        return 'image'
    elif ext in config.ALLOWED_VIDEO_EXT:
        return 'video'
    return 'unknown'


# ─── Routes ──────────────────────────────────────────────────────

@app.route('/')
def index():
    """Serve the main web interface."""
    return render_template('index.html')


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    plp = get_pipeline()
    return jsonify({
        'status': 'healthy',
        'yolo_available': plp.yolo_detector.is_available(),
        'version': '1.0.0'
    })


@app.route('/api/detect', methods=['POST'])
def detect_plate():
    """
    Detect license plates from an uploaded image.

    Expects multipart/form-data with a 'file' field.
    Returns JSON with detected plates and metadata.
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    file_type = get_file_type(file.filename)
    if file_type == 'unknown':
        return jsonify({
            'error': f'Unsupported file type. Allowed: '
                     f'{config.ALLOWED_IMAGE_EXT | config.ALLOWED_VIDEO_EXT}'
        }), 400

    # Save file with unique name
    ext = file.filename.rsplit('.', 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
    file.save(filepath)

    try:
        plp = get_pipeline()

        if file_type == 'image':
            result = plp.process_image(filepath)
        else:
            result = plp.process_video(filepath)

        result['filename'] = secure_filename(file.filename)
        result['file_type'] = file_type

        return jsonify(result)

    except Exception as e:
        logger.error(f"Processing error: {e}", exc_info=True)
        return jsonify({'error': f'Processing failed: {str(e)}'}), 500

    finally:
        # Cleanup uploaded file
        if os.path.exists(filepath):
            os.remove(filepath)


@app.route('/api/detect-video', methods=['POST'])
def detect_plate_video():
    """
    Detect license plates from an uploaded video.
    Separate endpoint for clarity, delegates to the same pipeline.
    """
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    if not allowed_file(file.filename, 'video'):
        return jsonify({
            'error': f'Unsupported video format. Allowed: {config.ALLOWED_VIDEO_EXT}'
        }), 400

    ext = file.filename.rsplit('.', 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
    file.save(filepath)

    try:
        plp = get_pipeline()
        result = plp.process_video(filepath)
        result['filename'] = secure_filename(file.filename)
        result['file_type'] = 'video'

        return jsonify(result)

    except Exception as e:
        logger.error(f"Video processing error: {e}", exc_info=True)
        return jsonify({'error': f'Processing failed: {str(e)}'}), 500

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


# ─── Entry Point ─────────────────────────────────────────────────

if __name__ == '__main__':
    # Ensure upload directory exists
    os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)

    logger.info("Starting ALPR Web Application...")
    logger.info(f"Upload folder: {config.UPLOAD_FOLDER}")

    # Pre-load the pipeline on startup
    get_pipeline()

    app.run(debug=True, host='0.0.0.0', port=5000)
