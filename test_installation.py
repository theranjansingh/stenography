#!/usr/bin/env python3
"""
Test script to verify Image Steganography installation
"""

import sys
import os
from pathlib import Path

def test_python_version():
    """Check Python version"""
    print("✓ Checking Python version...", end=" ")
    if sys.version_info >= (3, 8):
        print(f"OK (Python {sys.version_info.major}.{sys.version_info.minor})")
        return True
    else:
        print(f"FAILED (requires 3.8+, found {sys.version_info.major}.{sys.version_info.minor})")
        return False

def test_imports():
    """Test if all required packages are installed"""
    print("✓ Checking required packages...")
    
    packages = {
        'flask': 'Flask',
        'flask_cors': 'Flask-CORS',
        'PIL': 'Pillow',
        'numpy': 'NumPy',
        'cv2': 'OpenCV',
        'scipy': 'SciPy',
    }
    
    all_ok = True
    for module, name in packages.items():
        try:
            __import__(module)
            print(f"  ✓ {name}")
        except ImportError:
            print(f"  ✗ {name} - NOT INSTALLED")
            all_ok = False
    
    return all_ok

def test_files():
    """Check if all necessary files exist"""
    print("✓ Checking project files...", end=" ")
    
    required_files = [
        'index.html',
        'styles.css',
        'script.js',
        'app.py',
        'steganography.py',
        'requirements.txt',
        'README.md',
    ]
    
    all_ok = True
    for filename in required_files:
        if not Path(filename).exists():
            print(f"\n  ✗ Missing: {filename}")
            all_ok = False
    
    if all_ok:
        print("OK")
    
    return all_ok

def test_directories():
    """Check if upload directory can be created"""
    print("✓ Checking directory permissions...", end=" ")
    
    try:
        os.makedirs('uploads', exist_ok=True)
        print("OK")
        return True
    except Exception as e:
        print(f"FAILED ({e})")
        return False

def test_steganography():
    """Test steganography module"""
    print("✓ Testing steganography module...", end=" ")
    
    try:
        from steganography import LSBSteganography, get_steganography_method
        from PIL import Image
        import numpy as np
        
        # Create a test image
        test_img = Image.new('RGBA', (100, 100), (128, 128, 128, 255))
        
        # Test embed
        result = LSBSteganography.embed(test_img, "Test message", "key123")
        if not isinstance(result, Image.Image):
            raise ValueError("Embed didn't return PIL Image")
        
        # Test extract
        extracted = LSBSteganography.extract(result, "key123")
        if extracted != "Test message":
            raise ValueError(f"Extracted message doesn't match: {extracted}")
        
        print("OK")
        return True
    
    except Exception as e:
        print(f"FAILED ({e})")
        return False

def test_flask_app():
    """Test Flask app can be imported"""
    print("✓ Testing Flask application...", end=" ")
    
    try:
        from app import app
        print("OK")
        return True
    except Exception as e:
        print(f"FAILED ({e})")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*50)
    print("Image Steganography - Installation Test")
    print("="*50 + "\n")
    
    tests = [
        test_python_version,
        test_imports,
        test_files,
        test_directories,
        test_steganography,
        test_flask_app,
    ]
    
    results = []
    for test in tests:
        try:
            results.append(test())
        except Exception as e:
            print(f"ERROR: {e}")
            results.append(False)
        print()
    
    print("="*50)
    passed = sum(results)
    total = len(results)
    
    if all(results):
        print(f"✓ All tests passed ({passed}/{total})")
        print("\nYour installation is ready!")
        print("Run: python app.py")
        print("Then open index.html in your browser")
        return 0
    else:
        print(f"✗ Some tests failed ({passed}/{total})")
        print("\nPlease fix the issues above and run this test again.")
        print("\nQuick fix:")
        print("  pip install -r requirements.txt")
        return 1

if __name__ == '__main__':
    sys.exit(main())
