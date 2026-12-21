"""Same-size alternative training banks, no experimental target labels."""
import sys, json, csv, os, subprocess, tempfile, shutil
from pathlib import Path
import digits as model
import positions
from digits import np
here=Path(__file__).resolve().parent
def altered(translation,original):
 script=(here/'digit_train.cjs').read_text()
 changed=script.replace('const train = [[0,0]','const train = [['+translation+']')
 assert changed!=script
 node=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node'
 with tempfile.NamedTemporaryFile(mode='w',dir=here,suffix='.cjs') as f:
  f.write(changed);f.flush()
  a=np.frombuffer(subprocess.check_output([str(node) if node.exists() else 'node',f.name]),dtype=np.uint8).reshape(1080,448)
 assert (a[120:]==original[120:]).all() and len(set(map(bytes,a)))==1080
 assert not set(map(bytes,a)) & set(map(bytes,original[:120]))
 return a
def run(folder,out):
 original,y=model.synthetic()
 for name,translation in [('minus','-.5,-1'),('plus','.5,1')]:
  px=altered(translation,original)
  model.synthetic=lambda:(px,y)
  if (folder/'g1').is_dir():
   positions.evaluate(folder,out/(name+'.csv'))
  else:
   clf=model.train()
   with (out/(name+'.csv')).open('x',newline='') as o:
    w=csv.writer(o,lineterminator='\n')
    w.writerow(['id','response','confidence'])
    for s in range(1,9):
     for p in range(1,57):w.writerow(model.read_image(folder/f'f{s}'/f'f{s}_{p:02}.png',clf))
if __name__=='__main__':run(Path(sys.argv[1]),Path(sys.argv[2]))
