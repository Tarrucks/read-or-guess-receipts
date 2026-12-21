"""Recompute from outcome codes only. Python 3.10+ standard library."""
import csv, math, json
from collections import Counter
from pathlib import Path
base=Path(__file__).resolve().parents[1]
data=list(csv.DictReader((base/'results/outcomes.csv').open()))
assert len(data)==576 and len({(r['family'],r['variant']) for r in data})==576
readers=['assistant','tess','fixed','agreement','minus_fixed','minus_agreement','plus_fixed','plus_agreement','recentered']
def subset(label,rows=data):
 return [r for r in rows if r['variant']==label]
def summary(k,rows):
 c=Counter(r[k] for r in rows)
 n=len(rows)
 a=c['exact']+c['wrong']
 return dict(n=n,**{k:c[k] for k in ['exact','wrong','decline','empty','malformed','missing']},
             attempted=a,exact_all=c['exact']/n if n else None,coverage=a/n if n else None,
             exact_answered=c['exact']/a if a else None)
def comparison(old,new,rows):
 a=sum(r[new]=='exact' and r[old]!='exact' for r in rows)
 b=sum(r[new]!='exact' and r[old]=='exact' for r in rows)
 n=len(rows)
 return dict(n=n,gained=a,lost=b,change=(a-b)/n,extra_errors=sum(int(r[new]=='wrong')-int(r[old]=='wrong') for r in rows))
def main():
 stats={}
 for k in readers:
  assert set(r[k] for r in data)<={'exact','wrong','decline','empty','malformed','missing'}
  t={g:summary(k,subset(g)) for g in 'ABCDEF'}
  assert all(d['n']==96 for d in t.values())
  t['shown']=summary(k,[r for r in data if r['variant']!='F'])
  t['blank']=summary(k,[r for r in data if r['kind']=='blank'])
  t['mask']=summary(k,[r for r in data if r['kind']=='mask'])
  t['by_blur']={l:{g:summary(k,[r for r in subset(g) if r['sigma']==l]) for g in 'ABCDE'} for l in ['0','2','3.2']}
  t['by_novel_face']={l:{g:summary(k,[r for r in subset(g) if r['novel']==l]) for g in 'CE'} for l in '4567'}
  t['matched']={}
  for pair in ['AB','BC','BD','CE','AE']:
   s={r['family']:r[k] for r in subset(pair[0])}
   t['matched'][pair]=comparison('before','after',[{'before':s[r['family']],'after':r[k]} for r in subset(pair[1])])
  if k in ['assistant','tess']:
   t['copied_previous']=sum(int(r[k+'_previous']) for r in data)
   t['masked_width']={str(i):sum(int(r[k+'_whole_digits'])==i and r['kind']=='mask' for r in data) for i in range(1,4)}
  stats[k]=t
  print(k,'A through F and all visible, exact/wrong:',[(t[l]['exact'],t[l]['wrong']) for l in [*'ABCDEF','shown']])
 contrasts={g:comparison('fixed','agreement',subset(g)) for g in 'ABCDEF'}
 primary=contrasts['E'].copy()
 a,b=primary['gained'],primary['lost']
 primary['p']=min(1,2*sum(math.comb(a+b,i) for i in range(min(a,b)+1))/2**(a+b))
 primary['extra_control_errors']=contrasts['F']['extra_errors']
 primary['passes']=a>b and primary['p']<0.05 and primary['extra_errors']<=0 and primary['extra_control_errors']<=0
 print('Primary decision',primary)
 extra={}
 for group in ['shown',*'ABCDEF']:
  table=[r for r in data if r['variant']!='F'] if group=='shown' else subset(group)
  counts=Counter((r['fixed'],r['agreement']) for r in table)
  supports=Counter((int(r['n_reporting']),r['agreement']) for r in table)
  extra[group]={'fixed_to_five':{'_to_'.join(k):n for k,n in sorted(counts.items())},
    'reporting_positions':{f'{k[0]}_{k[1]}':n for k,n in sorted(supports.items())},
    'conflicts':sum(int(r['conflict']) for r in table),
    'stricter_exploratory':summary('two',[{'two':r['agreement'] if int(r['n_reporting'])>=2 else 'decline'} for r in table])}
 out=dict(primary=primary,contrasts=contrasts,readers=stats,diagnostics=extra)
 (base/'results/summary.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
