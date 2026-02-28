#!/bin/bash
# ============================================================================
# AI Smart Interview Coach - Linux/Mac Run Script
# Quick launch script for the Streamlit application
# ============================================================================

set -e

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo ""
echo "============================================================================"
echo "  AI Smart Interview Coach - Starting Application"
echo "============================================================================"
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${RED}[ERROR]${NC} Virtual environment not found!"
    echo -e "${BLUE}[INFO]${NC} Please run setup.sh first"
    exit 1
fi

# Activate virtual environment
echo -e "${BLUE}[INFO]${NC} Activating virtual environment..."
source venv/bin/activate

# Check if app.py exists
if [ ! -f "app.py" ]; then
    echo -e "${RED}[ERROR]${NC} app.py not found!"
    exit 1
fi

# Validate environment
echo -e "${BLUE}[INFO]${NC} Validating environment..."
python check_env.py || echo -e "${YELLOW}[WARNING]${NC} Some dependencies may be missing"

# Create necessary directories
mkdir -p models logs

# Run Streamlit app
echo ""
echo -e "${BLUE}[INFO]${NC} Starting Streamlit application..."
echo -e "${BLUE}[INFO]${NC} The application will open in your default browser"
echo -e "${BLUE}[INFO]${NC} Press Ctrl+C to stop the application"
echo ""

streamlit run app.py
