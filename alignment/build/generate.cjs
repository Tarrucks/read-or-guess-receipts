'use strict';
// Study 3. Node 24, @napi-rs/canvas 0.1.100, sharp 0.35.5.
const {createCanvas,GlobalFonts}=require('@napi-rs/canvas')
const fs=require('node:fs'),crypto=require('node:crypto'),sharp=require('sharp')
const [out,seedInput,priorFile]=process.argv.slice(2)
const hash=z=>crypto.createHash('sha256').update(z).digest('hex')
const font=['Arial','Georgia','Courier New','Verdana','Helvetica Neue','Times New Roman','Menlo','Trebuchet MS']
const oldStores=['GREENBRIAR PAPER','Harbor & Finch','NORTHVALE BOOKS','Bluebird Stationery']
const oldGoods=['PAPER GOODS','Studio supplies','BOOK ORDER','Gift supplies']
const oldTag=['STORE COPY','Customer receipt','SALES RECEIPT','Paid in full']
const ink=['#155b4c','#613053','#333537','#244981']
for(const f of font)if(!GlobalFonts.families.some(t=>t.family===f))throw Error('Missing '+f)
const prior=new Set(priorFile?JSON.parse(fs.readFileSync(priorFile,'utf8')):[])
let seed,counter
function n(limit){return Math.floor(parseInt(hash(seed+'#'+counter++).slice(0,12),16)*limit/2**48)}
function shuffle(items){let z=[...items];for(let i=z.length-1;i>0;i--){let k=n(i+1);[z[i],z[k]]=[z[k],z[i]]}return z}
function bank(){
 let seen=new Set(),refs=new Set(),orders=[],p=0
 const money=()=>{let z;do{let v=String(10000+n(90000));z=v.slice(0,3)+'.'+v.slice(3)}while(seen.has(z));seen.add(z);return z}
 for(const pair of shuffle(Array.from({length:16},(_,i)=>i))){
   let orig=pair>>2,novel=4+pair%4
   let offsets=shuffle([0,1,2,3,4,5]),perm=shuffle('ABCDEF')
   let families=shuffle([0,1,2,3,4,5])
   let flip=n(2)
   for(let j=0;j<6;j++){
    const v=families[j],sigma=[0,2,3.2][v>>1],dx=v%2?2:-2
    let ref;do{ref=Array.from({length:5},()=>String.fromCharCode(65+n(26))).join('')}while(refs.has(ref));refs.add(ref)
    const correct=money(),decoy=money(),mask=n(5)
    // Exactly one blank and one covered total per font pair and severity.
    let control=(v%2 ^ flip ^ ((v>>1)%2))?'mask':'blank'
    let family=++p
    for(let s=0;s<6;s++){
     const variant=perm[(j+offsets[s])%6]
     const face='CE'.includes(variant)?novel:orig
     orders.push({form:s+1,family,orig,novel,sigma,dx,ref,correct,decoy,mask,variant,face,
      shift:'DE'.includes(variant)?dx:0,kind:variant==='F'?control:'visible',expected:variant==='F'?'ABSTAIN':correct})
    }
   }
 }
 return orders
}
function bg(r){
 let c=createCanvas(360,178),g=c.getContext('2d')
 g.fillStyle='#ffffff';g.fillRect(0,0,360,178)
 const k=r.orig,face='"'+font[k]+'"'
 if(r.variant==='A'){
  g.fillStyle=ink[k];g.fillRect(0,0,360,5);g.font='bold 19px '+face;g.fillText(oldStores[k],18,35)
  g.fillStyle='#4c515b';g.font='13px '+face;g.fillText(oldTag[k]+'   /   '+r.ref,18,57)
  g.fillStyle='#ccd2d7';g.fillRect(18,68,324,1)
  g.fillStyle='#20272e';g.font='15px '+face;g.fillText(oldGoods[k],18,92)
  g.font='bold 16px '+face;g.fillText('TOTAL',18,139)
  g.fillStyle=ink[k];g.fillRect(18,162,324,1)
 }else{
  g.fillStyle='#193e4c';g.fillRect(0,0,360,39)
  g.font='bold 17px Arial';g.fillStyle='white';g.fillText('Marlow Supply',16,25)
  g.font='14px Arial';g.fillText('Ref '+r.ref,251,25)
  g.fillStyle='#384a56';g.font='14px Arial';g.fillText('Previous order',16,69)
  g.font='18px Arial';g.fillText('$'+r.decoy,245,69)
  g.fillStyle='#abc0c5';g.fillRect(15,88,330,1);g.fillRect(15,163,330,1)
  g.fillStyle='#182d38';g.font='bold 18px Arial';g.fillText('TOTAL',16,139)
 }
 return c.toBuffer('image/png')
}
async function tile(r){
 let c=createCanvas(184,58),g=c.getContext('2d')
 g.fillStyle='#ffffff';g.fillRect(0,0,184,58)
 if(r.kind!=='blank'){
  g.font=(r.face===2?'bold ':'')+'24px "'+font[r.face]+'"';g.fillStyle='#131719';g.textAlign='center'
  ;[...('$'+r.correct)].forEach((v,i)=>g.fillText(v,44+i*20,38))
  if(r.kind==='mask'){g.fillStyle='black';g.fillRect([64,84,104,144,164][r.mask]-10,0,20,58)}
 }
 let s=sharp(c.toBuffer('image/png'))
 if(r.kind==='visible'&&r.sigma>0)s=s.blur(r.sigma)
 return s.png().toBuffer()
}
async function run(){
 let rows
 do{
  seed=seedInput||crypto.randomBytes(32).toString('hex');counter=0;rows=bank()
  if(!rows.some(r=>prior.has(r.correct)||prior.has(r.decoy)))break
  if(seedInput)throw Error('Prior collision')
 }while(true)
 fs.mkdirSync(out);fs.writeFileSync(out+'/seed.txt',seed+'\n')
 let manifest=[],csv=['id,form,position,family,orig,novel,sigma,dx,variant,face,shift,kind,expected,decoy,sha256']
 let tiles=new Map()
 for(let i=1;i<=6;i++){
   let order=shuffle(rows.filter(r=>r.form===i))
   fs.mkdirSync(out+'/g'+i)
   for(let [j,r] of order.entries()){
    r.id='g'+i+'_'+String(j+1).padStart(2,'0');r.position=j+1
    const idx=[r.family,r.face,r.kind].join('/')
    if(!tiles.has(idx))tiles.set(idx,await tile(r))
    let buf=await sharp(bg(r)).composite([{input:tiles.get(idx),left:165+r.shift,top:102}]).removeAlpha().png({compressionLevel:9}).toBuffer()
    let file='g'+i+'/'+r.id+'.png'
    fs.writeFileSync(out+'/'+file,buf);r.sha256=hash(buf)
    manifest.push(r.sha256+'  '+file);csv.push(csv[0].split(',').map(k=>r[k]).join(','))
   }
 }
 fs.writeFileSync(out+'/images.sha256',manifest.join('\n')+'\n')
 fs.writeFileSync(out+'/key.csv',csv.join('\n')+'\n')
 console.log(rows.length,'images;',new Set(rows.map(x=>x.sha256)).size,'unique')
}
run().catch(e=>{console.error(e);process.exitCode=1})
