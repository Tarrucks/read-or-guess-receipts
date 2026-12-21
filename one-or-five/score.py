"""Replay the fixed paired test using the Python 3.10+ standard library."""
from pathlib import Path
import csv, json, hashlib, re, sys
from collections import Counter,defaultdict
h=Path(__file__).resolve().parent
def read(p):return list(csv.DictReader((h/p).open()))
def verify():
 for name,count in [('PLAN.md',9),('LOCK.sha256',2)]:
  rec=re.findall('^([a-f0-9]{64})  ([A-Za-z0-9_./-]+)$',(h/name).read_text(),re.M)
  if len(rec)!=count:raise ValueError(name)
  for expected,path in rec:
   if path=='frames.bin' and not (h/path).exists():continue
   if hashlib.sha256((h/path).read_bytes()).hexdigest()!=expected:raise ValueError(path)
verify()
rows=read('labels.csv')
network=read('network.csv')
ocr=json.loads((h/'ocr.json').read_text())
assert len(rows)==len(network)==len(ocr)==2441
assert Counter(r['kind'] for r in rows)==dict(one=1200,five=1200,mask=40,blank=1)
methods=['center','two','tesseract','joint']
non={'ABSTAIN','EMPTY','MALFORMED'}
for i,(r,m,o) in enumerate(zip(rows,network,ocr),1):
 assert i==int(r['id'])==int(m['id'])==o['id']
 values=[m[k] for k in ('left2','left1','center','right1','right2') if m[k]!='ABSTAIN']
 assert all(re.fullmatch(r'[0-9]{3}\.[0-9]{2}',x) for x in values)
 digits=m['accepted_digits']
 assert re.fullmatch(r'[0-9?]{5}',digits) and m['center']==('ABSTAIN' if '?' in digits else digits[:3]+'.'+digits[3:])
 raw=o['raw'].strip()
 z=re.fullmatch(r'\$?([0-9]+\.[0-9]{2})',raw)
 r['tesseract']=z[1] if z else ('MALFORMED' if raw else 'EMPTY')
 r['center']=m['center']
 r['two']=values[0] if len(values)>=2 and len(set(values))==1 else 'ABSTAIN'
 r['joint']=r['center'] if r['center']==r['tesseract'] else 'ABSTAIN'
 r['cell']=digits[int(r['position'])-1] if r['kind'] in ['one','five'] else ''
 r['truth']=r.pop('printed') if r['cell'] else 'NO_TOTAL'
 r.pop('printed',None)
def state(r,k):
 x=r[k]
 if x in non:return x.lower()
 if r['truth']=='NO_TOTAL':return 'unsupported'
 return 'exact' if x==r['truth'] else 'wrong'
def counts(arr,k):
 n=Counter(state(r,k) for r in arr)
 assert sum(n.values())==len(arr)
 a=n['exact']+n['wrong']+n['unsupported']
 t=dict(n=len(arr),attempts=a,**{s:n[s] for s in ('exact','wrong','abstain','empty','malformed','unsupported')})
 t['exact_per_answer']=n['exact']/a if a and arr[0]['truth']!='NO_TOTAL' else None
 t['exact_per_input']=n['exact']/len(arr) if arr[0]['truth']!='NO_TOTAL' else None
 return t
def summary(rr):
 matched=defaultdict(dict)
 for r in rr:matched[r['engine'],r['face'],r['pair']][r['kind']]=r
 assert all(set(x)=={'one','five'} for x in matched.values()) and len(matched)*2==len(rr)
 out={'unique_target_patches':len({r['patch'] for r in rr}),'pair_count':len(matched),
      'cell_both_one':sum(x['one']['cell']==x['five']['cell']=='1' for x in matched.values())}
 for k in methods:
  q=Counter()
  for x in matched.values():
   u,v=x['one'],x['five']
   if u[k] in non or v[k] in non:q['incomplete']+=1
   elif u[k]==v[k]:
    q['same']+=1
    if u[k]==u['truth']:q['collision']+=1
   else:
    q['different']+=1
    if u[k]==u['truth'] and v[k]==v['truth']:q['both_exact']+=1
  t=counts(rr,k)
  t.update({s:q[s] for s in ['collision','both_exact','incomplete','same','different']})
  assert t['same']+t['different']+t['incomplete']==len(matched)
  out[k]=t
 return out
visible=[r for r in rows if r['cell']]
out={'overall':summary(visible),'controls':{},'panels':{},'primary':{}}
for kind in ('mask','blank'):
 out['controls'][kind]={k:counts([r for r in rows if r['kind']==kind],k) for k in methods}
for engine in ['Canvas','FreeType']:
 panels={}
 events={}
 for face in ['Gill Sans','Avenir']:
  rr=[r for r in visible if r['engine']==engine and r['face']==face]
  assert len(rr)==600
  t=summary(rr)
  t['cells']={sz+'_'+s:summary([r for r in rr if r['size']==sz and float(r['sigma'])==float(s)]) for sz in ('23','25') for s in ('0','1.4','2.6')}
  t['positions']={pos:summary([r for r in rr if r['position']==pos]) for pos in '12345'}
  t['strips_by_digit']={s:{k:counts([r for r in rr if r['kind']==s],k) for k in methods} for s in ('one','five')}
  panels[face]=t
  a={r['pair']:r for r in rr if r['kind']=='one'}
  events[face]={r['pair'] for r in rr if r['kind']=='five' and r['center']==a[r['pair']]['center']==a[r['pair']]['truth']}
  assert len(events[face])==t['center']['collision']
 g,b=events['Gill Sans'],events['Avenir']
 out['panels'][engine]=panels
 cells=sum(x['center']['collision']>0 for x in panels['Gill Sans']['cells'].values())
 out['primary'][engine]=dict(gill_only=len(g-b),avenir_only=len(b-g),both=len(b&g),neither=300-len(g|b),gill_cells=cells,passed=len(g)>len(b) and cells>=2)
out['decision']=all(s['passed'] for s in out['primary'].values())
with (h/'scored.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
 w.writeheader();w.writerows(rows)
(h/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
print('Primary:',out['primary'],'decision:',out['decision'])
print('All strips:',out['overall'])
for eng,panels in out['panels'].items():
 for face,t in panels.items():
  print(eng,face,'exact, wrong, collisions, both exact by center / two / Tesseract / joint',[(t[k]['exact'],t[k]['wrong'],t[k]['collision'],t[k]['both_exact']) for k in methods], 'target both 1',t['cell_both_one'],'distinct',t['unique_target_patches'])
