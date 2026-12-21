"""Same frozen network on all images. This file never opens the study key."""
from digits import CENTERS,train,classify,Image,np
from pathlib import Path
import csv,sys
def evaluate(root,out):
 model=train()
 data=[]
 for s in range(1,7):
  for p in range(1,97):
   name=f'g{s}_{p:02}'
   with Image.open(root/f'g{s}'/(name+'.png')) as im:a=np.asarray(im)[:,:,0]
   patches=np.stack([a[119:147,x-8+k:x+8+k] for k in [-2,-1,0,1,2] for x in CENTERS])
   v,c,ok=classify(patches,model)
   def value(i):
    part=slice(i*5,i*5+5)
    if not ok[part].all():return 'ABSTAIN'
    d=''.join(str(int(n)) for n in v[part])
    return d[:3]+'.'+d[3:]
   candidates=[value(i) for i in range(5)]
   unique=set(candidates)-{'ABSTAIN'}
   all_agree=next(iter(unique)) if len(unique)==1 else 'ABSTAIN'
   data.append([name,*candidates,all_agree,len(unique)])
 with out.open('x',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(['id','left2','left1','fixed','right1','right2','agreement','distinct'])
  w.writerows(data)
 print('Written',len(data))
if __name__=='__main__':evaluate(Path(sys.argv[1]),Path(sys.argv[2]))
