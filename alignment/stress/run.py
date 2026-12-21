"""Rebuild the open field challenge, keeping labels separate from prediction."""
from pathlib import Path
import csv, hashlib, json, os, sys, subprocess, tempfile
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'build'))
import digits
from digits import np
def predict(pixels):
    model=digits.train()
    # No labels, font identity or direction available at this step.
    ans=[]
    for frame in pixels:
        crop=np.stack([frame[17:45,x+k-8:x+k+8] for k in range(-2,3) for x in (68,88,108,148,168)])
        v,_,ok=digits.classify(crop,model)
        def at(i):
            sl=slice(5*i,5*i+5)
            if not ok[sl].all():return 'ABSTAIN'
            raw=''.join(map(str,v[sl]))
            return raw[:3]+'.'+raw[3:]
        values=[at(i) for i in range(5)]
        valid=[x for x in values if x!='ABSTAIN']
        one=valid[0] if len(set(valid))==1 else 'ABSTAIN'
        two=one if len(valid)>=2 else 'ABSTAIN'
        # Estimate the offset from the horizontal center of mass of the decimal mark.
        weights=(255-frame[23:45,120:137].astype(float)).sum(0)
        dx=int(np.clip(np.rint(np.average(np.arange(-8,9),weights=weights)),-2,2)) if weights.sum() else 0
        ans.append([*values,one,two,dx,values[dx+2]])
    return ans
def main():
    with tempfile.TemporaryDirectory() as tmp:
        truth=Path(tmp)/'labels.csv'
        raw=Path(tmp)/'pixels.bin'
        local=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
        subprocess.run([str(local) if local.exists() else 'node',str(here/'fields.cjs'),str(truth),str(raw)],check=True)
        px=np.fromfile(raw,dtype=np.uint8).reshape(2089,58,192)
        predictions=predict(px)
        with truth.open() as f:labels=list(csv.reader(f))
        cols=labels[0]+['pixel_sha256','left2','left1','fixed','right1','right2','one','two','estimated_shift','decimal']
        with (here/'predictions.csv').open('w',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(cols)
            for row,frame,pred in zip(labels[1:],px,predictions,strict=True):
                w.writerow(row+[hashlib.sha256(frame.tobytes()).hexdigest()]+pred)
if __name__=='__main__':main()
