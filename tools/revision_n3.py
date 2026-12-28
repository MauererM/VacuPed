"""Run the N3 proposal without touching the L baseline.

    python tools/revision_n3.py budget
    python tools/revision_n3.py climb 10
    python tools/revision_n3.py stand
    python tools/revision_n3.py trot

Copies the repository tools and the N3 inputs to build/N3/run and works there. Uses the locked Python environment.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "build/N3/run"
SIM = ROOT / "simulation/revision-N3"


def prepare():
    shutil.rmtree(RUN, ignore_errors=True)
    for d in ("tools", "simulation", "budgets", "hardware/mechanical", "hardware/controller", "build"):
        (RUN / d).mkdir(parents=True)
    for f in ("tools/budget.py", "tools/result.py", "budgets/assumptions.json", "hardware/controller/placement.csv"):
        shutil.copy(ROOT / f, RUN / f)
    for f in ("gait.npz", "socket-envelope.csv"):
        shutil.copy(ROOT / "simulation" / f, RUN / "simulation" / f)
    for f in SIM.iterdir():
        if f.is_file():
            shutil.copy(f, RUN / "simulation" / f.name)
    shutil.copy(ROOT / "hardware/mechanical/revision-N3/structure.json", RUN / "hardware/mechanical/structure.json")


def run(*args):
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1")
    subprocess.run([sys.executable, *args], cwd=RUN, env=env, check=True)


def main():
    task = sys.argv[1] if len(sys.argv) > 1 else "budget"
    if task not in ("budget", "climb", "stand", "trot"):
        raise SystemExit(__doc__)
    prepare()
    run("tools/budget.py")
    mass = json.loads((RUN / "build/summary.json").read_text())["mass_kg"]
    if not 15 <= mass <= 16:
        raise SystemExit(f"Mass {mass:.3f} kg is outside the 15 to 16 kg budget")
    if task == "climb":
        n = sys.argv[2] if len(sys.argv) > 2 else "2"
        run("simulation/climb.py", n)
        run("tools/result.py", n)
    elif task in ("stand", "trot"):
        run(f"simulation/{task}.py", *sys.argv[2:])


if __name__ == "__main__":
    main()
