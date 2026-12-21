"""Standard-library replay of public open challenge predictions."""
from pathlib import Path
from collections import Counter
import csv, json, re
here=Path(__file__).resolve().parent
r=list(csv.DictReader((here/'predictions.csv').open()))
amounts=(here/'amounts.txt').read_text().splitlines()
assert len(r)==2089 and len(amounts)==len(set(amounts))==2088
assert Counter(x['kind'] for x in r)=={'visible':1728,'mask':360,'blank':1}
cols=['left2','left1','fixed','right1','right2']
rules=['fixed','one','two','decimal']
for i,x in enumerate(r):
 assert int(x['item'])==i+1
 assert x['truth']==(amounts[i] if x['kind']=='visible' else 'ABSTAIN')
 nums=[x[c] for c in cols if x[c]!='ABSTAIN']
 assert all(re.fullmatch(r'[0-9]{3}\.[0-9]{2}',n) for n in nums)
 assert x['one']==(nums[0] if len(set(nums))==1 else 'ABSTAIN')
 assert x['two']==(nums[0] if len(set(nums))==1 and len(nums)>=2 else 'ABSTAIN')
 assert -2<=int(x['estimated_shift'])<=2
 assert x['decimal']==x[cols[2+int(x['estimated_shift'])]]
def state(x,k):
 if x[k]=='ABSTAIN':return 'decline'
 if x['kind']!='visible':return 'unsupported'
 return 'exact' if x[k]==x['truth'] else 'wrong'
def stats(rows):
 out={}
 for k in rules:
  s=Counter(state(x,k) for x in rows)
  a=len(rows)-s['decline']
  out[k]=dict(n=len(rows),attempts=a,exact=s['exact'],wrong=s['wrong'],decline=s['decline'],unsupported=s['unsupported'])
 return out
v=[x for x in r if x['kind']=='visible']
groups={'trained':['Arial','Georgia','Courier New','Verdana'],'other':['Helvetica Neue','Times New Roman','Menlo','Trebuchet MS'],'additional':['Avenir','Baskerville','Gill Sans','Palatino']}
panels={'visible':v,'mask':[x for x in r if x['kind']=='mask'],'blank':[x for x in r if x['kind']=='blank']}
for k,faces in groups.items():
 panels[k]=[x for x in v if x['face'] in faces]
 assert len(panels[k])==576
 for f in faces:panels[f]=[x for x in v if x['face']==f]
for var,vals in [('size',['24','22']),('sigma',['0','2','3.2']),('shift',['-2','0','2'])]:
 for s in vals:panels[var+'_'+s]=[x for x in v if x[var]==s]
out={name:stats(rows) for name,rows in panels.items()}
out['diagnostics']=dict(exact_lost=sum(state(x,'one')=='exact' and x['two']=='ABSTAIN' for x in v),
 wrong_rejected=sum(state(x,'one')=='wrong' and x['two']=='ABSTAIN' for x in v),
 two_wrong_items=[int(x['item']) for x in v if state(x,'two')=='wrong'],
 offset_recovered=sum(int(x['estimated_shift'])==int(x['shift']) for x in v),
 unique_visible=len({x['pixel_sha256'] for x in v}),unique_mask=len({x['pixel_sha256'] for x in panels['mask']}))
(here/'summary.json').write_text(json.dumps(out,indent=2)+'\n')
for k in ['visible','mask','blank','trained','other','additional','size_24','size_22','shift_-2','shift_0','shift_2']:
 print(k,'exact/errors by fixed, one, two, decimal',[(a['exact'],a['wrong']+a['unsupported']) for a in out[k].values()])
print(out['diagnostics'])
