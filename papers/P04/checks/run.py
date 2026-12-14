"""Run all P04 checks with assertions enabled. No third-party packages required."""
from pathlib import Path
import subprocess
import sys

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    scripts = sorted(root.glob("check_*.py"))
    if not scripts:
        raise RuntimeError("No P04 checks found")
    for script in scripts:
        print(f"--- {script.name} ---", flush=True)
        subprocess.run([sys.executable, "-I", "-B", str(script)], cwd=root, check=True)
    print(f"P04 completed {len(scripts)} finite checks.")
