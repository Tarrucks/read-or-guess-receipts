// Serial, lossless intensity strips. Sharp applies the same nominal blur to both renderers.
const {createCanvas, GlobalFonts} = require('@napi-rs/canvas'), fs = require('node:fs'), sharp=require('sharp')
const [meta,raw,out]=process.argv.slice(2), specs=JSON.parse(fs.readFileSync(meta)), base=fs.readFileSync(raw)
const n=192*58
for (const f of ['Gill Sans','Avenir']) if(!GlobalFonts.families.some(t=>t.family===f))throw Error(f)
async function run(){
 if(base.length!==n*specs.length)throw Error('bad FreeType stream')
 const frames=[]
 for(const [i,r] of specs.entries()){
  let src=base.subarray(i*n,(i+1)*n)
  if(r.engine==='Canvas'){
   const c=createCanvas(192,58),g=c.getContext('2d')
   g.fillStyle='white';g.fillRect(0,0,192,58)
   g.fillStyle='#131719';g.textAlign='center';g.font=r.size+'px "'+r.face+'"'
   ;[...('$'+r.printed)].forEach((ch,j)=>g.fillText(ch,48+20*j,38))
   src=Buffer.from(g.getImageData(0,0,192,58).data).filter((_,j)=>j%4===0)
  }
  if(r.kind==='mask'){
   const x=[68,88,108,148,168][r.position-1]
   for(let j=0;j<58;j++)src.fill(0,j*192+x-10,j*192+x+10)
  }
  if(r.sigma>0)src=await sharp(src,{raw:{width:192,height:58,channels:1}}).blur(r.sigma).extractChannel(0).raw().toBuffer()
  frames.push(src)
 }
 fs.writeFileSync(out,Buffer.concat(frames))
}
run().catch(e=>{console.error(e.message);process.exitCode=1})
