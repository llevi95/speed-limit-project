"""
Run everything with one command
"""
import subprocess
import sys
import os
from pathlib import Path

def run_step(cmd, description):
    """Run a command and exit if it fails"""
    print(f"\n{description}")
    result = subprocess.run(cmd, check=False)
    if result.returncode != 0:
        print(f"❌ Error: {description} failed!")
        sys.exit(1)
    print(f"✓ {description} completed successfully")

print("Speed Limit Project - Simple Version")
print("=" * 40)

# Check if we're in a virtual environment
in_venv = hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)

if not in_venv:
    print("\n⚠️  WARNING: Not running in a virtual environment!")
    print("Creating and using virtual environment...")

    venv_path = Path("venv")

    # Step 1: Create virtual environment if it doesn't exist
    if not venv_path.exists():
        run_step([sys.executable, "-m", "venv", "venv"], "Creating virtual environment")

    # Determine the correct Python path in venv
    if sys.platform == "win32":
        python_venv = str(venv_path / "Scripts" / "python.exe")
    else:
        python_venv = str(venv_path / "bin" / "python")

    # Step 2: Install requirements in venv
    run_step([python_venv, "-m", "pip", "install", "-r", "requirements.txt"],
             "Installing requirements in virtual environment")

    # Step 3: Prepare data
    run_step([python_venv, "src/data/prepare_data.py"], "Preparing data")

    # Step 4: Train model
    run_step([python_venv, "src/model/train_model.py"], "Training model")

    # Step 5: Launch GUI
    print("\n4. Launching application...")
    subprocess.run([python_venv, "src/app/speed_limit_app.py"])
else:
    # Already in venv, proceed normally
    # Step 1: Install requirements
    run_step([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"],
             "Installing requirements")

    # Step 2: Prepare data
    run_step([sys.executable, "src/data/prepare_data.py"], "Preparing data")

    # Step 3: Train model
    run_step([sys.executable, "src/model/train_model.py"], "Training model")

    # Step 4: Launch GUI
    print("\n4. Launching application...")
    subprocess.run([sys.executable, "src/app/speed_limit_app.py"])