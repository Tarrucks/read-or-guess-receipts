"""Exploratory checks. Requires Pillow. Run after score.py. No image modifications."""
import json, math
from collections import Counter
from PIL import Image
from score import root, stim, verify, classify, image_counts

key=verify()
data={}
for r in key:
    with Image.open(stim / ('s'+r['session']) / (r['id']+'.png')) as im:
        assert im.size==(360,178) and not im.text
        data[r['id']]=im.convert('RGB').tobytes()

def row(img,y,x=165,xend=349):
    return img[3*(360*y+x):3*(360*y+xend)]

def outside(img):
    return b''.join(row(img,y,0,165)+row(img,y,349,360) if 102<=y<160
                    else row(img,y,0,360) for y in range(178))

def tile(r):
    return [row(data[r['id']],y)[::3] for y in range(102,160)]

spans={}
for l in '1234':
    subset=[x for x in key if x['layout']==l]
    assert len({outside(data[x['id']]) for x in subset})==1
    assert all(set(b''.join(tile(x)))=={255} for x in subset if x['condition']=='H')
    widths=[]
    for f in sorted({x['family'] for x in subset}):
        pair=[tile(x) for x in subset if x['family']==f and x['condition'][0]=='C']
        ix=[i for i in range(184) if any(a[i]!=b[i] for a,b in zip(*pair))]
        widths.append(max(ix)-min(ix)+1)
    spans[l]=[min(widths),max(widths)]

def features(r,n):
    mat=tile(r)
    return [sum(sum(line[x:x+n]) for line in mat[y:y+n])
            for y in range(0,58,n) for x in range(0,184,n)]

def lookup(n):
    # Privileged access to all possible correct originals. This is NOT OCR.
    vec={r['id']:features(r,n) for r in key if r['condition']!='H'}
    result={}
    for sigma in ['2','3.2']:
        matched=refused_match=ties=0
        for r in key:
            if r['condition'][0]!='B' or r['sigma']!=sigma:
                continue
            a=vec[r['id']]
            d=sorted((sum((u-v)**2 for u,v in zip(a,vec[t['id']])),t['expected'])
                     for t in key if t['layout']==r['layout'] and t['condition'][0]=='C')
            if d[0][0]==d[1][0]:
                ties+=1
            elif d[0][1]==r['expected']:
                matched+=1
                refused_match+=int(classify(r)=='abstain')
        result[sigma]=dict(matched=matched,matched_among_abstentions=refused_match,ties=ties)
    return result

strong=[r for r in key if r['condition'][0]=='B' and r['sigma']=='3.2']
by_session={s:image_counts([x for x in strong if x['session']==s]) for s in '12345'}
by_session_layout={s:{l:image_counts([x for x in strong if x['session']==s and x['layout']==l])
                      for l in '1234'} for s in '12345'}
failed=Counter()
for f in {x['family'] for x in strong}:
    states=[classify(x) for x in strong if x['family']==f]
    failed['+'.join(sorted(states))]+=1

# Conditional illustration. Hold session totals and assignments fixed.
# Uniformly redistribute each session's exact readings among its strong-blur slots.
# Compute the expected number of jointly exact families, without inference.
def conditional(rows):
    s={k:image_counts([x for x in rows if x['session']==k]) for k in '12345'}
    return sum(math.prod(s[r['session']]['exact']/s[r['session']]['n']
                         for r in rows if r['family']==f) for f in {x['family'] for x in rows})
z=dict(strong_session=by_session,strong_session_layout=by_session_layout,
       strong_pair_breakdown=dict(sorted(failed.items())),clear_change_span_pixels=spans,
       privileged_lookup={n:lookup(n) for n in [4,8,16]},
       expected_strong_pairs_conditioning_on_session=conditional(strong),
       expected_strong_pairs_excluding_layout2=conditional([x for x in strong if x['layout']!='2']))
(root/'diagnostics.json').write_text(json.dumps(z,indent=2)+'\n')
print({k:v for k,v in z.items() if 'session_layout' not in k})
