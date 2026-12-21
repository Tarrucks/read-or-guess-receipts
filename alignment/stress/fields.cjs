// Standalone synthetic amount strips. No private images or inputs.
const {createCanvas, GlobalFonts}=require('@napi-rs/canvas')
const fs=require('node:fs'),sharp=require('sharp'),path=require('node:path')
const fonts=['Arial','Georgia','Courier New','Verdana','Helvetica Neue','Times New Roman','Menlo','Trebuchet MS','Avenir','Baskerville','Gill Sans','Palatino']
const amounts=fs.readFileSync(path.join(__dirname,'amounts.txt'),'utf8').trim().split(/\r?\n/)
if(new Set(amounts).size!==2088||amounts.length!==2088||amounts.some(v=>!/^\d{3}\.\d{2}$/.test(v)))throw Error('Invalid input')
for(let f of fonts)if(!GlobalFonts.families.some(t=>t.family===f))throw Error('Missing '+f)
async function run(){
 let frames=[], labels=['item,face,size,shift,sigma,kind,covered,truth']
 async function add(face,sz,dx,sigma,mask){
  const id=frames.length, amount=amounts[id]||'', blank=!amount
  const c=createCanvas(192,58),g=c.getContext('2d')
  g.fillStyle='white';g.fillRect(0,0,192,58)
  if(!blank){
   g.font=(face===2?'bold ':'')+sz+'px "'+fonts[face]+'"'
   g.fillStyle='#131719';g.textAlign='center'
   ;[...('$'+amount)].forEach((ch,i)=>g.fillText(ch,48+dx+i*20,38))
   if(mask>=0){g.fillStyle='black';g.fillRect([68,88,108,148,168][mask]+dx-10,0,20,58)}
  }
  let im=sharp(c.toBuffer('image/png'))
  if(sigma>0)im=im.blur(sigma)
  frames.push(await im.extractChannel(0).raw().toBuffer())
  labels.push([id+1,blank?'':fonts[face],sz,dx,sigma,blank?'blank':mask>=0?'mask':'visible',mask,blank||mask>=0?'ABSTAIN':amount].join(','))
 }
 for(let f=0;f<12;f++)for(let sz of [24,22])for(let dx of [-2,0,2]){
  for(let s of [0,2,3.2])for(let j=0;j<8;j++)await add(f,sz,dx,s,-1)
  for(let m=0;m<5;m++)await add(f,sz,dx,0,m)
 }
 await add(0,0,0,0,-1)
 fs.writeFileSync(process.argv[2],labels.join('\n')+'\n',{flag:'wx'})
 fs.writeFileSync(process.argv[3],Buffer.concat(frames),{flag:'wx'})
}
run().catch(e=>{console.error(e.message);process.exitCode=1})
