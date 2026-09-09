"""
DataVault Flask Application
Beautiful modern web interface for resume extraction
"""

import os
import json
import tempfile
from flask import Flask, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from app import ResumeExtractorApp

# Initialize Flask
app = Flask(__name__, static_folder='.', static_url_path='')
app.config['MAX_CONTENT_LENGTH'] = 10 * 1024 * 1024  # 10MB max
app.config['UPLOAD_FOLDER'] = tempfile.gettempdir()

# Initialize extractor
extractor = ResumeExtractorApp()

@app.route('/')
def index():
    """Serve the main page"""
    return send_from_directory('.', 'frontend.html')

@app.route('/api/extract', methods=['POST'])
def extract():
    """API endpoint for resume extraction"""
    try:
        # Check if file exists
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.endswith('.pdf'):
            return jsonify({'error': 'Only PDF files are supported'}), 400
        
        # Save temporarily
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Extract
        status, html_result, json_result = extractor.extract_from_pdf(filepath)
        
        # Parse JSON result
        result = json.loads(json_result) if json_result else {}
        
        # Clean up
        try:
            os.remove(filepath)
        except:
            pass
        
        if 'error' in status.lower() or status.startswith('❌'):
            return jsonify({'error': status}), 400
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    """Health check"""
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
