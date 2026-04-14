#!/usr/bin/env python3
"""
Environment wrapper for bilibili-video-recommend skill.
Automatically manages virtual environment and dependencies.
"""

import os
import subprocess
import sys
from pathlib import Path

SKILL_DIR = Path(__file__).parent.parent
VENV_DIR = SKILL_DIR / ".venv"
REQUIREMENTS_FILE = SKILL_DIR / "requirements.txt"


def setup_venv():
    """Create virtual environment if it doesn't exist."""
    if not VENV_DIR.exists():
        print("Creating virtual environment...")
        subprocess.run([sys.executable, "-m", "venv", str(VENV_DIR)], check=True)


def install_dependencies():
    """Install dependencies if not already installed."""
    pip_exe = VENV_DIR / "Scripts" / "pip.exe" if sys.platform == "win32" else VENV_DIR / "bin" / "pip"
    if not pip_exe.exists():
        return
    subprocess.run([str(pip_exe), "install", "-q", "-r", str(REQUIREMENTS_FILE)], check=True)


def get_python_executable():
    """Get the Python executable from the virtual environment."""
    if sys.platform == "win32":
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


def main():
    """Main entry point."""
    setup_venv()
    install_dependencies()

    if len(sys.argv) < 2:
        print("Usage: python run.py <script> [args...]")
        print("Available scripts:")
        print("  recommend.py - Search bilibili videos and send recommendation email")
        sys.exit(1)

    script_name = sys.argv[1]
    script_path = SKILL_DIR / "scripts" / script_name

    if not script_path.exists():
        print(f"Error: Script not found: {script_name}")
        sys.exit(1)

    python_exe = get_python_executable()
    subprocess.run([str(python_exe), str(script_path)] + sys.argv[2:])


if __name__ == "__main__":
    main()
