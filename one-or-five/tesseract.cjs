// Run with a local path to the directory containing eng.traineddata.
const {createWorker, OEM, PSM}=require('tesseract.js'), fs=require('node:fs'), sharp=require('sharp'), path=require('node:path'), hash=require('node:crypto')
async function run(){
 const dir=path.resolve(process.argv[2]), data=fs.readFileSync(path.join(dir,'eng.traineddata'))
 const oid=hash.createHash('sha1').update('blob '+data.length+'\0').update(data).digest('hex')
 if(oid!=='bbef4675053b5b468cdb477053e28b1c698ba08e')throw Error('unexpected English model')
 const worker=await createWorker('eng',OEM.LSTM_ONLY,{langPath:dir,cacheMethod:'none',gzip:false})
 const buf=fs.readFileSync(path.join(__dirname,'frames.bin')),n=192*58
 if(buf.length!==2441*n)throw Error('unexpected frame count')
 try{
  await worker.setParameters({tessedit_pageseg_mode:PSM.SINGLE_LINE,tessedit_char_whitelist:'0123456789.$',user_defined_dpi:'300'})
  let out=[]
  for(let j=0;j<2441;j++){
   const crop=await sharp(buf.subarray(n*j,n*(j+1)),{raw:{width:192,height:58,channels:1}}).resize(576,174,{kernel:'cubic'}).png().toBuffer()
   const {data}=await worker.recognize(crop)
   out.push({id:j+1,raw:data.text.trim()})
  }
  fs.writeFileSync(path.join(__dirname,'ocr.json'),JSON.stringify(out,null,2)+'\n',{flag:'wx'})
  console.log(out.length)
 }finally{await worker.terminate()}
}
run().catch(e=>{console.error(e.message);process.exitCode=1})
