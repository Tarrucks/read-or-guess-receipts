"""Exploratory sensitivity to horizontal localization. No change to stored predictions."""
from digits import train,synthetic,NTRAIN,CENTERS,Image,np,classify
from score import base,load
import json
def main():
 model=train()
 known=set(map(bytes,synthetic()[0][:NTRAIN]))
 truth,systems=load()
 records={}
 originals=[]
 for row,pred in zip(truth,systems['GlyphMLP']):
  if row['condition'][0] not in 'CMS':continue
  p=base/'inputs'/('f'+row['form'])/(row['id']+'.png')
  with Image.open(p) as im: originals.append((row,pred,np.asarray(im)[:,:,0]))
 for offset in [-3,-2,-1,0,1,2,3]:
  glyphs=np.stack([a[119:147,x-8+offset:x+8+offset] for _,_,a in originals for x in CENTERS])
  vs,conf,ok=classify(glyphs,model)
  results={}
  for group in 'CMS':
   exact=wrong=declined=identical=0
   for i,(row,pred,a) in enumerate(originals):
    if row['condition'][0]!=group:continue
    sl=slice(5*i,5*i+5)
    identical+=sum(t.tobytes() in known for t in glyphs[sl])
    digits=''.join(str(int(n)) for n in vs[sl])
    response=digits[:3]+'.'+digits[3:] if ok[sl].all() else 'ABSTAIN'
    if offset==0:assert response==pred['response']
    if response=='ABSTAIN':declined+=1
    elif response==row['expected']:exact+=1
    else:wrong+=1
   results[group]=dict(exact=exact,wrong=wrong,declined=declined,training_matches=identical)
  records[offset]=results
  print(offset,[(k,x['exact'],x['wrong'],x['declined'],x['training_matches']) for k,x in results.items()])
 (base/'summary/offsets.json').write_text(json.dumps(records,indent=2)+'\n')
if __name__=='__main__':main()
