@echo off
REM ============================================================================
REM AI Smart Interview Coach - Windows Run Script
REM Quick launch script for the Streamlit application
REM ============================================================================

setlocal

echo.
echo ============================================================================
echo   AI Smart Interview Coach - Starting Application
echo ============================================================================
echo.

REM Check if virtual environment exists
if not exist "venv\" (
    echo [ERROR] Virtual environment not found!
    echo [INFO] Please run setup.bat first
    pause
    exit /b 1
)

REM Activate virtual environment
echo [INFO] Activating virtual environment...
call venv\Scripts\activate.bat

REM Check if app.py exists
if not exist "app.py" (
    echo [ERROR] app.py not found!
    pause
    exit /b 1
)

REM Validate environment
echo [INFO] Validating environment...
python check_env.py
if errorlevel 1 (
    echo [WARNING] Some dependencies may be missing
    echo [INFO] Continuing anyway...
    timeout /t 3 /nobreak >nul
)

REM Create necessary directories
if not exist "models" mkdir models
if not exist "logs" mkdir logs

REM Run Streamlit app
echo.
echo [INFO] Starting Streamlit application...
echo [INFO] The application will open in your default browser
echo [INFO] Press Ctrl+C to stop the application
echo.

streamlit run app.py

REM If streamlit command fails
if errorlevel 1 (
    echo.
    echo [ERROR] Failed to start application
    echo [INFO] Make sure Streamlit is installed: pip install streamlit
    pause
    exit /b 1
)
