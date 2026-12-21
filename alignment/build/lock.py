from pathlib import Path
import csv,hashlib,json,datetime
fs=[Path('raw')/f'g{s}.txt' for s in range(1,7)]
lines=[p.read_text().splitlines() for p in fs]
assert list(map(len,lines))==[96]*6
ids=[f'g{s}_{i:02d}' for s in range(1,7) for i in range(1,97)]
for v in ['minus','plus','positions']:
 p=Path('raw')/(v+'.csv')
 assert [x['id'] for x in csv.DictReader(p.open())]==ids
 fs.append(p)
p=Path('raw/tess.json')
assert [x['id'] for x in json.load(p.open())]==ids
fs.append(p)
p=Path('raw/assistant.csv')
with p.open('x',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['id','response'])
 w.writerows(zip(ids,sum(lines,[])))
fs.append(p)
with Path('LOCK.sha256').open('x') as o:
 for p in fs:print(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p),file=o)
print('Frozen',datetime.datetime.now(datetime.timezone.utc).isoformat())