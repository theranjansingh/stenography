from datetime import datetime
from functools import wraps
import io
import os
import uuid

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from PIL import Image
from steganography import LSBSteganography, DCTSteganography, get_steganography_method
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'gif'}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB
DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'database.db')

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{DATABASE_PATH}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'change-this-secret')

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

db = SQLAlchemy(app)


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    token = db.Column(db.String(64), unique=True, index=True, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    operations = db.relationship('Operation', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def generate_token(self):
        self.token = uuid.uuid4().hex
        return self.token


class Operation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    action = db.Column(db.String(20), nullable=False)
    method = db.Column(db.String(20), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    image_format = db.Column(db.String(20), nullable=True)
    width = db.Column(db.Integer, nullable=True)
    height = db.Column(db.Integer, nullable=True)
    file_size_kb = db.Column(db.Float, nullable=True)
    message_preview = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(20), nullable=False)
    error = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# Create the database tables if they do not already exist
with app.app_context():
    db.create_all()


def get_current_user():
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        token = auth_header.split(' ', 1)[1].strip()
        if token:
            return User.query.filter_by(token=token).first()
    return None


def auth_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        return func(user, *args, **kwargs)
    return wrapper


def log_operation(user, action, method, filename, image, status='success', message_preview=None, error=None):
    if not user:
        return
    width, height = None, None
    image_format = None
    file_size_kb = None

    try:
        if image is not None:
            width, height = image.size
            image_format = image.format or 'UNKNOWN'
            if hasattr(image, 'fp') and image.fp is not None:
                try:
                    image.fp.seek(0, io.SEEK_END)
                    file_size_kb = image.fp.tell() / 1024
                except Exception:
                    file_size_kb = None
    except Exception:
        pass

    operation = Operation(
        user_id=user.id,
        action=action,
        method=method,
        filename=filename,
        image_format=image_format,
        width=width,
        height=height,
        file_size_kb=file_size_kb,
        message_preview=(message_preview[:255] if message_preview else None),
        status=status,
        error=(error[:255] if error else None)
    )
    db.session.add(operation)
    db.session.commit()


@app.route('/api/register', methods=['POST'])
def register_user():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not username or not email or not password:
        return jsonify({'error': 'Username, email, and password are required'}), 400

    if User.query.filter((User.username == username) | (User.email == email)).first():
        return jsonify({'error': 'Username or email already exists'}), 400

    user = User(username=username, email=email)
    user.set_password(password)
    user.generate_token()
    db.session.add(user)
    db.session.commit()

    return jsonify({'success': True, 'token': user.token, 'username': user.username})


@app.route('/api/login', methods=['POST'])
def login_user():
    data = request.get_json() or {}
    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not username or not password:
        return jsonify({'error': 'Username and password are required'}), 400

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({'error': 'Invalid username or password'}), 401

    user.generate_token()
    db.session.commit()

    return jsonify({'success': True, 'token': user.token, 'username': user.username})


@app.route('/api/history', methods=['GET'])
@auth_required
def get_history(user):
    operations = Operation.query.filter_by(user_id=user.id).order_by(Operation.created_at.desc()).limit(50).all()
    return jsonify({
        'history': [
            {
                'id': op.id,
                'action': op.action,
                'method': op.method,
                'filename': op.filename,
                'format': op.image_format,
                'dimensions': f'{op.width}x{op.height}' if op.width and op.height else None,
                'file_size_kb': op.file_size_kb,
                'message_preview': op.message_preview,
                'status': op.status,
                'error': op.error,
                'created_at': op.created_at.isoformat()
            }
            for op in operations
        ]
    })



@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'ok',
        'message': 'Steganography API is running'
    })


@app.route('/api/embed', methods=['POST'])
def embed_message():
    """
    Embed a message in an image
    
    Expected form data:
    - image: Image file
    - message: Secret message
    - key: (optional) Encryption key
    - method: (optional) Steganography method (lsb, dct, dwt)
    """
    user = get_current_user()
    try:
        # Check if image file is present
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        image_file = request.files['image']
        
        if image_file.filename == '':
            return jsonify({'error': 'No image selected'}), 400
        
        if not allowed_file(image_file.filename):
            return jsonify({'error': 'Invalid file type. Allowed: png, jpg, jpeg, bmp, gif'}), 400
        
        # Get form data
        message = request.form.get('message', '')
        key = request.form.get('key', '')
        method = request.form.get('method', 'lsb').lower()
        filename = secure_filename(image_file.filename)
        
        if not message:
            return jsonify({'error': 'No message provided'}), 400
        
        # Load image
        try:
            img = Image.open(image_file)
        except:
            if user:
                log_operation(user, 'embed', method, filename, None, status='failed', error='Invalid image file')
            return jsonify({'error': 'Invalid image file'}), 400
        
        # Get steganography method
        stego_class = get_steganography_method(method)
        
        # Embed message
        try:
            embedded_img = stego_class.embed(img, message, key if key else None)
        except ValueError as e:
            if user:
                log_operation(user, 'embed', method, filename, img, status='failed', error=str(e), message_preview=message[:255])
            return jsonify({'error': str(e)}), 400
        
        if user:
            log_operation(user, 'embed', method, filename, img, status='success', message_preview=message[:255])
        
        # Save to bytes
        img_io = io.BytesIO()
        embedded_img.save(img_io, format='PNG')
        img_io.seek(0)
        
        return send_file(
            img_io,
            mimetype='image/png',
            as_attachment=True,
            download_name='steganography_image.png'
        )
    
    except Exception as e:
        if user:
            log_operation(user, 'embed', method if 'method' in locals() else 'lsb', filename if 'filename' in locals() else 'unknown', None, status='failed', error=str(e), message_preview=message[:255] if 'message' in locals() else None)
        return jsonify({'error': str(e)}), 500


