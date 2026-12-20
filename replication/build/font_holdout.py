"""Unregistered robustness check. Train a fresh model for each excluded font."""
import digits as engine
from digits import np, Image, CENTERS
from score import base,load,analyze
import json, csv
def main():
 raw,labels=engine.synthetic()
 truth,_=load()
 # The synthetic order within a translation is font, digit, blur.
 font_id=np.tile(np.repeat(np.arange(4),30),9)
 assert len(raw)==len(font_id)==1080
 arrays=[{} for _ in range(4)]
 assigned={}
 for j in range(4):
  subset=font_id!=j
  patches,y=raw[subset],labels[subset]
  engine.NTRAIN,engine.NCAL=630,180
  engine.synthetic=lambda:(patches,y)
  model=engine.train()
  known=set(map(bytes,patches))
  overlaps=0
  for r in truth:
   if int(r['layout'])!=j+1:continue
   p=base/'inputs'/('f'+r['form'])/(r['id']+'.png')
   _,resp,conf=engine.read_image(p,model)
   if r['condition'][0] in 'CMS':
    with Image.open(p) as im:
     a=np.asarray(im)[:,:,0]
     overlaps+=sum(a[119:147,x-8:x+8].tobytes() in known for x in CENTERS)
   assigned[r['id']]=dict(id=r['id'],response=resp,confidence=conf)
  arrays[j]=dict(layout=j+1,matching_glyphs=overlaps,gate=float(model[2]))
 assert len(assigned)==448
 results=[assigned[r['id']] for r in truth]
 with (base/'raw/font_holdout.csv').open('w',newline='') as out:
  w=csv.DictWriter(out,fieldnames=list(results[0]),lineterminator='\n')
  w.writeheader()
  w.writerows(results)
 out=analyze(truth,results,'FontHoldout')
 out['folds']=arrays
 (base/'summary/font_holdout.json').write_text(json.dumps(out,indent=2)+'\n')
 print(arrays,out['pair_totals'],out['images'],out['layout_pairs'])
if __name__=='__main__':main()
