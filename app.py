from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
import os
from werkzeug.utils import secure_filename
import uuid
from datetime import datetime
import cv2
import numpy as np

from scripts.main import main

# Create Flask application instance
app = Flask(__name__)

# Enable CORS for frontend integration
CORS(app)

# Basic configuration
app.config['DEBUG'] = True
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'tiff', 'webp'}

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def home():
    """Home endpoint - returns a welcome message"""
    return jsonify({
        'message': 'Welcome to COC Flask API',
        'status': 'success',
        'endpoints': [
            'GET /',
            'GET /match_base - Upload page interface',
            'POST /match_base - Upload image for COC base matching'
        ]
    })

@app.route('/match_base', methods=['GET'])
def match_base_page():
    """GET endpoint to serve the HTML upload page"""
    try:
        return send_file('test_upload.html')
    except FileNotFoundError:
        return jsonify({
            'error': 'Upload page not found',
            'message': 'test_upload.html file is missing',
            'status': 'error'
        }), 404

@app.route('/match_base', methods=['POST'])
def match_base():
    """Match base endpoint - accepts image uploads and processes them"""
    try:
        # Check if the post request has the file part
        if 'image' not in request.files:
            return jsonify({
                'error': 'No image file provided',
                'status': 'error'
            }), 400

        file = request.files['image']
        
        # If user does not select file, browser also submits empty part without filename
        if file.filename == '':
            return jsonify({
                'error': 'No file selected',
                'status': 'error'
            }), 400

        # Check if file type is allowed
        if not allowed_file(file.filename):
            return jsonify({
                'error': f'File type not allowed. Supported formats: {", ".join(ALLOWED_EXTENSIONS)}',
                'status': 'error'
            }), 400

        if file:
            # Convert Flask file object to OpenCV image array
            try:
                # Read file data into memory
                file_data = file.read()
                
                # Convert to numpy array
                nparr = np.frombuffer(file_data, np.uint8)
                
                # Decode image using OpenCV
                image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                if image is None:
                    return jsonify({
                        'error': 'Invalid image format or corrupted file',
                        'status': 'error'
                    }), 400
                
                # Process the image with your COC detection system
                finale = main(image)
                
            except Exception as processing_error:
                return jsonify({
                    'error': f'Image processing failed: {str(processing_error)}',
                    'status': 'error'
                }), 500
            
            # Here you would typically process the image with your COC detection system
            # For now, we'll return success with file info
            
            return jsonify({
                'message': 'Image processed successfully',
                'status': 'success',
                'file_info': {
                    'original_filename': file.filename,
                    'upload_time': datetime.now().isoformat()
                },
                'results': finale,
                'next_steps': 'COC base analysis completed'
            }), 200

    except Exception as e:
        return jsonify({
            'error': f'Upload failed: {str(e)}',
            'status': 'error'
        }), 500


# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'error': 'Endpoint not found',
        'status': 'error'
    }), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'error': 'Internal server error',
        'status': 'error'
    }), 500

if __name__ == '__main__':
    # Run the application
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)