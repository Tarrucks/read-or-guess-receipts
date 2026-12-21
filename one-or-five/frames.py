"""Check all images, then export any listed image IDs to PNG. No external packages."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from struct import pack
import sys
import csv
import zlib
import re

here = Path(__file__).resolve().parent
width, height = 192, 58
size = width * height

def chunk(name, data):
    return pack('>I',len(data)) + name + data + pack('>I',zlib.crc32(name+data))

def png(frame):
    head = pack('>2I5B', width,height,8,0,0,0,0)
    rows = b''.join(b'\x00'+frame[i:i+width] for i in range(0,size,width))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',head)+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b'')

with ZipFile(here/'frames.zip') as z:
    if z.namelist()!=['frames.bin'] or z.getinfo('frames.bin').file_size!=size*2441:
        raise ValueError('Incorrect archive')
    buf = z.read('frames.bin')
expected = dict((k,v) for v,k in re.findall(r'^([a-f0-9]{64})  (\S+)$',(here/'PLAN.md').read_text(),re.M))
if sha256(buf).hexdigest()!=expected['frames.bin'] or sha256((here/'labels.csv').read_bytes()).hexdigest()!=expected['labels.csv']:
    raise ValueError('Image or label manifest differs from the plan')
with (here/'labels.csv').open(newline='') as f:
    labels = list(csv.DictReader(f))
if len(labels)!=2441:
    raise ValueError('Missing rows')
for i,r in enumerate(labels):
    pix = buf[i*size:(i+1)*size]
    if int(r['id'])!=i+1 or sha256(pix).hexdigest()!=r['sha256']:
        raise ValueError('Invalid frame '+str(i+1))
    if r['patch']:
        x = [68,88,108,148,168][int(r['position'])-1]
        patch = b''.join(pix[y*width+x-8:y*width+x+8] for y in range(17,45))
        if sha256(patch).hexdigest()!=r['patch']:
            raise ValueError('Invalid patch '+str(i+1))
print('Verified all 2,441 frames and 2,400 target crops.')
for arg in sys.argv[1:]:
    i = int(arg)
    if not 1 <= i <= len(labels):
        raise ValueError('Choose an ID from 1 to 2441')
    out = Path('frame-'+str(i)+'.png')
    data = png(buf[(i-1)*size:i*size])
    if out.exists() and out.read_bytes()!=data:
        raise FileExistsError(out)
    if not out.exists():
        with out.open('xb') as f:
            f.write(data)
    print(out)
