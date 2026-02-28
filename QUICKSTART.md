# 🚀 Quick Start Guide

## One-Command Setup & Run

### Windows
```batch
setup.bat && run.bat
```

### Linux/Mac
```bash
chmod +x setup.sh run.sh && ./setup.sh && ./run.sh
```

---

## Step-by-Step Instructions

### Windows

#### 1. Open Command Prompt or PowerShell
- Press `Win + R`, type `cmd`, press Enter
- Or right-click Start → Windows PowerShell

#### 2. Navigate to Project Directory
```batch
cd "C:\Users\neera\OneDrive\Desktop\project\Smart Interviwe Coach"
```

#### 3. Run Setup
```batch
setup.bat
```
This will:
- ✅ Check Python installation
- ✅ Create virtual environment
- ✅ Install all dependencies
- ✅ Set up PyAudio
- ✅ Create necessary directories

#### 4. Run Application
```batch
run.bat
```
The Streamlit dashboard will open automatically in your browser.

---

### Linux (Ubuntu/Debian)

#### 1. Open Terminal
- Press `Ctrl + Alt + T`

#### 2. Navigate to Project Directory
```bash
cd ~/path/to/Smart\ Interview\ Coach
```

#### 3. Make Scripts Executable
```bash
chmod +x setup.sh run.sh
```

#### 4. Run Setup
```bash
./setup.sh
```

#### 5. Run Application
```bash
./run.sh
```

---

### macOS

#### 1. Open Terminal
- Press `Cmd + Space`, type "Terminal", press Enter

#### 2. Navigate to Project Directory
```bash
cd ~/path/to/Smart\ Interview\ Coach
```

#### 3. Install Homebrew (if not installed)
```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

#### 4. Make Scripts Executable
```bash
chmod +x setup.sh run.sh
```

#### 5. Run Setup
```bash
./setup.sh
```

#### 6. Run Application
```bash
./run.sh
```

---

## Manual Setup (Alternative)

If automated scripts don't work:

### 1. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Install PyAudio (Platform-specific)

**Windows:**
```bash
pip install pipwin
pipwin install pyaudio
```

**macOS:**
```bash
brew install portaudio
pip install pyaudio
```

**Linux:**
```bash
sudo apt-get install portaudio19-dev
pip install pyaudio
```

### 4. Run Application
```bash
streamlit run app.py
```

---

## Verify Installation

Run the environment checker:
```bash
python check_env.py
```

This will verify:
- ✅ Python version
- ✅ All required packages
- ✅ Webcam availability
- ✅ Microphone availability
- ✅ Internet connectivity

---

## Common Issues & Solutions

### Issue: "Python not found"
**Solution:** Install Python 3.8+ from [python.org](https://www.python.org/downloads/)

### Issue: "PyAudio installation failed"
**Solution:** See platform-specific instructions in TROUBLESHOOTING.md

### Issue: "Webcam not accessible"
**Solution:** 
- Check camera permissions in system settings
- Close other applications using the camera
- Test with: `python face_analysis.py`

### Issue: "Microphone not accessible"
**Solution:**
- Check microphone permissions
- Test with: `python speech_analysis.py`

### Issue: "Streamlit not found"
**Solution:**
```bash
pip install streamlit
```

---

## Next Steps

1. ✅ Setup complete? Run `python check_env.py` to verify
2. ✅ All checks passed? Run `run.bat` (Windows) or `./run.sh` (Linux/Mac)
3. ✅ Application opened? Click "Start Interview Analysis" in the dashboard

---

## Need Help?

- Check `TROUBLESHOOTING.md` for detailed solutions
- Review `README.md` for full documentation
- Run `python check_env.py` to diagnose issues
