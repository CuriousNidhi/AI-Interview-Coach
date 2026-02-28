# AI Smart Interview Coach

Real-time multimodal interview coaching platform built with Streamlit. Captures webcam and microphone input, analyzes facial expressions, eye contact, speech patterns and language, computes a confidence score, and produces an AI-generated feedback report.

Requirements
- Python 3.10+
- Install packages: `pip install -r requirements.txt`

Run

```powershell
pip install -r requirements.txt
streamlit run app.py
```

Setup
1. Copy `.env.example` to `.env` and set `OPENAI_API_KEY`.
2. Ensure your system has a working webcam and microphone.

Docker

Build and run locally:

```bash
./deploy_aws.sh
docker run --rm -p 8501:8501 -e OPENAI_API_KEY=$OPENAI_API_KEY ai-smart-interview-coach:latest
```

Files
- `app.py`: Streamlit dashboard
- `face_analysis.py`: face/eye/ emotion detection
- `speech_analysis.py`: audio chunk analysis and transcription
- `nlp_model.py`: DistilBERT-based NLP analysis
- `scoring.py`: multimodal fusion
- `realtime_engine.py`: orchestration threads
- `llm_feedback.py`: OpenAI feedback
- `pdf_report.py`: PDF generation
- `config.py`: parameters & weights
- `check_env.py`: quick environment checks
# 🎯 AI Smart Interview Coach

An AI-powered interview preparation system that analyzes facial expressions, eye contact, speech patterns, and language to provide real-time feedback and confidence scoring.

## 🧠 Features

- **🎥 Face Analysis**: Real-time emotion detection using DeepFace
- **👁️ Eye Contact Tracking**: MediaPipe-based gaze detection
- **🎙️ Speech Analysis**: Voice emotion recognition and clarity assessment
- **📝 NLP Processing**: Filler word detection and speech transcription
- **📊 Confidence Scoring**: Multi-factor AI scoring system
- **💡 Improvement Suggestions**: Personalized feedback and tips

## 🛠️ Tech Stack

- **Frontend**: Streamlit
- **Backend**: Python
- **Face Analysis**: OpenCV, DeepFace, MediaPipe
- **Speech Processing**: SpeechRecognition, Librosa, SoundDevice
- **NLP**: Google Speech Recognition API
- **ML/AI**: TensorFlow, Deep Learning Models

## 📋 Prerequisites

- Python 3.8 or higher
- Webcam (for face analysis)
- Microphone (for speech recording)
- Internet connection (for Google Speech Recognition)

## 🚀 Installation

### ⚡ Quick Setup (Automated - Recommended)

**One-Command Setup:**

**Windows:**
```batch
setup.bat
```

**Linux/Mac:**
```bash
chmod +x setup.sh && ./setup.sh
```

**Or use Python setup script:**
```bash
python setup.py
```

The automated setup will:
- ✅ Check Python installation
- ✅ Create virtual environment
- ✅ Install all dependencies
- ✅ Handle PyAudio installation (platform-specific)
- ✅ Create necessary directories
- ✅ Validate environment

**📚 For detailed instructions, see:**
- [QUICKSTART.md](QUICKSTART.md) - Quick start guide
- [SETUP_GUIDE.md](SETUP_GUIDE.md) - Complete setup guide
- [TROUBLESHOOTING.md](TROUBLESHOOTING.md) - Troubleshooting guide

---

### 📖 Manual Installation

If you prefer manual setup:

#### Step 1: Navigate to Project Directory

```bash
cd "Smart Interview Coach"
```

#### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

#### Step 3: Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Note**: If you encounter issues with PyAudio:
- **Windows:** `pip install pipwin && pipwin install pyaudio`
- **macOS:** `brew install portaudio && pip install pyaudio`
- **Linux:** `sudo apt-get install portaudio19-dev && pip install pyaudio`

#### Step 4: Verify Installation

```bash
python check_env.py
```

#### Step 5: Download Required Models (Automatic)

DeepFace will automatically download required models on first run. This may take a few minutes.

## ▶️ How to Run

### ⚡ Quick Run (Automated Scripts)

**Windows:**
```batch
run.bat
```

**Linux/Mac:**
```bash
chmod +x run.sh && ./run.sh
```

**Or use Makefile:**
```bash
make run
```

### 📖 Manual Run

