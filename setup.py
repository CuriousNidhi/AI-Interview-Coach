"""
Setup script for AI Smart Interview Coach
Handles automated installation and environment setup
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required!")
        print(f"   Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python version: {sys.version.split()[0]}")

def create_virtual_env():
    """Create virtual environment if it doesn't exist"""
    venv_path = Path("venv")
    if venv_path.exists():
        print("✅ Virtual environment already exists")
        return str(venv_path)
    
    print("📦 Creating virtual environment...")
    try:
        subprocess.run([sys.executable, "-m", "venv", "venv"], check=True)
        print("✅ Virtual environment created successfully")
        return str(venv_path)
    except subprocess.CalledProcessError:
        print("❌ Failed to create virtual environment")
        sys.exit(1)

def get_pip_command():
    """Get pip command based on platform"""
    system = platform.system()
    if system == "Windows":
        return Path("venv") / "Scripts" / "pip.exe"
    else:
        return Path("venv") / "bin" / "pip"

def get_python_command():
    """Get python command based on platform"""
    system = platform.system()
    if system == "Windows":
        return Path("venv") / "Scripts" / "python.exe"
    else:
        return Path("venv") / "bin" / "python"

def upgrade_pip():
    """Upgrade pip to latest version"""
    print("📦 Upgrading pip...")
    pip_cmd = get_pip_command()
    try:
        subprocess.run([str(pip_cmd), "install", "--upgrade", "pip"], check=True)
        print("✅ Pip upgraded successfully")
    except subprocess.CalledProcessError:
        print("⚠️  Warning: Failed to upgrade pip, continuing anyway...")

def install_requirements():
    """Install requirements from requirements.txt"""
    print("📦 Installing requirements...")
    pip_cmd = get_pip_command()
    
    if not Path("requirements.txt").exists():
        print("❌ Error: requirements.txt not found!")
        sys.exit(1)
    
    try:
        subprocess.run([str(pip_cmd), "install", "-r", "requirements.txt"], check=True)
        print("✅ Requirements installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        print("💡 Try installing manually: pip install -r requirements.txt")
        sys.exit(1)

def install_pyaudio():
    """Install PyAudio with platform-specific handling"""
    print("📦 Installing PyAudio (platform-specific)...")
    pip_cmd = get_pip_command()
    system = platform.system()
    
    try:
        # Try direct installation first
        subprocess.run([str(pip_cmd), "install", "pyaudio>=0.2.11"], check=True, 
                      capture_output=True)
        print("✅ PyAudio installed successfully")
    except subprocess.CalledProcessError:
        print("⚠️  PyAudio installation failed, trying alternative methods...")
        
        if system == "Windows":
            print("💡 On Windows, you may need to:")
            print("   1. Install pipwin: pip install pipwin")
            print("   2. Then: pipwin install pyaudio")
            print("   3. Or download wheel from: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio")
        elif system == "Darwin":  # macOS
            print("💡 On macOS, try: brew install portaudio")
            print("   Then: pip install pyaudio")
        else:  # Linux
            print("💡 On Linux, try: sudo apt-get install portaudio19-dev")
            print("   Then: pip install pyaudio")
        
        response = input("Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(1)

def create_directories():
    """Create necessary directories"""
    dirs = ["models", "logs"]
    for dir_name in dirs:
        Path(dir_name).mkdir(exist_ok=True)
    print("✅ Created necessary directories")

def main():
    """Main setup function"""
    print("=" * 60)
    print("🚀 AI Smart Interview Coach - Setup")
    print("=" * 60)
    
    check_python_version()
    create_virtual_env()
    upgrade_pip()
    install_requirements()
    install_pyaudio()
    create_directories()
    
    print("\n" + "=" * 60)
    print("✅ Setup completed successfully!")
    print("=" * 60)
    print("\n📝 Next steps:")
    print("   1. Activate virtual environment:")
    system = platform.system()
    if system == "Windows":
        print("      venv\\Scripts\\activate")
    else:
        print("      source venv/bin/activate")
    print("   2. Run the application:")
    print("      streamlit run app.py")
    print("\n💡 Or use the run scripts:")
    if system == "Windows":
        print("      run.bat")
    else:
        print("      ./run.sh")

if __name__ == "__main__":
    main()
