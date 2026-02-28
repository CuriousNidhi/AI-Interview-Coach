# 🔧 Troubleshooting Guide

## Table of Contents
1. [Installation Issues](#installation-issues)
2. [Runtime Errors](#runtime-errors)
3. [Hardware Issues](#hardware-issues)
4. [Platform-Specific Issues](#platform-specific-issues)
5. [Performance Issues](#performance-issues)

---

## Installation Issues

### ❌ Python Not Found

**Symptoms:**
```
'python' is not recognized as an internal or external command
```

**Solutions:**

1. **Install Python:**
   - Download from [python.org](https://www.python.org/downloads/)
   - Version 3.8 or higher required
   - ✅ Check "Add Python to PATH" during installation

2. **Verify Installation:**
   ```bash
   python --version
   # Should show: Python 3.8.x or higher
   ```

3. **Add to PATH (if needed):**
   - Windows: Add `C:\Python3x` and `C:\Python3x\Scripts` to PATH
   - Linux/Mac: Usually already in PATH

---

### ❌ PyAudio Installation Failed

**Symptoms:**
```
ERROR: Failed building wheel for pyaudio
```

**Solutions by Platform:**

#### Windows:
```bash
# Method 1: Use pipwin (Recommended)
pip install pipwin
pipwin install pyaudio

# Method 2: Download pre-built wheel
# Visit: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
# Download: PyAudio-0.2.11-cp39-cp39-win_amd64.whl (match your Python version)
pip install PyAudio-0.2.11-cp39-cp39-win_amd64.whl

# Method 3: Use conda
conda install pyaudio
```

#### macOS:
```bash
# Install portaudio first
brew install portaudio

# Then install PyAudio
pip install pyaudio

# If Homebrew not installed:
# /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

#### Linux (Ubuntu/Debian):
```bash
# Install system dependencies
sudo apt-get update
sudo apt-get install portaudio19-dev python3-pyaudio

# Then install PyAudio
pip install pyaudio
```

#### Linux (CentOS/RHEL):
```bash
sudo yum install portaudio-devel
pip install pyaudio
```

#### Linux (Arch):
```bash
sudo pacman -S portaudio
pip install pyaudio
```

---

### ❌ TensorFlow Installation Issues

**Symptoms:**
```
ERROR: Could not find a version that satisfies the requirement tensorflow
```

**Solutions:**

1. **Check Python Version:**
   - TensorFlow 2.13+ requires Python 3.8-3.11
   - Python 3.12+ may have compatibility issues

2. **Install Specific Version:**
   ```bash
   pip install tensorflow==2.13.0
   ```

3. **Use CPU-only Version (if GPU issues):**
   ```bash
   pip install tensorflow-cpu==2.13.0
   ```

4. **For Apple Silicon (M1/M2):**
   ```bash
   pip install tensorflow-macos tensorflow-metal
   ```

---

### ❌ DeepFace Model Download Issues

**Symptoms:**
```
Model download failed or timeout
```

**Solutions:**

1. **Check Internet Connection:**
   - DeepFace downloads models (~500MB) on first run
   - Ensure stable internet connection

2. **Manual Model Download:**
   ```python
   from deepface import DeepFace
   # This will download models automatically
   DeepFace.verify("img1.jpg", "img2.jpg")
   ```

3. **Clear Cache and Retry:**
   ```bash
   # Remove cached models
   rm -rf ~/.deepface  # Linux/Mac
   rmdir /s .deepface  # Windows
   ```

4. **Use Local Models:**
   - Models are cached in `~/.deepface/weights/`
   - Copy models to project directory if needed

---

## Runtime Errors

### ❌ ModuleNotFoundError

**Symptoms:**
```
ModuleNotFoundError: No module named 'cv2'
```

**Solutions:**

1. **Activate Virtual Environment:**
   ```bash
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

2. **Reinstall Missing Package:**
   ```bash
   pip install opencv-python
   ```

3. **Reinstall All Requirements:**
   ```bash
   pip install -r requirements.txt --force-reinstall
   ```

---

### ❌ Webcam Not Found

**Symptoms:**
```
Could not open webcam. Please check your camera connection.
```

**Solutions:**

1. **Check Camera Hardware:**
   - Ensure webcam is connected
   - Try unplugging and reconnecting USB webcam

2. **Check Permissions:**
   - **Windows:** Settings → Privacy → Camera → Allow apps to access camera
   - **macOS:** System Preferences → Security & Privacy → Camera
   - **Linux:** Check `v4l2` permissions

3. **Close Other Applications:**
   - Zoom, Teams, Skype may lock the camera
   - Close all video conferencing apps

4. **Test Camera:**
   ```python
   import cv2
   cap = cv2.VideoCapture(0)
   if cap.isOpened():
       print("Camera OK")
   else:
       print("Camera not accessible")
   cap.release()
   ```

5. **Try Different Camera Index:**
   ```python
   # In face_analysis.py, change:
   cap = cv2.VideoCapture(1)  # Try 1, 2, etc.
   ```

---

### ❌ Microphone Not Found

**Symptoms:**
```
Could not access microphone
```

**Solutions:**

1. **Check Microphone Hardware:**
   - Ensure microphone is connected
   - Test in system sound settings

2. **Check Permissions:**
   - **Windows:** Settings → Privacy → Microphone
   - **macOS:** System Preferences → Security & Privacy → Microphone
   - **Linux:** Check PulseAudio/ALSA permissions

3. **List Available Devices:**
   ```python
   import sounddevice as sd
   print(sd.query_devices())
   ```

4. **Specify Device Manually:**
   ```python
   # In speech_analysis.py
   recording = sd.rec(..., device=1)  # Use device index
   ```

---

### ❌ Speech Recognition Failed

**Symptoms:**
```
Could not request results from speech recognition service
```

**Solutions:**

1. **Check Internet Connection:**
   - Google Speech Recognition requires internet
   - Test: `ping google.com`

2. **Check Firewall:**
   - Allow Python/Streamlit through firewall
   - Check if corporate firewall blocks API calls

3. **Try Alternative Recognition:**
   ```python
   # Use offline recognition (pocketsphinx)
   pip install pocketsphinx
   # Modify speech_analysis.py to use:
   # r.recognize_sphinx(audio) instead of r.recognize_google(audio)
   ```

4. **Increase Timeout:**
   ```python
   text = r.recognize_google(audio, language='en-US', show_all=False)
   ```

---

### ❌ Streamlit Port Already in Use

**Symptoms:**
```
Address already in use
```

**Solutions:**

1. **Kill Existing Process:**
   ```bash
   # Windows
   netstat -ano | findstr :8501
   taskkill /PID <PID> /F
   
   # Linux/Mac
   lsof -ti:8501 | xargs kill -9
   ```

2. **Use Different Port:**
   ```bash
   streamlit run app.py --server.port 8502
   ```

3. **Check Running Streamlit:**
   ```bash
   # Windows
   tasklist | findstr streamlit
   
   # Linux/Mac
   ps aux | grep streamlit
   ```

---

## Hardware Issues

### ❌ Low FPS / Laggy Video

**Solutions:**

1. **Reduce Video Resolution:**
   ```python
   # In face_analysis.py
   cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
   cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)
   ```

2. **Reduce Analysis Frequency:**
   - Analyze every Nth frame instead of every frame
   - Use threading for video capture

3. **Close Other Applications:**
   - Free up CPU/RAM resources

4. **Use GPU Acceleration:**
   - Install CUDA-enabled TensorFlow
   - Use GPU for DeepFace processing

---

### ❌ High CPU Usage

**Solutions:**

1. **Reduce Analysis Duration:**
   - Use shorter analysis periods (5-10 seconds)

2. **Optimize DeepFace:**
   ```python
   # Use faster backend
   result = DeepFace.analyze(frame, 
                            detector_backend='opencv',  # Faster than mtcnn
                            enforce_detection=False)
   ```

3. **Disable Video Preview:**
   - Set `show_video=False` in face_analysis.py

---

## Platform-Specific Issues

### Windows

#### Issue: Long Path Names
**Solution:** Enable long path support:
```powershell
New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force
```

#### Issue: PowerShell Execution Policy
**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

---

### macOS

#### Issue: "Developer cannot be verified"
**Solution:**
```bash
# Allow Python in System Preferences → Security & Privacy
xattr -d com.apple.quarantine /path/to/python
```

#### Issue: M1/M2 Chip Compatibility
**Solution:**
```bash
# Use Rosetta or native ARM builds
arch -x86_64 python setup.py  # If needed
```

---

### Linux

#### Issue: Permission Denied
**Solution:**
```bash
# Add user to video/audio groups
sudo usermod -a -G video $USER
sudo usermod -a -G audio $USER
# Log out and back in
```

#### Issue: ALSA/PulseAudio Conflicts
**Solution:**
```bash
# Install PulseAudio
sudo apt-get install pulseaudio
# Restart audio service
pulseaudio --kill && pulseaudio --start
```

---

## Performance Issues

### ❌ Slow Model Loading

**Solutions:**

1. **Pre-load Models:**
   - Models are cached after first use
   - First run will be slower

2. **Use Lighter Models:**
   ```python
   # Use OpenCV backend instead of MTCNN
   DeepFace.analyze(..., detector_backend='opencv')
   ```

3. **Reduce Model Complexity:**
   - Use smaller emotion models
   - Disable unnecessary features

---

### ❌ Memory Issues

**Symptoms:**
```
MemoryError or Out of Memory
```

**Solutions:**

1. **Close Other Applications:**
   - Free up RAM

2. **Reduce Batch Size:**
   - Process one frame at a time

3. **Use CPU Instead of GPU:**
   ```bash
   pip install tensorflow-cpu
   ```

---

## Getting Help

If issues persist:

1. **Run Diagnostics:**
   ```bash
   python check_env.py
   ```

2. **Check Logs:**
   - Check `logs/interview_coach.log` for errors

3. **Verify Installation:**
   ```bash
   pip list | grep -E "(streamlit|opencv|deepface|mediapipe)"
   ```

4. **Test Individual Modules:**
   ```bash
   python face_analysis.py      # Test face detection
   python speech_analysis.py    # Test speech recording
   python scoring.py           # Test scoring system
   ```

---

## Common Error Codes

| Error Code | Meaning | Solution |
|------------|---------|----------|
| `-1072875772` | Camera access denied | Check permissions |
| `-9999` | Camera in use | Close other apps |
| `ModuleNotFoundError` | Package missing | `pip install <package>` |
| `ImportError` | Wrong Python env | Activate venv |
| `PermissionError` | File access denied | Check file permissions |

---

**Still having issues?** Check the project README.md or open an issue with:
- Your OS and version
- Python version (`python --version`)
- Full error message
- Output of `python check_env.py`
