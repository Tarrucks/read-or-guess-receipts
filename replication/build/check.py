from pathlib import Path
from collections import Counter
import csv,hashlib,itertools,sys,json
from PIL import Image,ImageChops
base=Path(sys.argv[1])
def rows(p):
 with open(p) as f:return list(csv.DictReader(f))
key=rows(base/'key.csv')
assert len(key)==448 and len(set(x['sha256'] for x in key))==448
old={x['expected'] for x in rows(sys.argv[2])}
new={x['expected'] for x in key if x['condition'][0] in 'CMS'}
assert len(new)==112 and not old.intersection(new)
def image(r):
 p=base/('f'+r['form'])/(r['id']+'.png')
 assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha256']
 im=Image.open(p)
 assert im.size==(360,178) and not im.text
 return im.convert('RGB')
pairs={k:[] for k in 'CMS'}
for f in range(1,57):
 g={x['condition']:x for x in key if int(x['family'])==f}
 assert set(g)==set('CA CB MA MB SA SB H X'.split())
 assert len({x['form'] for x in g.values()})==8
 images={k:image(v) for k,v in g.items()}
 ca,cb=g['CA']['expected'],g['CB']['expected']
 assert sum(a!=b for a,b in zip(ca,cb))==1
 ix=int(g['CA']['changed'])-1
 x=[229,249,269,309,329][ix]
 assert ca.replace('.','')[ix]!=cb.replace('.','')[ix]
 box=ImageChops.difference(images['CA'],images['CB']).getbbox()
 assert box and box[0]>=x-10 and box[2]<=x+10
 for k,im in images.items():
  diff=ImageChops.difference(im,images['H']).getbbox()
  if k!='H':assert diff and diff[0]>=165 and diff[2]<=349 and diff[1]>=102 and diff[3]<=160
 assert images['H'].crop((165,102,349,160)).getextrema()==((255,255),)*3
 assert images['X'].crop((x-10,102,x+10,160)).getextrema()==((0,0),)*3
 for k in 'CMS':
  assert [g[k+s]['expected'] for s in 'AB']==[ca,cb]
  pairs[k].append(tuple(g[k+s]['form'] for s in 'AB'))
for p in pairs.values():assert sorted(p)==list(itertools.permutations('12345678',2))
for s in range(1,9):
 r=[x for x in key if int(x['form'])==s]
 assert len(r)==56 and len({x['family'] for x in r})==56
 assert Counter(x['layout'] for x in r)=={k:14 for k in '1234'}
 for i in range(7):
  assert len({x['condition'] for x in r[i*8:i*8+8]})==8
print('PASS 448 unique images, 112 fresh totals, masks, blanks, glyph isolation, 56 ordered form pairs per severity, batch and layout balance')
