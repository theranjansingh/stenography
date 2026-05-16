# Image Steganography - Quick Start Guide

## 🚀 Quick Start (5 minutes)

### On Windows

1. **Open Command Prompt or PowerShell** in the project folder

2. **Run the startup script:**
   ```
   run.bat
   ```

3. **Open index.html** in your web browser

4. **Done!** Start embedding and extracting messages

### On Mac/Linux

1. **Open Terminal** in the project folder

2. **Make the script executable:**
   ```bash
   chmod +x run.sh
   ```

3. **Run the startup script:**
   ```bash
   ./run.sh
   ```

4. **Open index.html** in your web browser

5. **Done!** Start embedding and extracting messages

---

## 📋 Manual Setup (If startup scripts don't work)

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Start the Backend
```bash
python app.py
```

You should see:
```
 * Running on http://localhost:5000
```

### Step 3: Open Frontend
Open `index.html` in your web browser

---

## ✅ Verify It Works

1. You should see no error messages in the console
2. The web interface should load without warnings
3. Try uploading a test image
4. Check the browser console for any errors (F12 → Console tab)

---

## 🐛 Common Issues

### "Python not found"
- Install Python from https://www.python.org/
- Make sure to check "Add Python to PATH" during installation

### "Port 5000 already in use"
- Close other Flask servers or change the port in app.py
- Or stop the application using that port

### "Module not found"
```bash
# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

### "CORS errors in browser console"
- Make sure Flask backend is running
- Check that it's on http://localhost:5000

### Test Image Files
Use any image format:
- PNG (recommended)
- JPG
- BMP
- GIF

---

## 🎯 What to Try First

1. **Embed a message:**
   - Upload a test image
   - Type "Hello World" as message
   - Click "Embed Message"
   - Download the result

2. **Extract the message:**
   - Upload the downloaded image
   - Go to "Extract Message" tab
   - Click "Extract Message"
   - You should see "Hello World" appear

3. **Try with encryption:**
   - Embed with key: "password123"
   - Try extracting without key (will be garbled)
   - Extract with correct key (should work)

---

## 📚 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Explore different steganography methods
- Check the API endpoints documentation
- Try the Python examples in README.md

---

**Ready to hide secrets? 🔐 Start with the embed tab!**
