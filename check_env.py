import cv2
import sounddevice as sd
import socket
import importlib
import sys
from typing import List

REQUIRED = [
    "streamlit",
    "cv2",
    "deepface",
    "mediapipe",
    "librosa",
    "speech_recognition",
    "pyaudio",
    "sounddevice",
    "transformers",
    "torch",
    "tensorflow",
    "scikit_learn",
    "openai",
    "python_dotenv",
    "reportlab",
]


def check_camera() -> bool:
    try:
        cap = cv2.VideoCapture(0)
        ok, _ = cap.read()
        cap.release()
        return bool(ok)
    except Exception:
        return False


def check_mic() -> bool:
    try:
        devices = sd.query_devices()
        return len(devices) > 0
    except Exception:
        return False


def check_internet(host: str = "8.8.8.8", port: int = 53, timeout: float = 3.0) -> bool:
    try:
        socket.setdefaulttimeout(timeout)
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).connect((host, port))
        return True
    except Exception:
        return False


def check_packages() -> List[str]:
    missing = []
    for pkg in REQUIRED:
        name = pkg
        try:
            importlib.import_module(name if name != "cv2" else "cv2")
        except Exception:
            missing.append(pkg)
    return missing


if __name__ == "__main__":
    print("Camera available:", check_camera())
    print("Microphone available:", check_mic())
    print("Internet available:", check_internet())
    missing = check_packages()
    if missing:
        print("Missing packages:", missing)
    else:
        print("All required packages importable.")
"""
Environment Validation Script
Checks if all required dependencies and hardware are available
"""

import sys
import platform
import importlib
from typing import List, Tuple

# Required packages and their import names
REQUIRED_PACKAGES = [
    ("streamlit", "streamlit"),
    ("opencv-python", "cv2"),
    ("mediapipe", "mediapipe"),
    ("deepface", "deepface"),
    ("speechrecognition", "speech_recognition"),
    ("librosa", "librosa"),
    ("sounddevice", "sounddevice"),
    ("numpy", "numpy"),
    ("scipy", "scipy"),
    ("pandas", "pandas"),
    ("Pillow", "PIL"),
    ("tensorflow", "tensorflow"),
    ("torch", "torch"),
]

OPTIONAL_PACKAGES = [
    ("pyaudio", "pyaudio"),
    ("tqdm", "tqdm"),
    ("colorama", "colorama"),
]

def check_python_version() -> Tuple[bool, str]:
    """Check Python version"""
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        return True, f"Python {version.major}.{version.minor}.{version.micro}"
    return False, f"Python {version.major}.{version.minor}.{version.micro} (3.8+ required)"

def check_package(package_name: str, import_name: str) -> Tuple[bool, str]:
    """Check if a package is installed"""
    try:
        module = importlib.import_module(import_name)
        version = getattr(module, "__version__", "unknown")
        return True, version
    except ImportError:
        return False, "not installed"

def check_camera() -> Tuple[bool, str]:
    """Check if camera is available"""
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            cap.release()
            return True, "Available"
        return False, "Not accessible"
    except Exception as e:
        return False, f"Error: {str(e)}"

def check_microphone() -> Tuple[bool, str]:
    """Check if microphone is available"""
    try:
        import sounddevice as sd
        devices = sd.query_devices()
        input_devices = [d for d in devices if d['max_input_channels'] > 0]
        if input_devices:
            return True, f"{len(input_devices)} device(s) found"
        return False, "No input devices found"
    except Exception as e:
        return False, f"Error: {str(e)}"

def check_internet() -> Tuple[bool, str]:
    """Check internet connectivity (for Google Speech Recognition)"""
    try:
        import urllib.request
        urllib.request.urlopen("https://www.google.com", timeout=5)
        return True, "Connected"
    except Exception:
        return False, "Not connected (Speech-to-text may not work)"

def print_check(name: str, status: bool, details: str, required: bool = True):
    """Print check result"""
    status_symbol = "✅" if status else ("❌" if required else "⚠️")
    status_text = "PASS" if status else ("FAIL" if required else "WARN")
    print(f"{status_symbol} {name:30} [{status_text:4}] {details}")

def main():
    """Main validation function"""
    print("=" * 70)
    print("🔍 AI Smart Interview Coach - Environment Validation")
    print("=" * 70)
    print()
    
    all_checks_passed = True
    warnings = []
    
    # Python version
    print("📋 Python Environment")
    print("-" * 70)
    python_ok, python_info = check_python_version()
    print_check("Python Version", python_ok, python_info)
    if not python_ok:
        all_checks_passed = False
    print()
    
    # Required packages
    print("📦 Required Packages")
    print("-" * 70)
    missing_packages = []
    for package_name, import_name in REQUIRED_PACKAGES:
        installed, version = check_package(package_name, import_name)
        print_check(package_name, installed, version)
        if not installed:
            missing_packages.append(package_name)
            all_checks_passed = False
    print()
    
    # Optional packages
    print("📦 Optional Packages")
    print("-" * 70)
    for package_name, import_name in OPTIONAL_PACKAGES:
        installed, version = check_package(package_name, import_name)
        print_check(package_name, installed, version, required=False)
        if not installed:
            warnings.append(f"{package_name} is optional but recommended")
    print()
    
    # Hardware checks
    print("🖥️  Hardware")
    print("-" * 70)
    camera_ok, camera_info = check_camera()
    print_check("Webcam", camera_ok, camera_info)
    if not camera_ok:
        warnings.append("Webcam not accessible - face analysis will not work")
    
    mic_ok, mic_info = check_microphone()
    print_check("Microphone", mic_ok, mic_info)
    if not mic_ok:
        warnings.append("Microphone not accessible - speech analysis will not work")
    print()
    
    # Network check
    print("🌐 Network")
    print("-" * 70)
    internet_ok, internet_info = check_internet()
    print_check("Internet Connection", internet_ok, internet_info, required=False)
    if not internet_ok:
        warnings.append("No internet - Google Speech Recognition will not work")
    print()
    
    # System information
    print("💻 System Information")
    print("-" * 70)
    print(f"Platform: {platform.system()} {platform.release()}")
    print(f"Architecture: {platform.machine()}")
    print(f"Processor: {platform.processor()}")
    print()
    
    # Summary
    print("=" * 70)
    if all_checks_passed:
        print("✅ All required checks passed!")
        if warnings:
            print("\n⚠️  Warnings:")
            for warning in warnings:
                print(f"   - {warning}")
    else:
        print("❌ Some required checks failed!")
        print("\n📝 Missing packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n💡 To install missing packages:")
        print("   pip install -r requirements.txt")
        if "pyaudio" in missing_packages:
            print("\n⚠️  PyAudio requires system dependencies:")
            print("   Windows: pip install pipwin && pipwin install pyaudio")
            print("   macOS: brew install portaudio")
            print("   Linux: sudo apt-get install portaudio19-dev")
    
    print("=" * 70)
    
    return 0 if all_checks_passed else 1

if __name__ == "__main__":
    sys.exit(main())
