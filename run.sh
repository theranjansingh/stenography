#!/bin/bash

# Image Steganography Project - Startup Script

echo ""
echo "========================================"
echo "Image Steganography Project"
echo "========================================"
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python from https://www.python.org/"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
    echo ""
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo ""
echo "Checking dependencies..."
pip install -q -r requirements.txt

# Start Flask server
echo ""
echo "========================================"
echo "Starting Flask Backend Server"
echo "========================================"
echo ""
echo "Server will run on: http://localhost:5000"
echo ""
echo "Frontend URL: Open index.html in your browser"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python3 app.py
