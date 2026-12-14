"""Generate the installed ledger and rigid-body inertias in the standing frame."""
import csv,json
from pathlib import Path
import numpy as np
import xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
dst=root/'build'
dst.mkdir(exist_ok=True)
b=json.loads((root/'budgets/assumptions.json').read_text())
parts=json.loads((root/'hardware/mechanical/structure.json').read_text())
for p in parts:
    n=p['name']
    suffix=n.split('_')[-1]
    other='fasteners' if 'Bolt' in n else 'service' if suffix.startswith(('Hose','Feed','Jumper')) else 'misc'
    p['CHF']=b['installed_chf'].get('drive' if suffix in ('HFE','KFE','HAA') else n,b['fabrication_chf'].get(suffix,b['other_chf_per_part'][other]))
    p['category']='drives' if suffix in ('HFE','KFE','HAA') else 'battery' if n=='Battery' else 'structure and services'
def box(n,category,g,price,x,y,z,w,h,d):
    lengths=np.square(np.array([w,h,d])*1e-3)
    parts.append(dict(name=n,body='Chassis',source='budget envelope',category=category,kg=g/1000,CHF=price,
        center_mm=[x,y,z],inertia_kg_m2=np.diag((sum(lengths)-lengths)*g/12000).tolist()))
br=b['board']
w,h,t=map(br.get,['width_mm','depth_mm','thickness_mm'])
cu=br['layers']*br['foil_mm']*br['fill']
g=w*h*((t-cu)*br['laminate_g_cm3']+cu*br['copper_g_cm3'])/1000
box('E1G substrate and copper','E1G',g,br['bare_chf']+br['assembly_chf'],0,0,472+t/2,w,h,t)
for i,(n,*row) in enumerate(b['extras_g_chf_xyz_mm_size_mm']):
    box(n,'unplaced' if i else 'E1G',*row)
with (root/'hardware/controller/placement.csv').open() as f:
    for row in csv.DictReader(f):
        n=row['ref']
        package=row['package']
        est=b['package_g_chf'].get(package) or b['fallback_g_chf'][n[0]]
        x,y,r,s,h=map(float,[row[k] for k in ('left','top','right','bottom','z_est_mm')])
        box('PCB_'+n,'E1G',*est,(x+r)/2-119,88-(y+s)/2,473.6+h/2,r-x,s-y,h)
def aggregate(rows):
    mass=sum(p['kg'] for p in rows)
    c=sum(p['kg']*np.array(p['center_mm']) for p in rows)/mass
    I=np.zeros((3,3))
    for p in rows:
        d=(np.asarray(p['center_mm'])-c)*.001
        I+=np.array(p['inertia_kg_m2'])+p['kg']*((d@d)*np.eye(3)-np.outer(d,d))
    assert min(np.linalg.eigvalsh(I))>0
    return mass,c,I
tree=ET.parse(root/'simulation/template.xml')
tree.getroot().set('model','VacuPed L E1G')
links=[]
def update(parent,origin):
    for body in parent.findall('body'):
        n=body.get('name')
        a=origin+np.fromstring(body.get('pos','0 0 0'),sep=' ')
        m,c,I=aggregate([p for p in parts if p['body']==n])
        links.append(dict(body=n,kg=m,com_mm=c.tolist(),I=I.tolist()))
        body.find('inertial').attrib=dict(mass=str(m),pos=' '.join(map(str,c*.001-a)),
            fullinertia=' '.join(map(str,I[(0,1,2,0,0,1),(0,1,2,1,2,2)])))
        update(body,a)
update(tree.find('worldbody'),np.zeros(3))
tree.write(dst/'robot.xml')
mass,c,I=aggregate(parts)
assert abs(mass-sum(x['kg'] for x in links))<1e-8
assert len(set(p['name'] for p in parts))==len(parts)
assert sum(p['name'].startswith('PCB_') for p in parts)==425
assert sum(p['category']=='drives' for p in parts)==12
cost=sum(p['CHF'] for p in parts)
e=b['energy']
usable=e['Wh']*e['capacity']*(1-e['reserve'])
aux=e['aux_W']+e['loss_W']
power=e['drive_W']+e['vacuum_W']*e['duty']+aux
peak=e['max_drive_A']+(aux+e['vacuum_W'])/e['low_V']
stats=dict(mass_kg=mass,above_target_kg=mass-12,installed_CHF=cost,with_charger_CHF=cost+b['external_charger_chf'],com_mm=c.tolist(),I_kg_m2=I.tolist(),usable_Wh=usable,average_W=power,minutes=60*usable/power,pack_A=peak,drive_headroom_A=e['bms_A']-peak)
for name,data in [('parts',parts),('links',links),('summary',stats)]:
    (dst/(name+'.json')).write_text(json.dumps(data,indent=2)+'\n')
with (dst/'ledger.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow('name category body kg CHF x_mm y_mm z_mm basis'.split())
    for p in parts:
        writer.writerow([p['name'],p['category'],p['body'],round(p['kg'],7),p['CHF'],*np.round(p['center_mm'],3),p['source']])
print(json.dumps(stats,indent=1))
for group in sorted({p['category'] for p in parts}):
    rr=[p for p in parts if p['category']==group]
    print(group,round(sum(p['kg'] for p in rr),4),round(sum(p['CHF'] for p in rr),2))