#### Option 1: Run Streamlit Dashboard (Recommended)

**Activate virtual environment first:**
```bash
# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

**Run application:**
```bash
streamlit run app.py
```

The dashboard will automatically open in your default web browser at `http://localhost:8501`

#### Option 2: Test Individual Modules

#### Test Face Analysis:
```bash
python face_analysis.py
```

#### Test Speech Analysis:
```bash
python speech_analysis.py
```

#### Test Scoring System:
```bash
python scoring.py
```

## 📖 Usage Guide

1. **Launch the Application**
   - Run `streamlit run app.py`
   - The dashboard will open in your browser

2. **Configure Settings** (Optional)
   - Adjust analysis duration in the sidebar
   - Toggle video feed display

3. **Start Analysis**
   - Click "🚀 Start Interview Analysis"
   - **Face Analysis**: Look at your webcam for the specified duration
   - **Speech Recording**: Speak clearly when prompted
   - Wait for analysis to complete

4. **Review Results**
   - View your confidence score
   - Read AI-generated feedback
   - Check detailed breakdown
   - Review improvement suggestions

5. **Run New Analysis**
   - Click "🔄 Run New Analysis" to start over

## 📁 Project Structure

```
AI_Interview_Coach/
│
├── app.py                # Main Streamlit dashboard
├── face_analysis.py      # Face emotion + eye contact detection
├── speech_analysis.py    # Speech recording + STT + filler detection
├── scoring.py            # Confidence score calculation engine
├── config.py             # Configuration management
├── check_env.py          # Environment validation script
│
├── requirements.txt      # Python dependencies
├── setup.py              # Python setup script
├── setup.bat             # Windows setup script
├── setup.sh              # Linux/Mac setup script
├── run.bat               # Windows run script
├── run.sh                # Linux/Mac run script
├── Makefile              # Cross-platform commands
│
├── README.md             # This file
├── QUICKSTART.md         # Quick start guide
├── SETUP_GUIDE.md        # Complete setup guide
├── TROUBLESHOOTING.md    # Troubleshooting guide
│
├── models/               # Model storage (created automatically)
├── logs/                 # Log files (created automatically)
└── voice.wav            # Temporary audio file (created during analysis)
```

## 🎯 How It Works

### 1. Face Analysis Module
- Uses **DeepFace** for emotion recognition (happy, neutral, fear, sad, angry, etc.)
- Uses **MediaPipe Face Mesh** for eye contact detection
- Calculates eye contact percentage over analysis duration

### 2. Speech Analysis Module
- Records audio from microphone
- Converts speech to text using **Google Speech Recognition**
- Detects filler words (um, uh, like, you know, etc.)
- Analyzes speech emotion using audio features (pitch, energy, tempo)

### 3. Confidence Scoring Engine
- Combines multiple factors:
  - Facial emotion score
  - Eye contact score
  - Filler word penalty
  - Speech emotion score
  - Speech clarity score
- Generates overall confidence score (0-100)
- Provides performance level and feedback

### 4. Dashboard
- Real-time progress tracking
- Visual score display
- Detailed breakdowns
- Improvement suggestions

## 🔧 Troubleshooting

### Quick Diagnostics

Run the environment validation script:
```bash
python check_env.py
```

This will check:
- ✅ Python version
- ✅ All required packages
- ✅ Webcam availability
- ✅ Microphone availability
- ✅ Internet connectivity

### Common Issues

**Webcam Issues:**
- Ensure webcam is connected and not used by another application
- Check camera permissions in system settings
- Try running `python face_analysis.py` separately to test

**Microphone Issues:**
- Check microphone permissions in system settings
- Ensure microphone is not muted
- Test with `python speech_analysis.py`

**PyAudio Installation:**
- **Windows:** `pip install pipwin && pipwin install pyaudio`
- **macOS:** `brew install portaudio && pip install pyaudio`
- **Linux:** `sudo apt-get install portaudio19-dev && pip install pyaudio`

**DeepFace Model Download:**
- First run will download models (~500MB)
- Ensure stable internet connection
- Models are cached for future use

**Speech Recognition Errors:**
- Requires internet connection for Google Speech API
- Check firewall settings
- If offline, consider using offline alternatives (pocketsphinx)

### 📚 Detailed Troubleshooting

For comprehensive solutions, see **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** which covers:
- Installation issues
- Runtime errors
- Hardware problems
- Platform-specific issues
- Performance optimization

