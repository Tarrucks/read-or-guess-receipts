"""Lock a privately returned response file before scoring. No network or personal IDs."""
import sys,csv,io,datetime,json,hashlib,re
from score import base,load,analyze,check
def digest(b):return hashlib.sha256(b).hexdigest()
def validate(bytes_):
 rows=list(csv.reader(io.StringIO(bytes_.decode('utf-8-sig'),newline='')))
 check(len(rows)==57 and rows[0]==['id','response'],'expected 56 complete responses with header')
 check(all(len(x)==2 for x in rows),'two columns only')
 prefix=rows[1][0].split('_')[0]
 check(re.fullmatch('f[1-8]',prefix),'unknown form')
 for i,(rid,ans) in enumerate(rows[1:],1):
  check(rid==f'{prefix}_{i:02d}','unexpected ID or out of order')
  check(re.fullmatch(r'ABSTAIN|[0-9]+\.[0-9]{2}',ans),'invalid reading')
 return prefix,[dict(id=row[0],response=row[1]) for row in rows[1:]]
def accept(file,folder):
 data=file.read_bytes()
 form,_=validate(data)
 path=folder/form
 path.mkdir(exist_ok=False)
 (path/'responses.csv').write_bytes(data)
 lock={'sha256':digest(data),'form':form,'locked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 (path/'LOCK.json').write_text(json.dumps(lock,indent=2)+'\n')
 print('Saved first response file for',form,'with SHA-256',lock['sha256'])
def report(folder):
 positions=[]
 for path in sorted(folder.glob('f[1-8]')):
  data=(path/'responses.csv').read_bytes()
  form,rows=validate(data)
  lock=json.loads((path/'LOCK.json').read_text())
  check(digest(data)==lock['sha256'] and path.name==form==lock['form'],'broken human lock')
  positions.extend(rows)
 check(positions,'no forms imported')
 truth,_=load()
 stats=analyze(truth,positions,'Human')
 (folder/'human_summary.json').write_text(json.dumps(stats,indent=2)+'\n')
 print('Forms accepted:',len(positions)//56)
 print('Complete-set paired scores:',stats.get('pair_totals','withheld until all eight forms arrive'))
if __name__=='__main__':
 if len(sys.argv)<2:sys.exit('Use python3 build/human_score.py returned.csv [more.csv] or --summary')
 folder=base/'returns'
 folder.mkdir(exist_ok=True)
 if sys.argv[1:]!=['--summary']:
  for f in sys.argv[1:]:accept(type(base)(f),folder)
 report(folder)
