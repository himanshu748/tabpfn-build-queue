"""Offline regression check. Run from this project directory."""
import json, subprocess, sys
from pathlib import Path
import run


def data(name):
    return json.loads(Path(name).read_text())


assert list(run.feasible(.8565,.626))==[(267,35,284)]
subprocess.run([sys.executable,'run.py'],check=True,stdout=subprocess.DEVNULL)
print("Regression check passed")
