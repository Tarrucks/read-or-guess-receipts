"""Replay blinded scoring and publish only outcomes, without transcribed values."""
import math,hashlib,re,csv,json,sys
from pathlib import Path
from collections import Counter
from check import load,check,base
def verify(path,count):
 lines=re.findall(r'^([0-9a-f]{64})  ([A-Za-z0-9./_-]+)$',(base/path).read_text(),re.M)
 if len(lines)!=count:raise ValueError('bad commitment set')
 for h,p in lines:
  if hashlib.sha256((base/p).read_bytes()).hexdigest()!=h:raise ValueError(p)
def read(p):return list(csv.DictReader((base/p).open()))
def status(y,v,ocr=False):
 if not v:return 'missing'
 if not ocr and v=='ABSTAIN':return 'decline'
 if ocr and v=='NO_TEXT':return 'empty'
 if not re.fullmatch(r'[0-9]+\.[0-9]{2}',v):return 'malformed'
 return 'exact' if v==y else 'wrong'
def main():
 verify('PLAN.md',10);verify('LOCK.sha256',11)
 key=load()
 check(key)
 inputs={k:read('raw/'+k+'.csv') for k in ('positions','minus','plus','assistant')}
 inputs['tess']=json.loads((base/'raw/tess.json').read_text())
 ids=[r['id'] for r in key]
 for reader,rs in inputs.items():
  if [x['id'] for x in rs]!=ids:raise ValueError(reader)
 assert [r['response'] for r in inputs['assistant']]==sum([(base/f'raw/g{i}.txt').read_text().splitlines() for i in range(1,7)],[])
 rows=[]
 for i,x in enumerate(key):
  row={k:x[k] for k in ['family','form','variant','orig','novel','sigma','dx','kind']}
  y=x['expected']
  for name in ('positions','minus','plus'):
   z=inputs[name][i]
   choices={z[k] for k in ['left2','left1','fixed','right1','right2']}-{'ABSTAIN'}
   if (next(iter(choices)) if len(choices)==1 else 'ABSTAIN')!=z['agreement']:raise ValueError('agreement')
   for k in ('fixed','agreement'):
    row[('' if name=='positions' else name+'_')+k]=status(y,z[k])
   if name=='positions':
    row['conflict']=int(len(choices)>1)
    row['n_reporting']=sum(z[k]!='ABSTAIN' for k in ['left2','left1','fixed','right1','right2'])
    window={-2:'left2',2:'right2',0:'fixed'}[int(x['shift'])]
    row['recentered']=status(y,z[window])
  for k in ['tess','assistant']:
   v=inputs[k][i]['response'].strip()
   if k=='tess':
    s=inputs[k][i]['raw'].strip()
    m=re.fullmatch(r'\$?([0-9]+\.[0-9]{2})',s)
    assert (m[1] if m else 'MALFORMED' if s else 'NO_TEXT')==v
   row[k]=status(y,v,k=='tess')
   row[k+'_whole_digits']=len(v.split('.')[0]) if row[k] in ['wrong','exact'] else 0
   row[k+'_previous']=int(x['variant']!='A' and v==x['decoy'])
  rows.append(row)
 with (base/'results/outcomes.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
  w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
