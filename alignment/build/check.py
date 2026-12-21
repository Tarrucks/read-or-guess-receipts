from pathlib import Path
from collections import Counter
import csv,json,sys,hashlib
from PIL import Image,ImageChops
import numpy as np
base=Path(__file__).resolve().parents[1]
def sh(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load():
 root=base/'inputs'
 key=list(csv.DictReader((root/'key.csv').open()))
 assert len(key)==len(set(x['sha256'] for x in key))==576
 assert [r['id'] for r in key]==[f'g{s}_{i:02}' for s in range(1,7) for i in range(1,97)]
 manifest=(root/'images.sha256').read_text().splitlines()
 for r,line in zip(key,manifest,strict=True):
  name='g'+r['form']+'/'+r['id']+'.png'
  assert line==sh(root/name)+'  '+name==r['sha256']+'  '+name
 return key
def get(r):
 im=Image.open(base/'inputs'/('g'+r['form'])/(r['id']+'.png'))
 assert im.mode=='RGB' and im.size==(360,178) and not im.text
 return np.asarray(im)
def check(key):
 assert len(set(r['expected'] for r in key if r['kind']=='visible'))==96
 assert Counter(r['kind'] for r in key)==dict(blank=48,mask=48,visible=480)
 assert len(set((r['orig'],r['novel'],r['dx'],r['sigma']) for r in key))==96
 for i in range(1,7):
  rows=[r for r in key if int(r['form'])==i]
  assert Counter(r['variant'] for r in rows)=={k:16 for k in 'ABCDEF'}
  assert len(set(r['family'] for r in rows))==96
 for f in range(1,97):
  variants={r['variant']:r for r in key if int(r['family'])==f}
  assert set(variants)==set('ABCDEF')
  assert len({r['expected'] for k,r in variants.items() if k!='F'})==1
  a,b,c,d,e,g=[get(variants[k]) for k in 'ABCDEF']
  def tile(im,x=0):return im[102:160,165+x:349+x]
  assert np.array_equal(tile(a),tile(b))
  assert not np.array_equal(tile(b),tile(c))
  dx=int(variants['E']['dx'])
  assert np.array_equal(tile(b),tile(d,dx)) and np.array_equal(tile(c),tile(e,dx))
  if variants['F']['kind']=='mask':
   black=(tile(g)==0).all(axis=2).all(axis=0)
   assert black.sum()==20
  else:assert (tile(g)==255).all()
  for im in [c,d,e,g]:
   assert np.array_equal(b[:102],im[:102]) and np.array_equal(b[:,0:162],im[:,0:162])
 print('All 96 matched families across 576 unique PNGs passed pixel and assignment checks.')
if __name__=='__main__':check(load())
