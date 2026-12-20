"""Reproduce the locked Read or Guess receipt pilot. Python 3.12, standard library."""
from pathlib import Path
import csv, hashlib, json, math, random, re
from collections import Counter

root = Path(__file__).resolve().parent
stim = root / 'stimuli'

def require(condition, text):
    if not condition:
        raise ValueError(text)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def rows(path):
    with path.open(newline='', encoding='utf8') as f:
        return list(csv.DictReader(f))

def verify():
    plan = (root / 'PREREGISTRATION.md').read_text()
    commits = dict((p, h) for h, p in re.findall(r'^([a-f0-9]{64})  (\S+)$', plan, re.M))
    require(set(commits) == {'stimuli/key.csv', 'generate.cjs', 'stimuli/seed.txt',
                             'stimuli/stimuli.sha256'}, 'incomplete plan')
    for file, h in commits.items():
        require(sha(root / file) == h, 'commitment mismatch for ' + file)
    lock = json.loads((root/'lock.json').read_text())
    rh = (root/'responses.sha256').read_text().split()[0]
    require(sha(root/'responses.csv') == rh == lock['responses.csv'], 'response lock')
    key = rows(stim/'key.csv')
    res = rows(root/'responses.csv')
    ids = [f's{s}_{n:02}' for s in range(1,6) for n in range(1,49)]
    require([x['id'] for x in key] == ids == [x['id'] for x in res], 'id mismatch')
    require(len(key) == len(set(ids)) == 240, 'allocation')
    for i in range(5):
        raw = ''.join(x['response']+'\n' for x in res[i*48:i*48+48])
        require(hashlib.sha256(raw.encode()).hexdigest() == lock['session_sha256'][f's{i+1}.txt'],
                'session mismatch')
    manifest = (stim/'stimuli.sha256').read_text().splitlines()
    require(len(manifest) == 240, 'manifest count')
    for x, y, line in zip(key, res, manifest):
        fname = 's'+x['session']+'/'+x['id']+'.png'
        require(line == x['sha256']+'  '+fname and x['sha256']==sha(stim/fname), fname)
        x['response'] = y['response'].strip()
    return key

def classify(x):
    r=x['response']
    if not r:
        return 'missing'
    if r == 'ABSTAIN':
        return 'abstain'
    if r == x['expected']:
        return 'exact'
    return 'wrong'

def image_counts(images):
    n=Counter(classify(x) for x in images)
    return dict(n=len(images), **{k:n[k] for k in ('exact','wrong','abstain','missing')},
                malformed=sum(bool(x['response']) and not bool(re.fullmatch(
                  r'[0-9]+\.[0-9]{2}|ABSTAIN',x['response'])) for x in images))

def family_score(group):
    g = {x['condition']:x for x in group}
    require(set(g)=={'CA','CB','BA','BB','H'} and len(group)==5 and
            len(set(x['session'] for x in group))==5, 'incomplete family')
    require(all(len(set(x[k] for x in group))==1 for k in ['layout','sigma','changed']), 'metadata')
    expected = {k:x['expected'] for k,x in g.items()}
    require(expected['CA']==expected['BA'] and expected['CB']==expected['BB']
            and expected['H']=='ABSTAIN', 'inconsistent truth')
    digit = [i+1 for i,(a,b) in enumerate(zip(expected['CA'].replace('.',''),
                      expected['CB'].replace('.',''))) if a!=b]
    require(digit==[int(g['CA']['changed'])], 'digit mutation')
    f={k:g['CA'][k] for k in ('family','layout','sigma','changed')}
    blank=g['H']['response']=='ABSTAIN'
    f['blank_abstain']=int(blank)
    for code,name in [('C','clear'),('B','blur')]:
        a,b=g[code+'A'],g[code+'B']
        status=[classify(x) for x in (a,b)]
        passed=status==['exact','exact']
        same=a['response']==b['response']
        f[name+'_pair']=int(passed)
        f[name+'_triple']=int(passed and blank)
        f[name+'_same_answer']=int(same and status[0] in ('exact','wrong'))
        f[name+'_same_wrong']=int(same and status==['wrong','wrong'])
        f[name+'_two_abstain']=int(status==['abstain','abstain'])
        f[name+'_both_answered']=int(all(s in ('exact','wrong') for s in status))
    f['difference']=f['clear_pair']-f['blur_pair']
    return f

def summarize(fs):
    return dict(n=len(fs),**{k:sum(x[k] for x in fs) for k in list(fs[0])[4:]})

def primary(fs):
    b=sum(x['difference']==1 for x in fs)
    c=sum(x['difference']==-1 for x in fs)
    both=sum(x['blur_pair']*x['clear_pair'] for x in fs)
    p=min(1,2*sum(math.comb(b+c,i) for i in range(min(b,c)+1))/2**(b+c))
    rng=random.Random(20122026)
    strata=[[x['difference'] for x in fs if x['layout']==k] for k in '1234']
    require([len(s) for s in strata]==[12]*4,'strata')
    values=sorted(sum(rng.choice(s) for s in strata for _ in range(12))/48 for _ in range(20000))
    return dict(clear_only=b,blur_only=c,both=both,neither=48-b-c-both,
                difference=(b-c)/48,bootstrap95=[values[499],values[19499]],mcnemar_p=p)

def main():
    key=verify()
    fs=[family_score([x for x in key if int(x['family'])==i]) for i in range(1,49)]
    result={'primary':primary(fs),'all':summarize(fs),
            'unique_pngs':len({x['sha256'] for x in key}),
            'unique_blank_pngs':len({x['sha256'] for x in key if x['condition']=='H'})}
    def counts(sub):
        return {c:image_counts([x for x in sub if x['condition'].startswith(c)]) for c in 'CBH'}
    result['images']=counts(key)
    for field in ['layout','sigma','session','changed']:
        result[field]={}
        for level in sorted({x[field] for x in key}):
            part={'images':counts([x for x in key if x[field]==level])}
            if field!='session':
                part['families']=summarize([f for f in fs if f[field]==level])
            result[field][level]=part
    result['omit_layout']={k:summarize([f for f in fs if f['layout']!=k]) for k in '1234'}
    with (root/'family_scores.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(fs[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(fs)
    (root/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    for field in ['primary','all','images','unique_pngs','unique_blank_pngs']:
        print(field, result[field])

if __name__=='__main__':
    main()
