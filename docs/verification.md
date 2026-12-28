# Reproduce the preview

Run from repository root on Linux x86-64 with Git, a C11 compiler and Python 3.12. No GPU or display is needed. Use one numerical worker for repeatability. Do not use optimized Python with assertions disabled.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.lock
export OPENBLAS_NUM_THREADS=1
python tools/review.py
python tools/check.py
python simulation/climb.py 2
python tools/result.py 2
```

The review scans the Git index for unexpected file types, paths, address and credential patterns and extracts FreeCAD XML. Inspect new binary metadata and history manually as well. The check rebuilds the ledger, compares the summary and archived hashes, checks each reference once, loads MuJoCo, checks aggregate mass, validates requirement rows and runs the C supervisor tests. That supervisor is a logic model. No flashed STM32 runtime is supplied.

## Mechanical and electrical review

Open Robot-L-Review.FCStd or Robot-L-Open.FCStd in FreeCAD 1.1.3. Keep the originals unchanged. Run the following after the ledger build to create the updated engineering assembly. A separate Pixi environment supplies FreeCAD.

```bash
pixi install --locked --manifest-path cad/pixi.toml
export FC="$PWD/cad/.pixi/envs/default"
PYTHONPATH="$FC/lib" "$FC/bin/python" tools/cad.py
PYTHONPATH="$FC/lib" "$FC/bin/python" tools/cad.py --proxy
```

The detailed path verifies STEP validity, solid count and volume agreement and copies the archived placements. The proxy uses cylinders. The generated documents under build/ carry updated mass properties and schematic package geometry. Use the original colored views for appearance. Standalone BReps are editable solids without original parametric history. When changing a shape update structure.json, material, center, inertia, collision model and matching assembly together. Positions use mm in CAD and SI in MuJoCo. Confirm frame orientation before reusing a tensor.

Open hardware/controller/E1.kicad_pro in KiCad 10.0.8. Use the project library tables. Refill copper and save before running `bash tools/board.sh`. Set KICAD_CLI to an alternate executable path if needed. Check build/ERC.rpt and build/DRC.rpt. The reported baseline has zero violations, unconnected items and parity issues. Review [engineering limitations](controller.md). Earlier electrical sweep counts there are historical evidence. This snapshot reproduces ERC, DRC and host logic tests only. Re-export placement.csv and the models when editing the PCB. KiCad edits do not automatically propagate to CAD.

## Ten-rise trial

Repeat the last two Python commands with 10 instead of 2. Defaults use a known map, simulated pose, a 24-knot reference, kinematic and load feedforward, feedback correction and torque-limited joint PD control. One rise takes 12 simulated seconds. The experimental 28 Nm limit is reduced by the socket envelope. This trial neither trains a policy nor verifies actuator thermal limits. The regression checks duration, finite data, rise within 25 mm of the cumulative ideal, commanded limits and zero detected non-foot vertical contact above the reporting filter.

[Reference results](trial.json) cover 120,901 samples at 1 ms. The one sample without recorded foot force is at initialization. Contacts use absolute vertical components above 0.2 N. A zero non-foot reading cannot rule out grazing, horizontal contact or interference in omitted geometry. Check actual clearances separately.

The columns of build/run-telemetry.npy are zero-based. The twelve channels follow FL, FR, RL, RR with HAA, HFE, KFE per leg.

| Columns | Signal |
|---|---|
| 0 | Tick in ms, including −400 ms lead-in |
| 1–12 | Joint angles including offsets, radians |
| 13–24 | Angular speeds, rad/s |
| 25–36 | Actuator forces in the joint-drive model, Nm |
| 37–48 | Active limits, Nm |
| 49–52 | Foot loads, N |
| 53 | Other reported vertical contact, N |
| 54–56 | Base position, m |
| 57 | Largest linkage constraint residual, m |

## Revision N3 proposal

These commands work in build/N3/run and leave the L baseline untouched. They need only the locked Python environment.

```bash
python tools/revision_n3.py climb 10
python tools/revision_n3.py stand
python tools/revision_n3.py trot
```

[Reference results](trial-n3.json) for the climb use KP 600, KD 8 and CORR 0.9 as defaults. The trot is a demonstration with known state. Many other settings fall.

To rebuild the geometry install CadQuery 2.8.0, SciPy, ezdxf and Matplotlib in a separate Python environment.

```bash
cd hardware/mechanical/revision-N3/source
python assembly.py     # BReps and structure.json in build/N3
python collision.py    # collision hulls in simulation/revision-N3/template.xml
python drawings.py     # STEP, DXF, drawings and parts lists in build/N3/release, needs a display or xvfb-run
```

After a geometry change copy build/N3/structure.json and the release files to hardware/mechanical/revision-N3/, update the checksums and rerun the climb. No FreeCAD assembly exists for N3.

For reviewed budget changes edit the inputs, run `python tools/budget.py`, inspect the differences, then update budgets/ledger.csv and budgets/summary.json from build/. Rerun all affected checks and record the impact. Keep generated telemetry out of Git.
