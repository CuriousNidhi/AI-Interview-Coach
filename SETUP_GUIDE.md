# 🚀 Complete Setup & Execution Guide

## 📋 Table of Contents
1. [Quick Start](#quick-start)
2. [Detailed Setup Instructions](#detailed-setup-instructions)
3. [Platform-Specific Guides](#platform-specific-guides)
4. [Verification & Testing](#verification--testing)
5. [Running the Application](#running-the-application)

---

## ⚡ Quick Start

### One-Command Setup (Recommended)

**Windows:**
```batch
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh && ./setup.sh
```

### One-Command Run

**Windows:**
```batch
run.bat
```

**Linux/Mac:**
```bash
chmod +x run.sh && ./run.sh
```

---

## 📖 Detailed Setup Instructions

### Prerequisites

Before starting, ensure you have:

- ✅ **Python 3.8+** installed
- ✅ **Internet connection** (for downloading packages and models)
- ✅ **Webcam** (for face analysis)
- ✅ **Microphone** (for speech analysis)
- ✅ **Administrator/Sudo access** (for system dependencies)

### Step 1: Verify Python Installation

**Windows:**
```batch
python --version
```

**Linux/Mac:**
```bash
python3 --version
```

**Expected Output:** `Python 3.8.x` or higher

If Python is not installed:
- Download from [python.org](https://www.python.org/downloads/)
- ✅ **Important:** Check "Add Python to PATH" during installation

---

### Step 2: Clone/Download Project

Navigate to your project directory:

**Windows:**
```batch
cd "C:\Users\neera\OneDrive\Desktop\project\Smart Interviwe Coach"
```

**Linux/Mac:**
```bash
cd ~/path/to/Smart\ Interview\ Coach
```

---

### Step 3: Run Automated Setup

#### Option A: Automated Scripts (Recommended)

**Windows:**
```batch
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh
./setup.sh
```

#### Option B: Python Setup Script

```bash
python setup.py
```

#### Option C: Manual Setup

**Create Virtual Environment:**
```bash
# Windows
python -m venv venv

# Linux/Mac
python3 -m venv venv
```

**Activate Virtual Environment:**
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

**Install Dependencies:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Install PyAudio (Platform-specific):**

- **Windows:** `pip install pipwin && pipwin install pyaudio`
- **macOS:** `brew install portaudio && pip install pyaudio`
- **Linux:** `sudo apt-get install portaudio19-dev && pip install pyaudio`

---

### Step 4: Verify Installation

Run the environment validation script:

```bash
python check_env.py
```

**Expected Output:**
```
✅ Python Version              [PASS] Python 3.9.7
✅ streamlit                   [PASS] 1.28.0
✅ opencv-python               [PASS] 4.8.0
✅ Webcam                      [PASS] Available
✅ Microphone                  [PASS] 2 device(s) found
✅ Internet Connection         [PASS] Connected
```

If any checks fail, refer to [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

---

## 🖥️ Platform-Specific Guides

### Windows Setup

#### Method 1: Batch Script (Easiest)
```batch
setup.bat
```

#### Method 2: PowerShell
```powershell
# Set execution policy (if needed)
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Run setup
.\setup.bat
```

#### Method 3: Manual Steps
```batch
# 1. Create venv
python -m venv venv

# 2. Activate
venv\Scripts\activate

# 3. Upgrade pip
python -m pip install --upgrade pip

# 4. Install requirements
pip install -r requirements.txt

# 5. Install PyAudio
pip install pipwin
pipwin install pyaudio

# 6. Create directories
mkdir models logs
```

---

### Linux Setup (Ubuntu/Debian)

#### Method 1: Shell Script
```bash
chmod +x setup.sh
./setup.sh
```

#### Method 2: Manual Steps
```bash
# 1. Install system dependencies
sudo apt-get update
sudo apt-get install -y python3-pip python3-venv portaudio19-dev

# 2. Create venv
python3 -m venv venv

# 3. Activate
source venv/bin/activate

# 4. Upgrade pip
pip install --upgrade pip

# 5. Install requirements
pip install -r requirements.txt

# 6. Create directories
mkdir -p models logs
```

---

### macOS Setup

#### Method 1: Shell Script
```bash
chmod +x setup.sh
./setup.sh
```

#### Method 2: Manual Steps
```bash
# 1. Install Homebrew (if not installed)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. Install system dependencies
brew install portaudio

# 3. Create venv
python3 -m venv venv

# 4. Activate
source venv/bin/activate

# 5. Upgrade pip
pip install --upgrade pip

# 6. Install requirements
pip install -r requirements.txt

# 7. Create directories
mkdir -p models logs
```

---

## ✅ Verification & Testing

### 1. Environment Check

```bash
python check_env.py
```

### 2. Test Individual Modules

**Test Face Analysis:**
```bash
python face_analysis.py
```
- Should open webcam window
- Press 'q' to quit
- Should detect face and emotions

**Test Speech Analysis:**
```bash
python speech_analysis.py
```
- Will record 5 seconds of audio
- Should transcribe speech
- Should detect filler words

**Test Scoring System:**
```bash
python scoring.py
```
- Should run test cases
- Should display confidence scores

---

## 🎯 Running the Application

### Method 1: Run Scripts (Recommended)

**Windows:**
```batch
run.bat
```

**Linux/Mac:**
```bash
chmod +x run.sh
./run.sh
```

### Method 2: Direct Streamlit Command

**Activate Virtual Environment First:**
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

**Run Application:**
```bash
streamlit run app.py
```

### Method 3: Using Makefile

```bash
make run
```

---

## 🎮 Using Makefile Commands

The project includes a Makefile for cross-platform commands:

```bash
make help          # Show all available commands
make setup         # Run automated setup
make install       # Install dependencies
make run           # Run the application
make test          # Run environment checks
make clean         # Clean temporary files
make clean-all     # Clean everything including venv
make update        # Update all dependencies
```

**Note:** On Windows, you may need `make` installed via:
- Chocolatey: `choco install make`
- Or use Git Bash which includes make

---

## 📱 Application Usage

Once the application is running:

1. **Open Browser:** Streamlit automatically opens `http://localhost:8501`

2. **Configure Settings (Optional):**
   - Adjust analysis duration in sidebar
   - Toggle video feed display

3. **Start Analysis:**
   - Click "🚀 Start Interview Analysis"
   - Look at webcam for face analysis
   - Speak clearly when recording audio

4. **Review Results:**
   - View confidence score
   - Read AI feedback
   - Check detailed breakdown
   - Review improvement suggestions

---

## 🔄 Updating the Project

### Update Dependencies
```bash
# Activate venv first
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Update all packages
pip install --upgrade -r requirements.txt

# Or use Makefile
make update
```

### Update Code
```bash
# Pull latest changes (if using git)
git pull origin main

# Reinstall if needed
pip install -r requirements.txt --force-reinstall
```

---

## 🛠️ Troubleshooting

### Common Issues

1. **Python not found:** See [TROUBLESHOOTING.md](TROUBLESHOOTING.md#python-not-found)
2. **PyAudio fails:** See [TROUBLESHOOTING.md](TROUBLESHOOTING.md#pyaudio-installation-failed)
3. **Webcam not accessible:** See [TROUBLESHOOTING.md](TROUBLESHOOTING.md#webcam-not-found)
4. **Microphone issues:** See [TROUBLESHOOTING.md](TROUBLESHOOTING.md#microphone-not-found)

### Get Help

1. Run diagnostics: `python check_env.py`
2. Check logs: `logs/interview_coach.log`
3. Review troubleshooting guide: [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

---

## 📚 Additional Resources

- **Quick Start:** [QUICKSTART.md](QUICKSTART.md)
- **Troubleshooting:** [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- **Full Documentation:** [README.md](README.md)

---

## ✅ Setup Checklist

- [ ] Python 3.8+ installed
- [ ] Project directory navigated
- [ ] Virtual environment created
- [ ] Dependencies installed
- [ ] PyAudio installed (platform-specific)
- [ ] Environment validated (`python check_env.py`)
- [ ] Webcam tested
- [ ] Microphone tested
- [ ] Application runs successfully

---

**🎉 Setup Complete!** You're ready to use the AI Smart Interview Coach!

For questions or issues, refer to the troubleshooting guide or check the project documentation.
