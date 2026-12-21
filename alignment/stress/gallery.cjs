/* In the open challenge directory, run node gallery.cjs.
   Requires fields.cjs, its typefaces and packages, amounts.txt and predictions.csv.
   No network resources. Each PNG holds up to 29 complete frames stacked vertically. */
'use strict'
const fs = require('node:fs'), path = require('node:path'), os = require('node:os')
const crypto = require('node:crypto'), assert = require('node:assert/strict')
const { execFileSync } = require('node:child_process'), sharp = require('sharp')
const here = name => path.join(__dirname, name)
const lines = file => fs.readFileSync(file,'utf8').trimEnd().split(/\r?\n/)
const hash = data => crypto.createHash('sha256').update(data).digest('hex')
const width=192, height=58, bytes=width*height, perSheet=29
const filename='Read_or_Guess_Counterexamples.html'
const declined='ABSTAIN'
async function build() {
  const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'open-gallery-'))
  let pixels, labels
  try {
    const csv=path.join(tmp,'labels.csv'), bin=path.join(tmp,'frames.bin')
    execFileSync(process.execPath,[here('fields.cjs'),csv,bin])
    pixels=fs.readFileSync(bin)
    labels=lines(csv)
  } finally { fs.rmSync(tmp,{recursive:true,force:true}) }
  const predictions=lines(here('predictions.csv'))
  assert.equal(predictions.shift(),labels.shift()+',pixel_sha256,left2,left1,fixed,right1,right2,one,two,estimated_shift,decimal')
  assert.equal(predictions.length,2089)
  assert.equal(labels.length,2089)
  assert.equal(pixels.length,2089*bytes)
  const cases=predictions.map((line,i)=>{
    const cols=line.split(',')
    assert.equal(cols.length,18)
    assert.equal(cols.slice(0,8).join(','),labels[i])
    const [id,face,size,shift,sigma,kind,covered,target,sha]=cols
    assert.equal(+id,i+1)
    assert.equal(hash(pixels.subarray(i*bytes,(i+1)*bytes)),sha,'Pixel mismatch on item '+id)
    const readings=cols.slice(9,14).map(x=>x===declined?'':x)
    const answers=readings.filter(Boolean)
    assert(answers.every(x=>/^\d{3}\.\d{2}$/.test(x)))
    const one=new Set(answers).size===1?answers[0]:''
    const two=answers.length>=2?one:''
    assert.equal(cols[14],one||declined)
    assert.equal(cols[15],two||declined)
    assert(kind==='visible'||!one)
    const group=kind!=='visible'?'control':two?(two===target?'exact':'wrong'):one?'single':answers.length?'conflict':'none'
    return {id:+id,face,size,shift:+shift,sigma,kind,covered:+covered,target:kind==='visible'?target:'',sha,readings,one,two,group}
  })
  const summary=key=>cases.filter(x=>x.target).reduce((a,x)=>{
    a[!x[key]?2:x[key]===x.target?0:1]++
    return a
  },[0,0,0])
  assert.deepEqual(summary('one'),[1042,129,557])
  assert.deepEqual(summary('two'),[667,10,1051])
  assert.equal(cases.filter(c=>c.kind==='mask').length,360)
  assert.equal(cases.filter(c=>c.kind==='blank').length,1)
  const sheets=[]
  for(let i=0;i<cases.length;i+=perSheet) {
    const buf=pixels.subarray(i*bytes,(i+perSheet)*bytes)
    const png=await sharp(buf,{raw:{width,height:buf.length/width,channels:1}})
      .toColourspace('b-w').png({compressionLevel:9}).toBuffer()
    const decoded=await sharp(png).extractChannel(0).raw().toBuffer()
    assert(buf.equals(decoded),'Lossless PNG check failed')
    sheets.push('data:image/png;base64,'+png.toString('base64'))
  }
  const data=JSON.stringify({cases,sheets,perSheet}).replace(/</g,'\\u003c')
  const page=html.replace('/*DATA*/',()=>data).replace('/*CLIENT*/',()=>client.toString())
  assert(Buffer.byteLength(page)<4000000)
  fs.writeFileSync(here(filename),page)
  console.log(filename,Buffer.byteLength(page),'bytes;',cases.length,'matched hashes and lossless frames')
}
function client({cases,sheets,perSheet}) {
  const $=id=>document.getElementById(id)
  const groups=[
    ['wrong','Wrong answers'],['exact','Correct answers'],['single','Only one reading'],
    ['conflict','Conflicting readings'],['none','No readings'],['visible','All visible strips'],
    ['control','Masked and blank controls'],['all','All strips']
  ]
  const byGroup=key=>cases.filter(r=>key==='all'||(key==='visible'?!!r.target:r.group===key))
  const number=n=>n.toLocaleString('en-US')
  const money=n=>n?'$'+n:'Declined'
  const offset=n=>n<0?'−'+(-n):n>0?'+'+n:'0'
  const set=(id,s)=>{$(id).textContent=s}
  let rows,at,highlight,version=0
  const sheet=new Image()
  for(const [key,label] of groups) {
    const opt=document.createElement('option')
    opt.value=key
    opt.textContent=label+' ('+number(byGroup(key).length)+')'
    $('group').append(opt)
  }
  const wrong=byGroup('wrong')
  for(const x of wrong) {
    const tr=document.createElement('tr')
    for(const val of [x.id,x.face,money(x.target),money(x.two),x.readings.filter(Boolean).length]) {
      const td=document.createElement('td')
      if(val===x.id) {
        const b=document.createElement('button')
        b.textContent='#'+x.id
        b.setAttribute('aria-label','Inspect item '+x.id)
        b.onclick=()=>{select('wrong',x.id);$('case').focus()}
        td.append(b)
      } else td.textContent=val
      tr.append(td)
    }
    $('index').append(tr)
  }
  const buttons=[...$('positions').querySelectorAll('button')]
  buttons.forEach((b,i)=>b.onclick=()=>mark(highlight===i?null:i))
  function mark(i) {
    highlight=i
    buttons.forEach((b,j)=>b.setAttribute('aria-pressed',String(j===i)))
    $('outline').style.display=i===null?'none':'block'
    $('outline').setAttribute('transform','translate('+(i===null?0:i-2)+' 0)')
    set('hint',i===null?'Select a position to outline its five digit crops.':'Showing crops at '+offset(i-2)+' px. Select again to hide.')
  }
  function show(index) {
    at=(index+rows.length)%rows.length
    const r=rows[at], n=r.readings.filter(Boolean).length
    const status={wrong:'Wrong amount',exact:'Correct amount',single:'Only one reading',conflict:'Readings disagree',none:'No complete reading',control:'Control declined'}[r.group]
    $('jump').value=r.id
    set('count',number(at+1)+' of '+number(rows.length))
    set('case','Item '+r.id)
    set('status',status)
    $('status').className=r.group
    set('target',r.target?money(r.target):'Decline')
    set('one',money(r.one))
    set('two',money(r.two))
    for(const key of ['one','two']) $(key).className=!r[key]?'':r[key]===r.target?'exact':'wrong'
    set('meta',r.kind==='blank'?'Blank control':r.face+' · '+r.size+' px · Shift '+offset(r.shift)+' px · Blur σ '+r.sigma+(r.kind==='mask'?' · Digit '+(r.covered+1)+' masked':''))
    set('sha',r.sha)
    set('why',r.two?n+' positions returned '+money(r.two)+'. '+(n<5?'The rest declined.':'All five agreed.'):
       r.group==='conflict'?'The positions returned different amounts. Both rules declined.':
       r.one?'One position returned '+money(r.one)+'. The stricter rule declined.':
       'No position returned a complete amount. Both rules declined.')
    buttons.forEach((b,j)=>{
      b.lastElementChild.textContent=money(r.readings[j])
      b.setAttribute('aria-label','Offset '+offset(j-2)+' pixels, '+money(r.readings[j]))
    })
    mark(null)
    set('announce','Item '+r.id+'. '+status+'. Target '+$('target').textContent+'. Two or more positions, '+money(r.two)+'.')
    const c=$('strip'), g=c.getContext('2d')
    g.clearRect(0,0,192,58)
    c.setAttribute('aria-label',r.kind==='blank'?'Blank strip':r.target?'Synthetic strip showing '+money(r.target):'Strip with digit '+(r.covered+1)+' covered')
    const v=++version, s=Math.floor((r.id-1)/perSheet)
    const draw=()=>{if(v===version)g.drawImage(sheet,0,58*((r.id-1)%perSheet),192,58,0,0,192,58)}
    sheet.onload=draw
    sheet.onerror=()=>set('hint','Image unavailable. Reopen this file in a web browser.')
    if(sheet.src!==sheets[s]) sheet.src=sheets[s]
    else if(sheet.complete&&sheet.naturalWidth)draw()
  }
  function select(key,id) {
    $('group').value=key
    rows=byGroup(key)
    show(id?rows.findIndex(r=>r.id===id):0)
  }
  $('group').onchange=()=>select($('group').value)
  $('prev').onclick=()=>show(at-1)
  $('next').onclick=()=>show(at+1)
  $('go').onsubmit=e=>{
    e.preventDefault()
    const id=Number($('jump').value)
    if(Number.isInteger(id)&&id>=1&&id<=cases.length)select(rows.some(x=>x.id===id)?$('group').value:'all',id)
  }
  select('wrong')
}
const html=`<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; script-src 'unsafe-inline'; style-src 'unsafe-inline'; form-action 'none'; base-uri 'none'">
<title>Read or Guess • Ten OCR counterexamples</title>
<style>
:root{--navy:#17384A;--teal:#05665F;--rust:#923D27;--line:#b7c9c9;--pale:#eef5f3}
*{box-sizing:border-box}body{margin:0 auto;padding:1.6rem 4% 3rem;max-width:70rem;background:white;color:var(--navy);font:1rem/1.5 Arial,sans-serif;font-variant-numeric:tabular-nums}
h1,h2,p,figure,dl,dd{margin:0}h1,h2,dd{font-family:Georgia,serif;font-weight:normal;line-height:1.14}
h1{font-size:clamp(2.45rem,6vw,4rem);letter-spacing:-.045em}h2{font-size:1.65rem}
header,.row,.nav,form,.browse{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:.7rem}
header{border-top:5px solid var(--navy);padding-top:.9rem;align-items:flex-end}
.label,dt{font:bold .78rem/1.4 Arial,sans-serif;letter-spacing:.09em;text-transform:uppercase;color:var(--teal)}
small,.hint,figcaption,footer{font-size:.89rem}
.lead{font:clamp(1.25rem,3vw,1.6rem)/1.36 Georgia,serif;margin:1.15rem 0 .45rem}
.wrong,.lead strong{color:var(--rust)}.exact{color:var(--teal)}
.nav{margin:1.5rem 0 1rem;border-block:1px solid var(--line);padding:.85rem 0}
button,select,input{color:var(--navy);border:1px solid #728c95;border-radius:4px;background:white;min-height:42px;padding:.42rem .7rem;font:inherit;max-width:100%}
button,select{cursor:pointer}button{font-weight:bold}button:hover,button[aria-pressed=true],#next{background:var(--navy);color:white}#next:hover{background:var(--teal)}
:focus-visible{outline:3px solid var(--rust);outline-offset:3px}
input{width:5.2rem}#count{font-size:.91rem}form,.browse{gap:.45rem}
#status{font-weight:bold}#case{scroll-margin:1rem}
.inspect{display:grid;grid-template-columns:1.1fr 1fr;gap:1.35rem;margin:.8rem 0;align-items:center}
.image{position:relative;border:1px solid var(--line)}
canvas,svg{display:block;width:100%;height:auto}canvas{image-rendering:pixelated}svg{position:absolute;inset:0;pointer-events:none}
figcaption{margin-top:.4rem}
dl{display:grid;grid-template-columns:1fr 1fr;gap:.9rem .55rem}
dl>div:first-child{grid-column:1/-1;padding-bottom:.6rem;border-bottom:1px solid var(--line)}
dd{font-size:clamp(1.5rem,3vw,2.1rem);margin-top:.14rem}
dt{letter-spacing:.05em}
#positions{display:grid;grid-template-columns:repeat(5,1fr);gap:.5rem;margin:.5rem 0 .7rem}
#positions button{display:grid;gap:.16rem;padding:.65rem .1rem;font-size:.96rem}#positions span{font-weight:normal;font-size:.86rem}
#why{font-weight:bold}.hint{margin-top:.2rem}
details{margin:.7rem 0 0;font-size:.88rem}summary{cursor:pointer;color:var(--teal);font-weight:bold}code{overflow-wrap:anywhere}
aside{margin-top:1.5rem;background:var(--pale);border-left:4px solid var(--teal);padding:1rem 1.15rem}
aside p+p,section p{margin-top:.55rem}
.lower{display:grid;grid-template-columns:1.23fr 1fr;gap:2rem;margin-top:2rem}
table{width:100%;border-collapse:collapse;margin:.75rem 0}th,td{padding:.35rem .2rem;text-align:right;border-bottom:1px solid var(--line);font-size:.91rem}
th{color:var(--teal)}th:first-child,td:first-child,.index :is(th,td):nth-child(2){text-align:left}
td button{min-height:36px;padding:.15rem .25rem;border:0;text-decoration:underline;color:var(--teal)}
footer{margin-top:1.4rem;padding-top:1rem;border-top:2px solid var(--navy)}
.sr{position:absolute;clip-path:inset(50%);width:1px;height:1px;overflow:hidden}
@media(max-width:850px){.lower,.inspect{grid-template-columns:1fr;gap:1rem}dl{grid-template-columns:repeat(3,1fr)}dl>div:first-child{grid-column:auto;border:0;padding:0}.nav{gap:.65rem}#positions{gap:.3rem}#positions button{font-size:.84rem}}
@media(max-width:560px){body{padding-top:.8rem}.nav select,.browse{width:100%}#positions{grid-template-columns:repeat(3,1fr)}dd{font-size:clamp(1.02rem,5vw,1.5rem)}dt{font-size:.67rem;letter-spacing:0}th,td{font-size:.79rem}.index :is(th,td):nth-child(2){display:none}.lead{margin-top:.8rem}.label{font-size:.7rem}}
@media print{@page{margin:13mm}body{padding:0;font-size:10pt;max-width:none}h1{font-size:25pt}h2{font-size:15pt}.lead{font-size:14pt}.nav,.hint,details,.jumpnote{display:none}.row{margin-top:1em}.inspect{grid-template-columns:1fr 1fr}dl{grid-template-columns:1fr 1fr}dl>div:first-child{grid-column:1/-1}dd{font-size:16pt}#positions{grid-template-columns:repeat(5,1fr)}#positions button[aria-pressed=true]{background:white;color:var(--navy);border:2px solid}aside{margin-top:1rem}.lower{display:block;margin-top:1.2rem}section{break-inside:avoid;margin-top:1.2rem}td button{min-height:0;text-decoration:none}td,th{font-size:10pt;padding:.2rem}.index :is(th,td):nth-child(2){display:table-cell}}
</style></head><body>
<header><div><p class="label">Study 3 &nbsp; / &nbsp; Open OCR challenge</p><h1>Read or Guess</h1></div><small>Tarruck Bonafield Wheeler &nbsp; · &nbsp; 20 Dec 2026</small></header>
<main><p class="lead">Requiring agreement at two or more positions produced <strong>10 wrong answers out of 677</strong>.</p>
<p>On 1,728 visible synthetic strips, the reader got 667 amounts right and declined 1,051. Explore the ten errors below or switch to another group.</p>
<noscript>Enable JavaScript to browse the strips and see the ten example rows. All data are embedded in this file.</noscript>
<div class="nav"><label class="sr" for="group">Browse by outcome under the two-position rule</label><select id="group"></select>
<div class="browse"><button id="prev">Previous</button><span id="count"></span><button id="next">Next</button></div>
<form id="go"><label for="jump">Item</label><input id="jump" type="number" min="1" max="2089" required><button>Go</button></form></div>
<div class="row"><h2 id="case" tabindex="-1">Selected strip</h2><span id="status"></span></div>
<p class="sr" id="announce" role="status" aria-live="polite"></p>
<div class="inspect"><figure><div class="image"><canvas id="strip" width="192" height="58" role="img" aria-label="Selected strip"></canvas>
<svg viewBox="0 0 192 58" aria-hidden="true"><g id="outline" style="display:none" fill="none" stroke="#923D27" stroke-width=".65">
<rect x="60" y="17" width="16" height="28"/><rect x="80" y="17" width="16" height="28"/><rect x="100" y="17" width="16" height="28"/><rect x="140" y="17" width="16" height="28"/><rect x="160" y="17" width="16" height="28"/></g></svg>
</div><figcaption id="meta"></figcaption></figure>
<dl><div><dt>Target</dt><dd id="target"></dd></div><div><dt>One or more</dt><dd id="one"></dd></div><div><dt>Two or more</dt><dd id="two"></dd></div></dl></div>
<p class="label">Readings by horizontal offset</p>
<div id="positions" role="group" aria-label="Show digit crops by position">
<button><span>−2 px</span><b></b></button><button><span>−1 px</span><b></b></button><button><span>0 px</span><b></b></button><button><span>+1 px</span><b></b></button><button><span>+2 px</span><b></b></button>
</div>
<p id="why"></p><p id="hint" class="hint"></p>
<details><summary>Check the source pixels</summary>The enlarged strip shows the 192 × 58 red-channel samples as grayscale. The SHA-256 of the original 11,136 bytes matches this item in predictions.csv.<br><code id="sha"></code></details>
<aside><p><strong>How the rules work.</strong> The reader moves five digit crops together, one pixel at a time, from −2 to +2 pixels. Each position returns a full amount only if all five digits pass. Both rules reject conflicting amounts. The first accepts a single complete reading. The stricter rule requires at least two matching readings.</p>
<p><strong>Why agreement can fail.</strong> Adjacent positions share 15 of each crop’s 16 columns. They reuse the same image and classifier, so matching readings do not provide independent confirmation.</p></aside>
<div class="lower"><section><h2>The ten errors</h2><p class="jumpnote">Select an item to inspect its strip. The last column counts matching readings.</p>
<table class="index" aria-label="Wrong answers under the two-position rule"><thead><tr><th>Item</th><th>Typeface</th><th>Target</th><th>Accepted</th><th>Matches</th></tr></thead><tbody id="index"></tbody></table></section>
<section><h2>What changed?</h2><p>Requiring a second reading rejected 119 wrong answers. It also lost 375 correct answers.</p>
<table aria-label="Outcomes on 1,728 visible strips"><thead><tr><th>Minimum</th><th>Right</th><th>Wrong</th><th>Declined</th></tr></thead><tbody><tr><td>One</td><td>1,042</td><td>129</td><td>557</td></tr><tr><td>Two</td><td>667</td><td>10</td><td>1,051</td></tr></tbody></table>
<p>Both rules declined all 360 strips with one digit covered and the single blank strip. Those controls are separate from the visible-strip totals.</p>
<p>This test uses 12 typefaces, two sizes, three shifts and three blur settings. The errors disprove a guarantee of correctness. The counts describe this panel alone.</p></section></div>
</main><footer>Read or Guess &nbsp; / &nbsp; Open supplement &nbsp; · &nbsp; Built from fields.cjs, amounts.txt and predictions.csv. All 2,089 strips are embedded for offline use.</footer>
<script>(/*CLIENT*/)(/*DATA*/)</script></body></html>`
build().catch(e=>{ console.error(e);process.exitCode=1 })
