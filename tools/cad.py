"""Run with a FreeCAD Python interpreter after budget.py. Dimensions in mm."""
from pathlib import Path
import os,sys,json,csv,re
import FreeCAD as App,Part,Mesh
import numpy as np
from collections import defaultdict
root=Path(__file__).resolve().parents[1]
src=root/'hardware/mechanical'
pcb=root/'hardware/controller'
out=root/'build'
rows=json.loads((out/'parts.json').read_text())
proxy='--proxy' in sys.argv
name='VacuPed-Envelope' if proxy else 'VacuPed-L'
V=App.Vector
if not proxy:
    step=Part.read(str(next((root/'third_party/maxon').glob('*.stp'))))
    assert step.isValid() and len(step.Solids)==4
    reference=App.openDocument(str(src/'Robot-L-Review.FCStd'))
doc=App.newDocument('VacuPed')
def field(obj,k,v):
    if k not in obj.PropertiesList:
        obj.addProperty('App::PropertyFloat' if isinstance(v,float) else 'App::PropertyString',k,'Engineering')
    setattr(obj,k,v)
def assign(obj,r):
    for k,v in [('MassKg',float(r['kg'])),('CostCHF',float(r['CHF'])),('RigidBody',r['body']),('MassSource',r['source']),('CenterMM',json.dumps(r['center_mm'])),('InertiaKgM2',json.dumps(r['inertia_kg_m2']))]:
        field(obj,k,v)
def shape(n,s):
    obj=doc.addObject('Part::Feature',n)
    if s is not None:
        assert not s.isNull(),n
        obj.Shape=s
    return obj
for r in rows:
    if r['category'] in ['E1G','unplaced']:continue
    n=r['name'];p=src/'parts'/(n+'.brep')
    if r['category']=='drives':
        if proxy:
            axis=V(1,0,0) if n.endswith('HAA') else V(0,1,0)
            s=Part.makeCylinder(35,68,V(*r['center_mm'])-axis*34,axis)
        else:
            # The archival FreeCAD assembly preserves handed transforms and solids.
            s=reference.getObject(n).Shape.copy()
            assert abs(abs(s.Volume/step.Volume)-1)<.001,n
    elif p.exists():s=Part.read(str(p))
    else:
        assert n in ('RemainingReserve','LEDAllowance'),n
        s=None
    obj=shape(n,s)
    assign(obj,r)
    field(obj,'MaterialBasis',r['material'])
board=Part.makeBox(238,176,1.6,V(-119,-88,472))
for x in (-114,25,114):
    for y in (-83,83):board=board.cut(Part.makeCylinder(1.6,4,V(x,y,471)))
bd=shape('ControllerE1G',board)
grp=doc.addObject('App::DocumentObjectGroup','E1G')
grp.addObject(bd)
# Keep per-reference costs and mass separate from display meshes to avoid double counting.
ledger=doc.addObject('App::DocumentObjectGroup','Ledger')
for r in rows:
    if r['category'] not in ('E1G','unplaced'):continue
    if r['name'].startswith('E1G substrate'):obj=bd
    else:
        obj=doc.addObject('App::FeaturePython','Item')
        obj.Label=r['name']
        ledger.addObject(obj)
    assign(obj,r)
groups=defaultdict(list)
used=defaultdict(set)
for a in csv.DictReader(open(pcb/'placement.csv')):
    for line in (pcb/'models'/(a['ref']+'.wrl')).read_text().splitlines()[2:]:
        c,pts,ids=re.search(r'diffuseColor (.*?) specular.*?point \[(.*?)\].*?coordIndex \[(.*?)\]',line).groups()
        v=np.fromstring(pts.replace(',',' '),sep=' ').reshape(-1,3)*2.54+[float(a['x'])-119,88-float(a['y']),473.6]
        faces=[list(map(int,t.split()[:-1])) for t in ids.split(',')]
        vv=[tuple(x) for x in v]
        i=0
        while i<len(faces):
            size=len(faces[i])+2
            chunk=faces[i:i+size];i+=size
            points={vv[p] for f in chunk for p in f}
            layer=0
            while used[c,layer]&points:layer+=1
            used[c,layer].update(points)
            for f in chunk:
                for j in range(1,len(f)-1):groups[c,layer].append((vv[f[0]],vv[f[j]],vv[f[j+1]]))
for (color,layer),tris in groups.items():
    a=doc.addObject('Mesh::Feature','Display')
    a.Mesh=Mesh.Mesh(tris)
    assert a.Mesh.isSolid() and not a.Mesh.hasNonUniformOrientedFacets()
    field(a,'RGB',color)
    grp.addObject(a)
doc.recompute()
assert len([a for a in doc.Objects if hasattr(a,'MassKg')])==len(rows)
assert abs(sum(getattr(a,'MassKg',0) for a in doc.Objects)-json.loads((out/'summary.json').read_text())['mass_kg'])<1e-7
doc.saveAs(str(out/(name+'.FCStd')))
print(name,'saved',flush=True)
