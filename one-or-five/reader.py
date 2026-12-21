"""The custom reader sees only the image stream. No target position or font input."""
from pathlib import Path
import csv,sys
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H/'build'))
from digits import train,classify,np
model=train()
px=np.fromfile(H/'frames.bin',dtype='uint8').reshape(2441,58,192)
with (H/'network.csv').open('x',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['id','left2','left1','center','right1','right2','accepted_digits'])
 for i,a in enumerate(px,1):
  cells=np.stack([a[17:45,x+k-8:x+k+8] for k in range(-2,3) for x in (68,88,108,148,168)])
  v,_,ok=classify(cells,model)
  def read(k):
   digits=''.join(str(int(v[j])) if ok[j] else '?' for j in range(5*k,5*k+5))
   return digits
  d=[read(k) for k in range(5)]
  w.writerow([i,*['ABSTAIN' if '?' in t else t[:3]+'.'+t[3:] for t in d],d[2]])
