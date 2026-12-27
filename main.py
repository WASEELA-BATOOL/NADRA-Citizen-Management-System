#!/usr/bin/env python3
"""
NADRA Citizen Management System - Application Launcher
=======================================================

University Data Structures Project (fictional demo data only;
not affiliated with NADRA).

Simply run this file - in VS Code or from a terminal:

    python main.py

On the first run it automatically:
  1. Creates a virtual environment (venv) if it does not exist.
  2. Installs the packages listed in requirements.txt.
On every run it then starts the application and prints your local link.
No manual setup is required after the first run.
"""

import os
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
BACKEND_DIR = PROJECT_ROOT / "backend"
VENV_DIR = PROJECT_ROOT / "venv"
REQUIREMENTS = PROJECT_ROOT / "requirements.txt"
SETUP_MARKER = VENV_DIR / ".setup_complete"
PORT = os.environ.get("PORT", "8000")


def venv_python() -> Path:
    """Return the Python executable inside the virtual environment."""
    if os.name == "nt":  # Windows
        return VENV_DIR / "Scripts" / "python.exe"
    return VENV_DIR / "bin" / "python"


def ensure_virtual_environment() -> Path:
    """Create the virtual environment if it does not already exist."""
    python = venv_python()
    if python.exists():
        print("[OK] Virtual environment found.")
        return python
    print("First-time setup: creating virtual environment (venv)...")
    subprocess.run([sys.executable, "-m", "venv", str(VENV_DIR)], check=True)
    print("[OK] Virtual environment created successfully.")
    return python


def ensure_requirements(python: Path) -> None:
    """Install requirements once; skip silently on later runs."""
    if SETUP_MARKER.exists():
        print("[OK] Requirements already installed. Skipping setup.")
        return
    print("First-time setup: installing requirements...")
    if REQUIREMENTS.exists():
        subprocess.run(
            [str(python), "-m", "pip", "install", "-r", str(REQUIREMENTS)],
            check=True,
        )
    SETUP_MARKER.write_text("setup complete\n", encoding="utf-8")
    print("[OK] Requirements installed successfully.")


def main() -> int:
    sys.stdout.reconfigure(line_buffering=True)
    print("=" * 62)
    print("  NADRA Citizen Management System")
    print("  University Data Structures Project")
    print("=" * 62)

    try:
        python = ensure_virtual_environment()
        ensure_requirements(python)
    except subprocess.CalledProcessError:
        print("\n[ERROR] Automatic setup failed.")
        print("Please make sure Python 3.10 or newer is installed,")
        print("then run this file again:  python main.py")
        return 1

    print("\nApplication is starting...")
    print(f"Your link is ready: http://localhost:{PORT}")
    print("Open the link above in your browser to use the application.")
    print("Press Ctrl+C in this window to stop the application.\n")

    env = dict(os.environ, PORT=str(PORT))
    try:
        result = subprocess.run(
            [str(python), str(BACKEND_DIR / "server.py")],
            cwd=str(BACKEND_DIR), env=env,
        )
        return result.returncode
    except KeyboardInterrupt:
        print("\nApplication stopped. Thank you for using the system.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
