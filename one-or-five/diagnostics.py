"""Descriptive checks. Run score.py first. Reads public data only."""
from pathlib import Path
from collections import Counter, defaultdict
import csv
import json

here = Path(__file__).resolve().parent
non = {"EMPTY", "MALFORMED", "ABSTAIN"}
def load(name):
    with (here / name).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))

data = load('scored.csv')
groups = defaultdict(dict)
masks = []
for row in data:
    if row['kind'] in ('one','five'):
        key = (row['engine'],row['face'],int(row['pair']))
        assert row['kind'] not in groups[key]
        groups[key][row['kind']] = row
    elif row['kind'] == 'mask' and row['tesseract'] not in non:
        masks.append(row['tesseract'])
assert len(groups) == 1200 and all(set(group)=={'one','five'} for group in groups.values())
events = defaultdict(set)
patches = set()
ocr_both = 0
accepted = Counter()
other_same = Counter()
example = []
for (engine, face, pair), group in groups.items():
    one, five = group['one'], group['five']
    for r in (one, five):
        accepted[face+' / '+r['kind']] += int(r['joint'] not in non)
        if pair == 14:
            example.append({k:r[k] for k in ['id','engine','face','kind','truth','center','tesseract','joint']})
    name = engine+' / '+face
    events[name]
    if one['center'] == five['center'] and one['center'] not in non:
        if one['center'] == one['truth']:
            events[name].add(pair)
            if face=='Gill Sans':
                patches.add(five['patch'])
                ocr_both += int(all(r['tesseract']==r['truth'] for r in (one,five)))
        else:
            other_same[name] += 1

canvas, ft = [events[engine+' / Gill Sans'] for engine in ('Canvas','FreeType')]
gill5 = [r for r in data if r['kind']=='five' and r['face']=='Gill Sans']
assert len(gill5)==600
results = {
    'pairs_by_primary_event':{key:sorted(s) for key,s in events.items()},
    'same_other_amount_by_panel':dict(other_same),
    'gill_pairs_either_renderer':len(canvas|ft),
    'gill_pairs_both_renderers':len(canvas&ft),
    'gill_distinct_five_patches_in_events':len(patches),
    'gill_events_tesseract_both_exact':ocr_both,
    'joint_accepted_of_600_each':dict(accepted),
    'gill_five_center_target_prediction':dict(Counter(r['cell'] for r in gill5)),
    'gill_five_tesseract_correct':sum(r['tesseract']==r['truth'] for r in gill5),
    'tesseract_mask_numbers_by_integer_length':dict(Counter(len(v.split('.')[0]) for v in masks)),
    'example_pair_14':sorted(example,key=lambda row:int(row['id'])),
}
prior = here.parent / 'alignment' / 'stress' / 'predictions.csv'
if prior.exists():
    shifts = ['left2','left1','fixed','right1','right2']
    outcome, wrong, changes = Counter(),Counter(),Counter()
    for r in load(prior):
        if r['kind'] != 'visible':
            continue
        actual = r[shifts[2+int(r['shift'])]]
        if actual == 'ABSTAIN':
            outcome['declined'] += 1
        elif actual == r['truth']:
            outcome['exact'] += 1
        else:
            outcome['wrong'] += 1
            wrong[r['face']] += 1
            if r['face']=='Gill Sans':
                changes.update(a+' to '+b for a,b in zip(r['truth'],actual,strict=True) if a!=b)
    results['earlier_challenge_at_true_offset'] = dict(outcome=outcome,wrong_by_face=wrong,gill_substitutions=changes)
(here/'diagnostics.json').write_text(json.dumps(results,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in results.items() if k not in ('example_pair_14','pairs_by_primary_event')},indent=2))
