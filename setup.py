"""
DevUtils setup script — run once after cloning on any machine.
Usage: python setup.py
"""
import subprocess
import sys
import shutil
from pathlib import Path

ROOT = Path(__file__).parent
VENV = ROOT / ".venv"
PY = VENV / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
PIP = VENV / ("Scripts/pip.exe" if sys.platform == "win32" else "bin/pip")


def run(cmd, **kwargs):
    result = subprocess.run(cmd, check=True, **kwargs)
    return result


def main():
    print("\n── DevUtils Setup ──────────────────────────────")

    # 1. Create virtual environment
    if not VENV.exists():
        print("Creating virtual environment...")
        run([sys.executable, "-m", "venv", str(VENV)])
    else:
        print("Virtual environment already exists — skipping.")

    # 2. Upgrade pip
    print("Upgrading pip...")
    run([str(PIP), "install", "--quiet", "--upgrade", "pip"])

    # 3. Install dependencies
    print("Installing dependencies...")
    run([str(PIP), "install", "--quiet", "-r", str(ROOT / "requirements.txt")])

    # 4. Check Git
    if shutil.which("git"):
        print("Git: found")
    else:
        print("WARNING: git not found on PATH — Git Manager will not work.")
        print("         Install Git from https://git-scm.com and re-run setup.")

    # 5. Copy config examples if no config exists yet
    for example in ROOT.rglob("config.example.yml"):
        target = example.parent / "config.yml"
        if not target.exists():
            shutil.copy(example, target)
            print(f"Created {target.relative_to(ROOT)}")

    # 6. Create logs directory
    (ROOT / "logs").mkdir(exist_ok=True)
    (ROOT / "logs" / ".gitkeep").touch(exist_ok=True)

    print("\n── Setup complete ──────────────────────────────")
    print(f"Python : {PY}")
    print("Start  : python launcher/src/app.py")
    print("        (or double-click launcher/run_ui.bat on Windows)")
    print("URL    : http://localhost:5010")
    print("────────────────────────────────────────────────\n")


if __name__ == "__main__":
    main()