## 🎓 Advanced Usage

### Customize Filler Words
Edit `speech_analysis.py` and modify the `filler_words` list in `detect_filler_words()` method.

### Adjust Scoring Weights
Edit `scoring.py` and modify the `emotion_scores` and `speech_emotion_scores` dictionaries.

### Change Analysis Duration
Use the sidebar sliders in the Streamlit app, or modify default values in the code.

## 📊 Scoring Breakdown

| Factor | Weight | Impact |
|--------|--------|--------|
| Facial Emotion | -25 to +10 | Negative emotions reduce score |
| Eye Contact | -25 to +10 | Poor eye contact significantly impacts score |
| Filler Words | -30 to +5 | Excessive fillers reduce score |
| Speech Emotion | -25 to +10 | Nervous/anxious speech reduces score |
| Speech Clarity | -15 to 0 | Very short responses reduce score |

## 🚀 Future Enhancements

- [ ] Real-time analysis (no separate recording phases)
- [ ] Custom question prompts
- [ ] Historical performance tracking
- [ ] Advanced ML models for emotion detection
- [ ] Multi-language support
- [ ] Export reports to PDF
- [ ] Integration with video conferencing platforms

## 📝 License

This project is open source and available for educational purposes.

## 🤝 Contributing

Contributions are welcome! Feel free to submit issues or pull requests.

## 🛠️ Available Commands

### Using Makefile (Cross-platform)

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

### Using Scripts

**Setup:**
- Windows: `setup.bat`
- Linux/Mac: `./setup.sh`

**Run:**
- Windows: `run.bat`
- Linux/Mac: `./run.sh`

**Validation:**
- All platforms: `python check_env.py`

## 📚 Documentation

- **[README.md](README.md)** - This file (overview)
- **[QUICKSTART.md](QUICKSTART.md)** - Quick start guide
- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Complete setup instructions
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - Troubleshooting guide

## 📧 Support

For issues or questions:
1. Run `python check_env.py` to diagnose issues
2. Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for solutions
3. Review [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed instructions

---

**Built with ❤️ using Python, Deep Learning, and NLP**

**🚀 Production-ready with automated DevOps pipeline**

## 🔐 Environment Variables Setup

Create a `.env` file in the project root (do not commit this file). Minimum required variables:

- **OPENAI_API_KEY**: your OpenAI API key used for LLM feedback.
- **APP_ENV**: set to `production` in deployed environments (default is `production`).
- **LOG_LEVEL**: optional log level (`INFO`, `WARNING`, `ERROR`, etc.). Defaults to `INFO`.

Example:

```bash
OPENAI_API_KEY=sk-...
APP_ENV=production
LOG_LEVEL=INFO
```

## 🐳 Run with Docker

You can run the full application in a container using the provided `Dockerfile`:

```bash
docker build -t ai-coach .
docker run --env-file .env -p 8501:8501 ai-coach
```

Then open `http://localhost:8501` in your browser.

## 🚀 Deploy on Render

This project ships with a `render.yaml` for one-click deployment on Render using Docker.

- Push your repository to GitHub or GitLab.
- In Render, create a **New Web Service** and point it to your repo.
- Render will detect `render.yaml` and build using the `Dockerfile`.
- Configure the **OPENAI_API_KEY** environment variable in Render’s dashboard (do not hardcode it).
- Once deployed, your app will be available over HTTPS on the Render URL.

## 🚀 Deploy on AWS EC2

To deploy on an Ubuntu-based EC2 instance:

1. **Launch EC2 instance**
   - Choose Ubuntu (20.04 or later).
   - Open ports **80** (HTTP) and optionally **8501** in the security group.
2. **SSH into the instance**
   - `ssh ubuntu@your-ec2-public-ip`
3. **Clone the project and configure environment**
   - Install Git if needed: `sudo apt-get update && sudo apt-get install -y git`
   - Clone your repository.
   - In the project root, create a `.env` file containing at least `OPENAI_API_KEY`.
4. **Run the deployment script**
   - Make the script executable: `chmod +x deploy_aws.sh`
   - Run: `./deploy_aws.sh`
5. **Access the app**
   - Open `http://your-ec2-public-ip/` in your browser.

The Docker container is configured with a restart policy so the app will automatically restart on reboot.
