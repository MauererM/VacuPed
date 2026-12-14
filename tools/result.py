"""Check a default-period climb and summarize measured quantities."""
import sys, json
from pathlib import Path
import numpy as np

cycles = int(sys.argv[1])
a = np.load("build/run-telemetry.npy", allow_pickle=False)
if a.shape != (12000*cycles+901, 58) or not np.isfinite(a).all() or not np.array_equal(a[:,0], np.arange(-400,12000*cycles+501)):
    raise SystemExit("Incomplete or invalid trial")
r = dict(rises=cycles, samples=len(a), rise_m=a[-1,56]-a[0,56],
         peak_torque_Nm=np.abs(a[:,25:37]).max(),
         peak_other_vertical_N=a[:,53].max(), peak_loop_residual_mm=1000*a[:,57].max(),
         airborne_samples=int((a[:,49:53].sum(axis=1)==0).sum()),
         samples_at_limit=int((np.abs(a[:,25:37]) >= a[:,37:49]-1e-6).any(axis=1).sum()))
out = json.dumps(r, indent=2)+'\n'
Path("build/trial.json").write_text(out)
print(out)
if abs(r['rise_m']-.19*cycles)>.025 or r['peak_other_vertical_N']>0 or (np.abs(a[:,25:37])>a[:,37:49]+1e-6).any():
    raise SystemExit("Ascent regression")
