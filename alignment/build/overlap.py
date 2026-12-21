"""Compare input bytes for each real digit cell to synthetic glyph banks."""
from check import base,load,get
import json
import digits as d
from no_center import altered
def main():
 orig,y=d.synthetic()
 banks={'original':orig,'minus':altered('-.5,-1',orig),'plus':altered('.5,1',orig)}
 rows=[x for x in load() if x['variant']!='F']
 data={}
 for name,bank in banks.items():
  data[name]={}
  for scope,bankset in [('training',set(map(bytes,bank[:d.NTRAIN]))),('training_or_calibration',set(map(bytes,bank)))]:
   result={g:dict(digits=0,nominal=0,actual=0,any_window=0) for g in 'ABCDE'}
   for r in rows:
    image=get(r)[:,:,0]
    counts=result[r['variant']]
    for x in d.CENTERS:
     offsets={i for i in range(-2,3) if image[119:147,x+i-8:x+i+8].tobytes() in bankset}
     counts['digits']+=1
     counts['nominal']+=int(0 in offsets)
     counts['actual']+=int(int(r['shift']) in offsets)
     counts['any_window']+=int(bool(offsets))
   assert all(q['digits']==480 for q in result.values())
   data[name][scope]=result
 (base/'results/overlap.json').write_text(json.dumps(data,indent=2)+'\n')
 for name,m in data.items():print(name,m['training_or_calibration'],'same counts training only',m['training']==m['training_or_calibration'])
if __name__=='__main__':main()
