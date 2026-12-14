"""Run from the repository root with the locked Python environment."""
from pathlib import Path
import csv, hashlib, json, os, re, subprocess, sys, zipfile
import numpy as np
import yaml
import mujoco

def require(condition, message):
    if not condition:
        raise SystemExit(message)

def run(*args):
    subprocess.run(args, check=True)

run(sys.executable,'tools/budget.py')
for line in Path('docs/originals.sha256').read_text().splitlines():
    digest, name = line.split('  ')
    require(hashlib.sha256(Path(name).read_bytes()).hexdigest()==digest, name+' changed')
require(Path('build/ledger.csv').read_bytes()==Path('budgets/ledger.csv').read_bytes(),'Stale ledger')
stats=json.loads(Path('build/summary.json').read_text())
baseline=json.loads(Path('budgets/summary.json').read_text())
require(stats.keys()==baseline.keys(),'Summary fields differ')
for k,v in stats.items():
    np.testing.assert_allclose(v,baseline[k],atol=1e-8,rtol=1e-8)
m=mujoco.MjModel.from_xml_path(str(Path('build/robot.xml').resolve()))
require(m.nu==12,'Unexpected actuator count')
np.testing.assert_allclose(m.body_mass.sum(),stats['mass_kg'],atol=1e-6)
with open('hardware/controller/placement.csv') as f:
    refs=['PCB_'+r['ref'] for r in csv.DictReader(f)]
with open('build/ledger.csv') as f:
    names=[r['name'] for r in csv.DictReader(f)]
require(len(refs)==len(set(refs))==425 and all(names.count(n)==1 for n in refs),'PCB coverage')
doc=yaml.safe_load(Path('docs/requirements.yaml').read_text())
require(doc['owner'] and doc['requirements'],'Missing ownership or requirements')
for key,row in doc['requirements'].items():
    require(re.fullmatch('[A-Z]{3}-[0-9]{2}',key) and len(row)==2 and all(row),key)
run(os.getenv('CC','cc'),'-std=c11','-Wall','-Wextra','-Werror','software/supervisor.c','software/test.c','-o','build/supervisor')
run('build/supervisor')
print('Budget, mass, archived assets, requirements and host supervisor passed.')
