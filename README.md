# Image Steganography Project

A full-stack web application for hiding secret messages within images using various steganography techniques.

## Project Structure

```
secure steganography/
├── index.html           # Frontend HTML interface
├── styles.css           # Frontend styling
├── script.js            # Frontend JavaScript (uses backend API)
├── app.py              # Flask backend API
├── steganography.py    # Steganography algorithms
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## Features

✅ **LSB Steganography** - Hide data in least significant bits  
✅ **DCT Steganography** - Hide data in DCT coefficients  
✅ **DWT Steganography** - Hide data in wavelet coefficients  
✅ **Encryption** - Optional XOR encryption for hidden messages  
✅ **Image Preview** - See before/after image selection  
✅ **Batch Operations** - Process multiple images  
✅ **Image Info** - See capacity and file information  
✅ **Responsive UI** - Works on desktop and mobile  

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Safari, Edge)

## Installation & Setup

### 1. Install Python Dependencies

```bash
# Navigate to project directory
cd "d:\secure steganography"

# Install required packages
pip install -r requirements.txt
```

### 2. Start the Backend Server

```bash
# Run Flask application
python app.py
```

You should see output like:
```
 * Running on http://localhost:5000
 * Debug mode: on
```

### 3. Open Frontend

Open `index.html` in your web browser or use a local server:

```bash
# Option 1: Using Python's built-in server
python -m http.server 8000

# Option 2: Using Node.js http-server (if installed)
http-server
```

Then visit: `http://localhost:8000` (or `http://localhost:5000` if using Flask for frontend)

## API Endpoints

### Health Check
```
GET /api/health
```
Returns: `{"status": "ok", "message": "..."}`

### Embed Message
```
POST /api/embed
Content-Type: multipart/form-data

Parameters:
- image: Image file (required)
- message: Secret message (required)
- key: Encryption key (optional)
- method: Steganography method - 'lsb', 'dct', 'dwt' (default: 'lsb')

Returns: PNG image with embedded message
```

### Extract Message
```
POST /api/extract
Content-Type: multipart/form-data

Parameters:
- image: Image file (required)
- key: Decryption key (optional)
- method: Steganography method - 'lsb', 'dct', 'dwt' (default: 'lsb')

Returns: {"success": true, "message": "...", "method": "lsb"}
```

### Get Image Info
```
POST /api/image-info
Content-Type: multipart/form-data

Parameters:
- image: Image file (required)

Returns:
{
  "width": 1920,
  "height": 1080,
  "format": "PNG",
  "mode": "RGBA",
  "file_size_kb": 2048.5,
  "capacity": {
    "lsb_bytes": 1000000,
    "lsb_kb": 976.56,
    "lsb_mb": 0.95
  }
}
```

### Get Available Methods
```
GET /api/methods
```
Returns list of available steganography methods with descriptions

### Register User
```
POST /api/register
Content-Type: application/json

{
  "username": "user1",
  "email": "user@example.com",
  "password": "password123"
}
```
Returns: {"success": true, "token": "...", "username": "user1"}

### Login User
```
POST /api/login
Content-Type: application/json

{
  "username": "user1",
  "password": "password123"
}
```
Returns: {"success": true, "token": "...", "username": "user1"}

### Get Operation History
```
GET /api/history
Authorization: Bearer <token>
```
Returns a list of recent embed/extract operations for the signed-in user.

## Usage Examples

### Using the Web Interface

1. **Embed Message:**
   - Go to "Embed Message" tab
   - Click "Select Image" and choose an image file
   - Enter your secret message
   - (Optional) Enter encryption key for security
   - Click "Embed Message"
   - Click "Download Image" to save the result

2. **Extract Message:**
   - Go to "Extract Message" tab
   - Click "Select Image" and choose a steganography image
   - (Optional) Enter encryption key if message was encrypted
   - Click "Extract Message"
   - Copy message to clipboard using "Copy" button

### Using cURL (Command Line)

