#!/bin/bash
# ============================================================================
# AI Smart Interview Coach - Linux/Mac Setup Script
# Automated installation and environment setup for Unix-like systems
# ============================================================================

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored messages
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

echo ""
echo "============================================================================"
echo "  AI Smart Interview Coach - Linux/Mac Setup"
echo "============================================================================"
echo ""

# Detect OS
if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="macOS"
    PACKAGE_MANAGER="brew"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="Linux"
    if command -v apt-get &> /dev/null; then
        PACKAGE_MANAGER="apt"
    elif command -v yum &> /dev/null; then
        PACKAGE_MANAGER="yum"
    elif command -v pacman &> /dev/null; then
        PACKAGE_MANAGER="pacman"
    else
        PACKAGE_MANAGER="unknown"
    fi
else
    OS="Unknown"
    PACKAGE_MANAGER="unknown"
fi

print_info "Detected OS: $OS"

# Check Python installation
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed!"
    echo "Please install Python 3.8+ from https://www.python.org/downloads/"
    exit 1
fi

PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
print_success "Python found: $PYTHON_VERSION"

# Check Python version (3.8+)
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 8 ]); then
    print_error "Python 3.8 or higher is required!"
    exit 1
fi

# Create virtual environment
if [ -d "venv" ]; then
    print_info "Virtual environment already exists"
else
    print_info "Creating virtual environment..."
    python3 -m venv venv
    print_success "Virtual environment created"
fi

# Activate virtual environment
print_info "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
print_info "Upgrading pip..."
pip install --upgrade pip --quiet || print_warning "Failed to upgrade pip, continuing..."

# Install system dependencies for PyAudio (if needed)
if [ "$OS" == "macOS" ]; then
    if ! command -v brew &> /dev/null; then
        print_warning "Homebrew not found. PyAudio may fail to install."
        print_info "Install Homebrew: https://brew.sh"
    else
        if ! brew list portaudio &> /dev/null; then
            print_info "Installing portaudio (required for PyAudio)..."
            brew install portaudio || print_warning "Failed to install portaudio"
        fi
    fi
elif [ "$OS" == "Linux" ]; then
    if [ "$PACKAGE_MANAGER" == "apt" ]; then
        print_info "Installing system dependencies for PyAudio..."
        sudo apt-get update -qq
        sudo apt-get install -y portaudio19-dev python3-pyaudio || print_warning "Failed to install portaudio19-dev"
    elif [ "$PACKAGE_MANAGER" == "yum" ]; then
        print_info "Installing system dependencies for PyAudio..."
        sudo yum install -y portaudio-devel || print_warning "Failed to install portaudio-devel"
    elif [ "$PACKAGE_MANAGER" == "pacman" ]; then
        print_info "Installing system dependencies for PyAudio..."
        sudo pacman -S --noconfirm portaudio || print_warning "Failed to install portaudio"
    fi
fi

# Install requirements
print_info "Installing requirements..."
if [ ! -f "requirements.txt" ]; then
    print_error "requirements.txt not found!"
    exit 1
fi

pip install -r requirements.txt || {
    print_warning "Some packages failed to install, trying individually..."
    pip install streamlit opencv-python mediapipe deepface speechrecognition librosa sounddevice numpy scipy tensorflow torch pandas Pillow tqdm colorama
}

# Install PyAudio
print_info "Installing PyAudio..."
pip install pyaudio || print_warning "PyAudio installation failed. Audio features may not work."

# Create necessary directories
print_info "Creating directories..."
mkdir -p models logs

# Validate installation
print_info "Validating installation..."
python check_env.py || print_warning "Some dependencies may be missing"

echo ""
echo "============================================================================"
echo "  Setup Complete!"
echo "============================================================================"
echo ""
print_success "Installation completed successfully!"
echo ""
echo "To run the application:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Run: streamlit run app.py"
echo "  3. Or use: ./run.sh"
echo ""
