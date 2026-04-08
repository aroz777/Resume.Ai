#!/usr/bin/env python3
"""
Startup script for Resume Analyzer backend that handles virtual environment activation
"""

import os
import sys
import subprocess
import platform

def is_venv_activated():
    """Check if virtual environment is activated"""
    return hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)

def activate_venv():
    """Activate virtual environment if not already activated"""
    if is_venv_activated():
        print("Virtual environment is already activated")
        return True
    
    venv_path = os.path.join(os.path.dirname(__file__), '..', '.venv')
    
    if not os.path.exists(venv_path):
        print(f"ERROR: Virtual environment not found at {venv_path}")
        print("Please create a virtual environment first:")
        print("python -m venv .venv")
        return False
    
    if platform.system() == "Windows":
        activate_script = os.path.join(venv_path, 'Scripts', 'activate.bat')
    else:
        activate_script = os.path.join(venv_path, 'bin', 'activate')
    
    if not os.path.exists(activate_script):
        print(f"ERROR: Activate script not found at {activate_script}")
        return False
    
    print("Activating virtual environment...")
    
    if platform.system() == "Windows":
        # For Windows, we need to run the activate script and then the uvicorn command
        cmd = f'cmd /c "call {activate_script} && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000"'
        subprocess.run(cmd, shell=True)
    else:
        # For Unix-like systems
        cmd = f'source {activate_script} && python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000'
        subprocess.run(cmd, shell=True, executable='/bin/bash')
    
    return True

if __name__ == "__main__":
    if not activate_venv():
        print("Starting server without virtual environment (not recommended)")
        # Fallback: run without virtual environment
        subprocess.run([sys.executable, "-m", "uvicorn", "main:app", "--reload", "--host", "0.0.0.0", "--port", "8000"])
