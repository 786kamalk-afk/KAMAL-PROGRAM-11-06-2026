"""
Install required dependencies for the wiring
"""

import subprocess
import sys

def install_packages():
    """Install required packages"""
    packages = [
        'pandas',
        'numpy',
        'torch',
        'scikit-learn',
        'pytest'
    ]
    
    print("Installing required packages...")
    for package in packages:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            print(f"  ✓ {package}")
        except subprocess.CalledProcessError:
            print(f"  ✗ Failed to install {package}")
    
    print("\n✅ Package installation complete")

if __name__ == "__main__":
    install_packages()