@app.route('/api/extract', methods=['POST'])
def extract_message():
    """
    Extract a message from an image
    
    Expected form data:
    - image: Image file
    - key: (optional) Decryption key
    - method: (optional) Steganography method (lsb, dct, dwt)
    """
    user = get_current_user()
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        image_file = request.files['image']
        
        if image_file.filename == '':
            return jsonify({'error': 'No image selected'}), 400
        
        if not allowed_file(image_file.filename):
            return jsonify({'error': 'Invalid file type'}), 400
        
        # Get form data
        key = request.form.get('key', '')
        method = request.form.get('method', 'lsb').lower()
        filename = secure_filename(image_file.filename)
        
        # Load image
        try:
            img = Image.open(image_file)
        except:
            if user:
                log_operation(user, 'extract', method, filename, None, status='failed', error='Invalid image file')
            return jsonify({'error': 'Invalid image file'}), 400
        
        # Get steganography method
        stego_class = get_steganography_method(method)
        
        # Extract message
        try:
            message = stego_class.extract(img, key if key else None)
        except Exception as e:
            if user:
                log_operation(user, 'extract', method, filename, img, status='failed', error=str(e))
            return jsonify({'error': str(e)}), 400
        
        if user:
            log_operation(user, 'extract', method, filename, img, status='success', message_preview=message[:255])
        
        return jsonify({
            'success': True,
            'message': message,
            'method': method
        })
    
    except Exception as e:
        if user:
            log_operation(user, 'extract', method if 'method' in locals() else 'lsb', filename if 'filename' in locals() else 'unknown', None, status='failed', error=str(e))
        return jsonify({'error': str(e)}), 500


@app.route('/api/image-info', methods=['POST'])
def image_info():
    """
    Get information about an image (capacity, dimensions, etc.)
    """
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        image_file = request.files['image']
        
        if image_file.filename == '':
            return jsonify({'error': 'No image selected'}), 400
        
        try:
            img = Image.open(image_file)
        except:
            return jsonify({'error': 'Invalid image file'}), 400
        
        width, height = img.size
        pixels = width * height
        
        # LSB capacity (4 bytes for 4 channels, minus 4 bytes for length header)
        lsb_capacity = (pixels * 4 - 32) // 8  # in bytes
        
        return jsonify({
            'width': width,
            'height': height,
            'format': img.format,
            'mode': img.mode,
            'file_size_kb': len(image_file.getvalue()) / 1024,
            'capacity': {
                'lsb_bytes': lsb_capacity,
                'lsb_kb': lsb_capacity / 1024,
                'lsb_mb': lsb_capacity / (1024 * 1024)
            }
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/methods', methods=['GET'])
def get_methods():
    """Get available steganography methods"""
    return jsonify({
        'methods': [
            {
                'id': 'lsb',
                'name': 'LSB (Least Significant Bit)',
                'description': 'Hides data in the least significant bits of pixels',
                'speed': 'Fast',
                'capacity': 'High',
                'quality': 'Excellent'
            },
            {
                'id': 'dct',
                'name': 'DCT (Discrete Cosine Transform)',
                'description': 'Hides data in DCT coefficients',
                'speed': 'Medium',
                'capacity': 'Medium',
                'quality': 'Good'
            },
            {
                'id': 'dwt',
                'name': 'DWT (Discrete Wavelet Transform)',
                'description': 'Hides data in wavelet coefficients',
                'speed': 'Slow',
                'capacity': 'Medium',
                'quality': 'Good'
            }
        ]
    })


@app.errorhandler(413)
def request_entity_too_large(error):
    """Handle file too large error"""
    return jsonify({'error': 'File too large. Max size: 50MB'}), 413


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000, host='localhost')
