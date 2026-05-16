@echo off
REM Image Steganography Project - Startup Script

echo.
echo ========================================
echo Image Steganography Project
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install requirements
echo.
echo Checking dependencies...
pip install -q -r requirements.txt

REM Start Flask server
echo.
echo ========================================
echo Starting Flask Backend Server
echo ========================================
echo.
echo Server will run on: http://localhost:5000
echo.
echo Frontend URL: Open index.html in your browser
echo.
echo Press Ctrl+C to stop the server
echo.

python app.py
pause
