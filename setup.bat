@echo off
REM ============================================================================
REM AI Smart Interview Coach - Windows Setup Script
REM Automated installation and environment setup for Windows
REM ============================================================================

setlocal enabledelayedexpansion

echo.
echo ============================================================================
echo   AI Smart Interview Coach - Windows Setup
echo ============================================================================
echo.

REM Check Python installation
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH!
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [INFO] Python found:
python --version

REM Check if virtual environment exists
if exist "venv\" (
    echo [INFO] Virtual environment already exists
    set SKIP_VENV=1
) else (
    echo [INFO] Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [SUCCESS] Virtual environment created
)

REM Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo [INFO] Upgrading pip...
python -m pip install --upgrade pip --quiet
if errorlevel 1 (
    echo [WARNING] Failed to upgrade pip, continuing anyway...
)

REM Install requirements
echo [INFO] Installing requirements...
if not exist "requirements.txt" (
    echo [ERROR] requirements.txt not found!
    pause
    exit /b 1
)

python -m pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install requirements
    echo [INFO] Trying to install individually...
    python -m pip install streamlit opencv-python mediapipe deepface speechrecognition librosa sounddevice numpy scipy tensorflow torch pandas Pillow tqdm colorama
)

REM Install PyAudio (Windows-specific)
echo [INFO] Installing PyAudio...
python -m pip install pyaudio >nul 2>&1
if errorlevel 1 (
    echo [WARNING] PyAudio installation failed
    echo [INFO] Trying alternative method with pipwin...
    python -m pip install pipwin >nul 2>&1
    if not errorlevel 1 (
        pipwin install pyaudio
    ) else (
        echo [WARNING] pipwin installation failed
        echo [INFO] You may need to install PyAudio manually:
        echo        Download from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
        echo        Then install: pip install PyAudio-*.whl
    )
)

REM Create necessary directories
echo [INFO] Creating directories...
if not exist "models" mkdir models
if not exist "logs" mkdir logs

REM Validate installation
echo [INFO] Validating installation...
python check_env.py
if errorlevel 1 (
    echo [WARNING] Some dependencies may be missing, but setup completed
)

echo.
echo ============================================================================
echo   Setup Complete!
echo ============================================================================
echo.
echo [INFO] To run the application:
echo        1. Double-click run.bat
echo        2. Or run: streamlit run app.py
echo.
echo [INFO] To activate virtual environment manually:
echo        venv\Scripts\activate
echo.

pause
