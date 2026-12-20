// Read or Guess | receipt study 1.0.0
// Requires Node.js, @napi-rs/canvas 0.1.100 and sharp 0.35.5. Run in a NEW directory.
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
const codes=["CA","CB","BA","BB","H"];
function total(t){return t.slice(0,3)+"."+t.slice(3)}
async function receipt(k,value,blur){
 const [font,company,item,tag,accent,right]=formats[k];
 let c=createCanvas(360,178),g=c.getContext("2d");
 g.fillStyle="#ffffff";g.fillRect(0,0,360,178);
 g.fillStyle=accent; g.fillRect(0,0,360,5);g.font='bold 19px "'+font+'"';g.fillText(company,18,35);
 g.fillStyle="#4c515b";g.font='13px "'+font+'"';g.fillText(tag,18,57);
 g.fillStyle="#ccd2d7";g.fillRect(18,68,324,1);
 g.fillStyle="#20272e";g.font='15px "'+font+'"';g.fillText(item,18,92);
 g.font='bold 16px "'+font+'"';g.fillText("TOTAL",18,139);
 g.fillStyle=accent;g.fillRect(18,162,324,1);
 // An identical, fixed blank area exists even if there is no amount.
 let a=createCanvas(184,58),t=a.getContext("2d");t.fillStyle="#ffffff";t.fillRect(0,0,184,58);
 if(value!==null){t.font=(k===2?'bold ':'')+'24px "'+font+'"';t.fillStyle="#131719";t.textAlign=right?"right":"center";t.fillText("$"+value,right?166:98,38)}
 const img=sharp(a.toBuffer("image/png"));
 const tile=await (blur>0?img.blur(blur):img).png().toBuffer();
 return sharp(c.toBuffer("image/png")).composite([{input:tile,left:165,top:102}]).removeAlpha().png({compressionLevel:9}).toBuffer();
}
async function run(){
 let key=[],batch=[[],[],[],[],[]],seen=new Set();
 for(let k=0;k<4;k++){
  const levels=mix([2,2,2,2,2,2,3.2,3.2,3.2,3.2,3.2,3.2]);
  for(let f=0;f<12;f++){
   const fid=1+k*12+f,order=mix(codes),blur=levels[f];
   let a,b,p;
   do{a=String(10000+number(90000));p=number(5);let digit;do{digit=String(number(10))}while(digit===a[p]||(!p&&digit==="0")); b=a.slice(0,p)+digit+a.slice(p+1)}while(seen.has(a)||seen.has(b));
   seen.add(a);seen.add(b);
   for(let s=0;s<5;s++){
    let v=order[s],val=v==="H"?null:total(v.endsWith("A")?a:b);
    let png=await receipt(k,val,v.startsWith("C")?0:blur);
    let obj={family:fid,layout:k+1,sigma:blur,changed:p+1,condition:v,expected:val||"ABSTAIN",session:s+1,sha256:sha(png)};
    batch[s].push({png,obj});
   }
  }
 }
 for(let i=0;i<5;i++){
   let seq=mix(batch[i]),folder=dir+"/s"+(i+1);
   fs.mkdirSync(folder);
   seq.forEach(({png,obj},j)=>{
    obj.position=j+1;obj.id="s"+(i+1)+"_"+String(j+1).padStart(2,"0");
    fs.writeFileSync(folder+"/"+obj.id+".png",png);key.push(obj);
   })
 }
 const rows=["id,family,layout,sigma,changed,condition,expected,session,position,sha256"];
 for(let x of key)rows.push(rows[0].split(",").map(a=>x[a]).join(","));
 fs.writeFileSync(dir+"/key.csv",rows.join("\n")+"\n");
 fs.writeFileSync(dir+"/stimuli.sha256",key.map(x=>x.sha256+"  s"+x.session+"/"+x.id+".png").join("\n")+"\n");
 console.log("Rendered",key.length,"distinct assignments. Key and manifest digests",sha(fs.readFileSync(dir+"/key.csv")),sha(fs.readFileSync(dir+"/stimuli.sha256")));
}
run().catch(e=>{console.error(e);process.exitCode=1});
