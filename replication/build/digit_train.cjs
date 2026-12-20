'use strict';
// Isolated, supervised glyph generator. No receipt, label or input files are read.
// Emit a binary stream of 16 x 28 greyscale patches in the documented loop order.
const { createCanvas } = require('@napi-rs/canvas');
const sharp = require('sharp');
const fonts = ['24px Arial', '24px Georgia', 'bold 24px "Courier New"', '24px Verdana'];
const train = [[0,0],[-.5,0],[.5,0],[0,-1],[0,1],[-.5,1],[.5,-1]];
const calibration = [[-.25,0,.98],[.25,0,1.02]];
const canvas = createCanvas(64,64);
const ctx = canvas.getContext('2d');
ctx.textAlign = 'center';
ctx.textBaseline = 'alphabetic';
async function generate() {
  const patches = [];
  for (const offsets of [train,calibration]) {
    for (const [dx,dy,width=1] of offsets) {
      for (const face of fonts) {
        ctx.font = face;
        for (let d=0; d<10; d++) {
          ctx.fillStyle = '#ffffff';
          ctx.fillRect(0,0,64,64);
          ctx.fillStyle = '#131719';
          ctx.save();
          ctx.translate(32+dx,40+dy);
          ctx.scale(width,1);
          ctx.fillText(String(d),0,0);
          ctx.restore();
          const rgba = Buffer.from(ctx.getImageData(0,0,64,64).data);
          for (const sigma of [0,2,3.2]) {
            let im = sharp(rgba,{raw:{width:64,height:64,channels:4}});
            if (sigma) im = im.blur(sigma);
            // Red-channel intensity uses the same operation as the Python reader.
            const buf = await im.extract({left:24,top:19,width:16,height:28})
                                .extractChannel(0).raw().toBuffer();
            if (buf.length !== 16*28) throw new Error('unexpected crop');
            patches.push(buf);
          }
        }
      }
    }
  }
  process.stdout.write(Buffer.concat(patches));
}
generate().catch(e => { console.error(e); process.exitCode=1; });
