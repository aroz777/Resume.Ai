#!/usr/bin/env python3
"""
Setup script for Resume Analyzer backend environment
Run this script to create a .env file with proper configuration
"""

import os
import subprocess
import sys

def create_env_file():
    """Create .env file with example configuration"""
    env_content = """# OpenAI API Configuration (REQUIRED)
OPENAI_API_KEY=your_openai_api_key_here

# Application Configuration
APP_ENV=development
DEBUG=True
LOG_LEVEL=INFO

# CORS Origins (comma-separated)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# File Upload Configuration
MAX_FILE_SIZE=10485760
ALLOWED_FILE_TYPES=pdf,docx,txt
"""
    
    env_path = ".env"
    
    if os.path.exists(env_path):
        print(f"WARNING: {env_path} already exists. Skipping creation.")
        return
    
    try:
        with open(env_path, 'w') as f:
            f.write(env_content)
        
        print(f"SUCCESS: Created {env_path}")
        print("Please edit the file and add your OpenAI API key")
        print("Get your API key from: https://platform.openai.com/api-keys")
        
    except Exception as e:
        print(f"ERROR: Error creating {env_path}: {e}")

def install_dependencies():
    """Install dependencies from requirements.txt"""
    requirements_path = "requirements.txt"
    if not os.path.exists(requirements_path):
        print(f"ERROR: {requirements_path} not found. Cannot install dependencies.")
        return False
    
    print("Installing dependencies from requirements.txt...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", requirements_path])
        print("SUCCESS: Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"ERROR: Failed to install dependencies: {e}")
        return False

def download_nltk_data():
    """Download required NLTK data"""
    try:
        import nltk
        print("Downloading NLTK data...")
        nltk.download('punkt', quiet=True)
        print("SUCCESS: NLTK data downloaded successfully")
    except ImportError:
        print("WARNING: NLTK not installed. Run: pip install -r requirements.txt")
    except Exception as e:
        print(f"ERROR: Error downloading NLTK data: {e}")

if __name__ == "__main__":
    print("Setting up Resume Analyzer backend environment...")
    print()
    
    create_env_file()
    print()
    
    if install_dependencies():
        print()
        download_nltk_data()
        print()
    
    print("Setup complete! Next steps:")
    print("1. Edit backend/.env and add your OpenAI API key")
    print("2. Run: npm run dev:backend (to start backend with virtual environment)")
    print("3. Run: npm run dev:frontend (to start frontend)")
    print("4. Or run: npm run dev (to start both simultaneously)")
