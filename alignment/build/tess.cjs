// Read or Guess v2. Requires tesseract.js 7.0.0, sharp 0.35.5, local eng.traineddata.
const fs=require('node:fs'), path=require('node:path'), crypto=require('node:crypto')
const {createWorker,OEM,PSM}=require('tesseract.js'), sharp=require('sharp')
async function run(){
 const [folder,out,where,...samples]=process.argv.slice(2)
 const file=fs.readFileSync(path.join(where,'eng.traineddata'))
 const oid=crypto.createHash('sha1').update('blob '+file.length+'\0').update(file).digest('hex')
 if (oid!=='bbef4675053b5b468cdb477053e28b1c698ba08e') throw Error('model identity')
 const worker=await createWorker('eng',OEM.LSTM_ONLY,{langPath:path.resolve(where),cacheMethod:'none',gzip:false})
 try {
  await worker.setParameters({tessedit_pageseg_mode:PSM.SINGLE_LINE,tessedit_char_whitelist:'0123456789.$',user_defined_dpi:'300'})
  let results=[]
  let files=samples.length?samples:Array.from({length:448},(_,n)=>{
   const f='f'+(Math.floor(n/56)+1);return path.join(folder,f,f+'_'+String(1+n%56).padStart(2,'0')+'.png')})
  for(const fname of files){
   const image=await sharp(fname).extract({left:165,top:102,width:184,height:58})
    .resize(552,174,{kernel:'cubic'}).png().toBuffer()
   const {data}=await worker.recognize(image)
   let raw=data.text.trim()
   let m=raw.match(/^\$?([0-9]+\.[0-9]{2})$/)
   results.push({id:path.basename(fname,'.png'),raw,response:m?m[1]:raw?'MALFORMED':'NO_TEXT',confidence:data.confidence})
  }
  fs.writeFileSync(out,JSON.stringify(results,null,2)+'\n',{flag:'wx'})
  console.log('Processed',results.length,'images')
 } finally{await worker.terminate()}
}
run().catch(e=>{console.error(e.message);process.exitCode=1})
