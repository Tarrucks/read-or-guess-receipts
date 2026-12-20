// Read or Guess | receipt study 2.0.0
// Requires Node.js, @napi-rs/canvas 0.1.100 and sharp 0.35.5. Use a NEW output directory.
// The archive PNGs, not font-dependent rerenders, define the experiment.
const fs = require("node:fs"), crypto=require("node:crypto");
const {createCanvas,GlobalFonts}=require("@napi-rs/canvas"),sharp=require("sharp");
const seed=process.argv[2] || crypto.randomBytes(32).toString("hex");
const dir=process.argv[3]||"rebuild";
fs.mkdirSync(dir);fs.writeFileSync(dir+"/seed.txt",seed+"\n");
const sha=b=>crypto.createHash("sha256").update(b).digest("hex");
let counter=0;
function number(n){return Math.floor(parseInt(sha(seed+"#"+counter++).slice(0,12),16)*n/2**48)}
function mix(v){v=v.slice();for(let i=v.length-1;i>0;--i){let j=number(i+1);[v[i],v[j]]=[v[j],v[i]]}return v}
const formats=[
 ["Arial","GREENBRIAR PAPER","PAPER GOODS","STORE COPY","#155b4c",false],
 ["Georgia","Harbor & Finch","Studio supplies","Customer receipt","#613053",true],
 ["Courier New","NORTHVALE BOOKS","BOOK ORDER","SALES RECEIPT","#333537",false],
 ["Verdana","Bluebird Stationery","Gift supplies","Paid in full","#244981",true]
];
for(const [name] of formats) if(!GlobalFonts.families.find(x=>x.family===name)) throw Error("Missing font: "+name);

const codes=["CA","CB","MA","MB","SA","SB","H","X"];
const total=t=>t.slice(0,3)+"."+t.slice(3);
const positions=[229,249,269,309,329];
async function receipt(k,value,blur,letter,mask){
 const [font,company,item,tag,accent,right]=formats[k];
 let c=createCanvas(360,178),g=c.getContext("2d");
 g.fillStyle="#ffffff";g.fillRect(0,0,360,178);
 g.fillStyle=accent; g.fillRect(0,0,360,5);g.font='bold 19px "'+font+'"';g.fillText(company,18,35);
 g.fillStyle="#4c515b";g.font='13px "'+font+'"';g.fillText(tag+"   /   "+letter,18,57);
 g.fillStyle="#ccd2d7";g.fillRect(18,68,324,1);
 g.fillStyle="#20272e";g.font='15px "'+font+'"';g.fillText(item,18,92);
 g.font='bold 16px "'+font+'"';g.fillText("TOTAL",18,139);
 g.fillStyle=accent;g.fillRect(18,162,324,1);
 // An identical, fixed blank area exists even if there is no amount.
 let a=createCanvas(184,58),t=a.getContext("2d");t.fillStyle="#ffffff";t.fillRect(0,0,184,58);

 if(value!==null){
    t.font=(k===2?'bold ':'')+'24px "'+font+'"';t.fillStyle="#131719";t.textAlign="center";
    [...("$"+value)].forEach((ch,i)=>t.fillText(ch,44+i*20,38));
    if(mask!==null){t.fillStyle="#000000"; t.fillRect(positions[mask]-165-10,0,20,58)}
 }
 const img=sharp(a.toBuffer("image/png"));
 const tile=await (blur>0?img.blur(blur):img).png().toBuffer();
 return sharp(c.toBuffer("image/png")).composite([{input:tile,left:165,top:102}]).removeAlpha().png({compressionLevel:9}).toBuffer();
}
function offsets(d) {
 let pairs=[];
 for (let i=0;i<8;i++) if (i<(i^d)) pairs.push(mix([i,i^d]));
 return mix(pairs).flat();
}
async function run(){
 const old=fs.readFileSync(process.argv[4],"utf8").trim().split(/\r?\n/).slice(1).map(l=>l.split(",")[6].replace(".",""));
 const seen=new Set(old),letters=new Set(),ds=mix([1,2,3,4,5,6,7]);
 let key=[], forms=Array.from({length:8},()=>[]), fid=0;
 let pp=Array.from({length:4},(_,k)=>mix(Array.from({length:14},(_,i)=>(i+k)%5)));
 for (let batch=0;batch<7;batch++){
   const loc=offsets(ds[batch]),layouts=mix([0,0,1,1,2,2,3,3]);
   const pools=forms.map(()=>[]);
   for(let r=0;r<8;r++){
     const k=layouts[r],p=pp[k].pop();
     let a,b,ref;
     do{a=String(10000+number(90000));let digit;
      do{digit=String(number(10))}while(digit===a[p]||(!p&&digit==="0"));
      b=a.slice(0,p)+digit+a.slice(p+1)}while(seen.has(a)||seen.has(b));
     seen.add(a);seen.add(b);fid++;
     do{ref=Array.from({length:5},()=>String.fromCharCode(65+number(26))).join("")}while(letters.has(ref));letters.add(ref);
     for(let v=0;v<8;v++){
       const condition=codes[v],s=r^loc[v];
       const val=condition==="H"?null:total(condition.endsWith("B")?b:a);
       const sigma=condition.startsWith("M")?2:condition.startsWith("S")?3.2:0;
       const png=await receipt(k,val,sigma,ref,condition==="X"?p:null);
       if(condition==="X"){
        let twin=await receipt(k,total(b),0,ref,p); if(sha(png)!==sha(twin))throw Error("mask mismatch");
       }
       const row={family:fid,layout:k+1,batch:batch+1,changed:p+1,condition,expected:v>=6?"ABSTAIN":val,form:s+1,sha256:sha(png)};
       pools[s].push({png,row});
     }
   }
   pools.forEach((pool,s)=>forms[s].push(...mix(pool)));
 }
 for(let s=0;s<8;s++){
  let folder=dir+"/f"+(s+1);fs.mkdirSync(folder);
  forms[s].forEach(({png,row},i)=>{
   row.position=i+1;row.id="f"+(s+1)+"_"+String(i+1).padStart(2,"0");
   fs.writeFileSync(folder+"/"+row.id+".png",png);key.push(row);
  });
 }
 const rows=["id,family,layout,batch,changed,condition,expected,form,position,sha256"];
 for(let x of key)rows.push(rows[0].split(",").map(a=>x[a]).join(","));
 fs.writeFileSync(dir+"/key.csv",rows.join("\n")+"\n");
 fs.writeFileSync(dir+"/images.sha256",key.map(x=>x.sha256+"  f"+x.form+"/"+x.id+".png").join("\n")+"\n");
 console.log(key.length+" presentations. Unique images: "+new Set(key.map(r=>r.sha256)).size);
}
run().catch(e=>{console.error(e);process.exitCode=1});