```bash
# Embed a message
curl -X POST -F "image=@photo.png" \
     -F "message=Secret message" \
     -F "key=password123" \
     http://localhost:5000/api/embed \
     --output embedded.png

# Extract a message
curl -X POST -F "image=@embedded.png" \
     -F "key=password123" \
     http://localhost:5000/api/extract

# Get image information
curl -X POST -F "image=@photo.png" \
     http://localhost:5000/api/image-info
```

### Using Python

```python
from steganography import LSBSteganography
from PIL import Image

# Load image
img = Image.open('photo.png')

# Embed message
secret_msg = "Meet at midnight"
encrypted_key = "password123"
result_img = LSBSteganography.embed(img, secret_msg, encrypted_key)
result_img.save('embedded.png')

# Extract message
extracted_img = Image.open('embedded.png')
message = LSBSteganography.extract(extracted_img, encrypted_key)
print(message)  # Output: Meet at midnight
```

## Steganography Methods Explained

### LSB (Least Significant Bit)
- **How:** Hides data in the least significant bits of pixel values
- **Speed:** Very fast
- **Capacity:** High (can hide ~1MB in a 2MP image)
- **Image Quality:** Excellent (imperceptible changes)
- **Detection:** Moderately easy with statistical analysis
- **Best for:** Large messages, high capacity needed

### DCT (Discrete Cosine Transform)
- **How:** Embeds data in DCT coefficients of image blocks
- **Speed:** Medium
- **Capacity:** Medium
- **Image Quality:** Good
- **Detection:** More resistant to attacks
- **Best for:** Balanced security and capacity

### DWT (Discrete Wavelet Transform)
- **How:** Embeds data in wavelet transform coefficients
- **Speed:** Slow
- **Capacity:** Medium
- **Image Quality:** Good
- **Detection:** More robust to transformations
- **Best for:** Maximum security

## Supported Image Formats

- PNG (recommended)
- JPG/JPEG
- BMP
- GIF (limited)

## Configuration

Edit `app.py` to modify:

```python
UPLOAD_FOLDER = 'uploads'           # Where to store uploaded files
ALLOWED_EXTENSIONS = {...}           # Allowed file types
MAX_FILE_SIZE = 50 * 1024 * 1024     # Max upload size (50MB default)
app.run(debug=True, port=5000)       # Server configuration
```

## Troubleshooting

### "Backend API not available"
- Make sure Flask is running: `python app.py`
- Check that port 5000 is not in use
- Allow firewall access if prompted

### "Message is too large"
- Reduce message length or use a larger image
- Check image capacity using the image info endpoint

### "Module not found" errors
- Reinstall dependencies: `pip install -r requirements.txt`
- Use a virtual environment (recommended):
  ```bash
  python -m venv venv
  venv\Scripts\activate  # On Windows
  source venv/bin/activate  # On Mac/Linux
  pip install -r requirements.txt
  ```

### Image quality issues
- Use lossless formats (PNG, BMP) for best results
- Avoid JPEG unless absolutely necessary
- LSB method works best with PNG

## Security Notes

⚠️ **Important:**
- This project uses simple XOR encryption for demonstration
- For production, use proper encryption libraries (cryptography, PyCryptodome)
- The hidden message is not completely secure against steganalysis
- Don't use for highly sensitive data
- Always verify image integrity before extraction

## Performance Considerations

- Larger images take longer to process
- LSB is fastest, DWT is slowest
- Processing time increases with message size
- Recommended: Keep messages under 100KB for fast processing

## Future Enhancements

- [ ] AES encryption instead of XOR
- [ ] Multiple message embedding in one image
- [ ] Image authentication/tampering detection
- [ ] Batch processing of multiple images
- [ ] Web-based server deployment
- [ ] User accounts and message history
- [ ] Advanced steganalysis detection
- [ ] Support for audio/video steganography

## License

This project is open source and available for educational purposes.

## Contributing

Contributions are welcome! Feel free to:
- Report bugs
- Suggest features
- Improve documentation
- Optimize algorithms

## Support

For issues or questions, please check the troubleshooting section or review the code comments.

---

**Author:** Image Steganography Project  
**Date:** May 2026  
**Version:** 1.0.0
