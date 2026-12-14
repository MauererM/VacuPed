"""Scan the Git index, including archived FreeCAD XML. Human review still required."""
import subprocess as sp
import re, io, zipfile
from pathlib import Path

def git(*a):
    return sp.check_output(['git',*a])

blocked=re.compile(rb'(?i)(?:/ho' + rb'me/[^/ ]+/|[A-Z]:\\Use' + rb'rs\\|gh[pousr]_[a-z0-9]{30,}|github_pat_[a-z0-9_]{30,}|AKIA[A-Z0-9]{16}|-----BE' + rb'GIN [^\n]*PRIVATE KEY-----|\bconfiden' + rb'tial\b|\bonboard' + rb'ing\b|[\w.+-]+@[\w.-]+\.[a-z]{2,}\b)')
allowed=set('md yml yaml txt lock toml json csv py sh c h xml npz brep kicad_sch kicad_pro kicad_mod kicad_sym kicad_pcb wrl sha256'.split())
originals={line.split('  ')[1] for line in git('show',':docs/originals.sha256').decode().splitlines()}
errors=[]
files=git('ls-files','-s','-z').decode().strip('\0').split('\0')
pipe=sp.Popen(['git','cat-file','--batch'],stdin=sp.PIPE,stdout=sp.PIPE)
for entry in files:
    meta,name=entry.split('\t',1)
    mode,oid,stage=meta.split()
    p=Path(name)
    if mode not in ['100644','100755'] or stage!='0' or (p.suffix[1:] not in allowed and name not in originals and p.name not in ['.gitignore','sym-lib-table','fp-lib-table']):
        errors.append(name+' unexpected file')
    pipe.stdin.write(oid.encode()+b'\n')
    pipe.stdin.flush()
    size=int(pipe.stdout.readline().split()[-1])
    data=pipe.stdout.read(size)
    pipe.stdout.read(1)
    if size>95_000_000:
        errors.append(name+' oversized')
    if name.startswith('LICENSES/'):
        continue
    if p.suffix=='.FCStd':
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            data=b'\n'.join(z.read(n) for n in z.namelist() if n.endswith('.xml'))
    if blocked.search(data):
        errors.append(name+' review content')
pipe.stdin.close()
if pipe.wait() or errors:
    raise SystemExit('\n'.join(errors) or 'Git failed')
print(len(files),'index entries screened')
