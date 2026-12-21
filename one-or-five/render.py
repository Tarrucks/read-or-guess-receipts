"""Render both engines and check the manipulation before any reading."""
from pathlib import Path
import os,hashlib,subprocess,tempfile,json,csv,itertools
from PIL import Image,ImageFont,ImageDraw,features
import numpy as np
H=Path(__file__).resolve().parent
src={'Gill Sans':(os.getenv('GILL_FILE','/System/Library/Fonts/Supplemental/GillSans.ttc'),0),
     'Avenir':(os.getenv('AVENIR_FILE','/System/Library/Fonts/Avenir.ttc'),11)}
fonts={(face,size):ImageFont.truetype(p,size,index=i) for face,(p,i) in src.items() for size in [23,25]}
def pixelhash(b):return hashlib.sha256(b).hexdigest()
rows=list(csv.DictReader((H/'pairs.csv').open()))
assert len(rows)==300 and len({r[k] for k in ('one','five') for r in rows})==600
cases=[]
for engine,face in itertools.product(['Canvas','FreeType'],src):
 for r in rows:
  pair,size,sigma,pos=int(r['pair']),int(r['size']),float(r['sigma']),int(r['position'])
  a,b=[r[k].replace('.','') for k in ['one','five']]
  assert len(a)==len(b)==5 and [(j+1,i,k) for j,(i,k) in enumerate(zip(a,b)) if i!=k]==[(pos,'1','5')]
  assert a.count('1')==b.count('5')==1 and '5' not in a and '1' not in b
  for k in ['one','five']:
   cases.append(dict(pair=pair,engine=engine,face=face,size=size,sigma=sigma,position=pos,kind=k,printed=r[k]))
  if (pair-1)%10==0 and sigma==0:
   cases.append(dict(pair=pair,engine=engine,face=face,size=size,sigma=0,position=pos,kind='mask',printed=r['one']))
cases.append(dict(pair=0,engine='blank',face='',size=0,sigma=0,position=0,kind='blank',printed=''))
assert len(cases)==2441
cases.sort(key=lambda r:pixelhash(('order-v1'+str(list(r.values()))).encode()))
with tempfile.TemporaryDirectory() as td:
 tmp=Path(td)
 (tmp/'spec').write_text(json.dumps(cases))
 with (tmp/'ft').open('wb') as f:
  for r in cases:
   a=Image.new('L',(192,58),255)
   if r['engine']=='FreeType':
    draw=ImageDraw.Draw(a)
    for j,ch in enumerate('$'+r['printed']):draw.text((48+20*j,38),ch,font=fonts[r['face'],r['size']],anchor='ms',fill=19)
   f.write(a.tobytes())
 subprocess.run(['node',str(H/'render.cjs'),str(tmp/'spec'),str(tmp/'ft'),str(tmp/'pix')],check=True)
 px=np.fromfile(tmp/'pix',dtype='uint8').reshape(len(cases),58,192)
m={(r['engine'],r['face'],r['pair'],r['kind']):a for r,a in zip(cases,px)}
for r,p in zip(cases,px):
 x=[68,88,108,148,168][r['position']-1]
 if r['kind']=='one':
  b=m[r['engine'],r['face'],r['pair'],'five']
  assert np.any(p!=b) and np.array_equal(p[:,:x-18],b[:,:x-18]) and np.array_equal(p[:,x+19:],b[:,x+19:])
 elif r['kind']=='mask':assert not p[:,x-10:x+10].any()
 elif r['kind']=='blank':assert (p==255).all()
 r.update(sha256=pixelhash(p.tobytes()),patch=pixelhash(p[17:45,x-8:x+8].tobytes()) if r['kind'] in ['one','five'] else '')
assert len({r['sha256'] for r in cases})==2441
for size in [23,25]:
 for eng in ['Canvas','FreeType']:
  assert all(not np.array_equal(m[eng,'Gill Sans',int(r['pair']),'one'],m[eng,'Avenir',int(r['pair']),'one']) for r in rows if int(r['size'])==size)
(H/'frames.bin').write_bytes(px.tobytes())
with (H/'labels.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['id',*cases[0]],lineterminator='\n')
 w.writeheader()
 for i,r in enumerate(cases,1): w.writerow(dict(id=i,**r))
print('Checked',len(cases),'different strips.',features.version_module('freetype2'),[x.getname() for x in fonts.values()])
