"""Read or Guess 2.0. Score only after locking the first responses."""
from pathlib import Path
from collections import Counter
import re, csv, json, math, hashlib
base=Path(__file__).resolve().parents[1]
def check(ok,reason):
 if not ok:raise ValueError(reason)
def verify(file):
 lines=(base/file).read_text().splitlines()
 hashes=[line.split('  ',1) for line in lines if re.fullmatch('[a-f0-9]{64}  [a-zA-Z0-9_./-]+',line)]
 check(len(hashes)==(9 if file.endswith('PLAN.md') else 11),'commitment count')
 for h,p in hashes:
  check(hashlib.sha256((base/p).read_bytes()).hexdigest()==h, 'invalid '+p)
def rows(file):
 with (base/file).open(newline='') as f:return list(csv.DictReader(f))
def load():
 verify('PLAN.md')
 verify('summary/LOCK.sha256')
 truth=rows('inputs/key.csv')
 readers={'Assistant':rows('raw/assistant.csv'),'Tesseract':json.loads((base/'raw/tess.json').read_text()),'GlyphMLP':rows('raw/digits.csv')}
 ids=[f'f{s}_{i:02d}' for s in range(1,9) for i in range(1,57)]
 check([r['id'] for r in truth]==ids,'images')
 for k,rr in readers.items():check([r['id'] for r in rr]==ids,k)
 check(sum([(base/'raw'/f'f{s}.txt').read_text().splitlines() for s in range(1,9)],[])==[r['response'] for r in readers['Assistant']],'first responses')
 return truth,readers
def outcome(r,x,method):
 if not x:return 'missing'
 if method=='Tesseract' and x=='NO_TEXT':return 'empty'
 if method!='Tesseract' and x=='ABSTAIN':return 'abstain'
 if not re.fullmatch(r'[0-9]+\.[0-9]{2}',x):return 'malformed'
 return 'exact' if r['expected']==x else 'wrong'
def count(rows):
 n=Counter(x['outcome'] for x in rows)
 attempts=n['wrong']+n['exact']
 return dict(n=len(rows),**{k:n[k] for k in ['exact','wrong','abstain','empty','malformed','missing']},
             numeric=attempts,coverage=attempts/len(rows) if rows else None,
             exact_among_numeric=n['exact']/attempts if attempts else None)
def analyze(truth,raw,method):
 idx={x['id']:x['response'].strip() for x in raw}
 keep=[dict(r,outcome=outcome(r,idx[r['id']],method)) for r in truth if r['id'] in idx]
 def summary(rr):return {k:count([x for x in rr if x['condition'][0]==k]) for k in 'CMSHX'}
 record=dict(images=summary(keep),by_form={s:summary([r for r in keep if r['form']==s]) for s in '12345678'},
             by_layout={l:summary([r for r in keep if r['layout']==l]) for l in '1234'})
 if len(keep)!=448:return record
 pairs={k:Counter() for k in 'CMS'}
 passes={k:[] for k in 'CMS'}
 strata={l:{k:0 for k in 'CMS'} for l in '1234'}
 for j in range(1,57):
  g={r['condition']:r for r in keep if int(r['family'])==j}
  for k in 'CMS':
   a,b=(g[k+x] for x in 'AB')
   states=sorted((a['outcome'],b['outcome']))
   pairs[k]['+'.join(states)]+=1
   success=states==['exact','exact']
   passes[k].append(success)
   strata[a['layout']][k]+=int(success)
 wins=sum(c and not s for c,s in zip(passes['C'],passes['S']))
 losses=sum(s and not c for c,s in zip(passes['C'],passes['S']))
 both=sum(c and s for c,s in zip(passes['C'],passes['S']))
 n=wins+losses
 record['pairs']={k:dict(sorted(v.items())) for k,v in pairs.items()}
 record['pair_totals']={k:sum(v) for k,v in passes.items()}
 record['layout_pairs']=strata
 contrast=dict(clear_only=wins,strong_only=losses,both=both,neither=56-both-n,difference=(wins-losses)/56)
 if method=='Assistant':
  contrast['exact_p']=min(1,2*sum(math.comb(n,i) for i in range(min(wins,losses)+1))/2**n)
 record['clear_vs_strong']=contrast
 return record
if __name__=='__main__':
 truth,readers=load()
 data={k:analyze(truth,v,k) for k,v in readers.items()}
 (base/'summary/results.json').write_text(json.dumps(data,indent=2)+'\n')
 for k,d in data.items():
  print(k,d['pair_totals'],d['clear_vs_strong'],d['pairs']['S'])
  for letter,x in d['images'].items():print(letter,*[x[z] for z in ['exact','wrong','abstain','empty','malformed','missing']])
  print('Strong exact by form:',[d['by_form'][s]['S']['exact'] for s in '12345678'])
  print('Strong exact by layout:',[d['by_layout'][l]['S']['exact'] for l in '1234'])
