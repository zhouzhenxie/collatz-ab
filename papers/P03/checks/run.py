"""Reproduce finite checks with Python 3.10+ and assertions enabled."""
from pathlib import Path
import subprocess
import sys

base=Path(__file__).resolve().parent
programs=sorted(base.glob('check_*.py'))
if len(programs)!=15:
    raise RuntimeError("Expected 15 verification scripts")
for program in programs:
    print("Running",program.name,flush=True)
    subprocess.run([sys.executable,'-E','-B',program.name],cwd=base,check=True)
print("Completed",len(programs),"finite checks.")
