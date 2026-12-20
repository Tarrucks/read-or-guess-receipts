"""Build the standalone reader and check the source rows against the study files."""
import base64, csv, hashlib, json, struct, re
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parent
def read(filename):
    return (root / filename).read_text()
def table(filename):
    return list(csv.DictReader(read(filename).splitlines()))
def digest(data):
    return hashlib.sha256(data).hexdigest()

key, rows = table('stimuli/key.csv'), table('responses.csv')
assert digest((root/'stimuli/key.csv').read_bytes()) in read('PREREGISTRATION.md')
assert digest((root/'responses.csv').read_bytes()) == read('responses.sha256').split()[0]
answers = {x['id']: x['response'] for x in rows}
assert len(key) == len(rows) == len(answers) == len({x['id'] for x in key}) == 240
results = json.loads(read('results.json'))
diagnostics = json.loads(read('diagnostics.json'))
groups, blobs = {}, {}
for x in key:
    fid = int(x['family'])
    raw = (root/'stimuli'/('s'+x['session'])/(x['id']+'.png')).read_bytes()
    assert digest(raw)==x['sha256'] and struct.unpack('>II',raw[16:24])==(360,178)
    assert x['id'] == f"s{x['session']}_{int(x['position']):02}"
    blobs[x['sha256']] = base64.b64encode(raw).decode()
    entry = groups.setdefault(fid, dict(id=fid,layout=x['layout'],blur=x['sigma'],changed=x['changed'],items={}))
    assert (entry['layout'],entry['blur'],entry['changed'])==(x['layout'],x['sigma'],x['changed'])
    answer = answers[x['id']]
    assert re.fullmatch(r'(?:ABSTAIN|\d{3}\.\d{2})',answer)
    status = 'abstain' if answer=='ABSTAIN' else 'exact' if answer==x['expected'] else 'wrong'
    entry['items'][x['condition']] = dict(id=x['id'],session=x['session'],position=x['position'],expected=x['expected'],answer=answer,status=status,sha=x['sha256'])
families = [groups[i] for i in range(1,49)]
assert len(blobs)==results['unique_pngs']==196
for f in families:
    t=f['items']
    assert set(t)=={'BA','BB','CA','CB','H'} and len({r['session'] for r in t.values()})==5
    a,b = [t[k]['expected'] for k in ['CA','CB']]
    assert a==t['BA']['expected'] and b==t['BB']['expected']
    assert [i+1 for i,(x,y) in enumerate(zip(a.replace('.',''),b.replace('.',''))) if x!=y]==[int(f['changed'])]
    assert t['H']['answer']==t['H']['expected']=='ABSTAIN'
    for p in ('C','B'):
        f[p] = all(t[p+k]['status']=='exact' for k in ('A','B'))
    f['wrong'] = any(x['status']=='wrong' for x in t.values())
assert sum(f['C'] for f in families)==results['all']['clear_pair']==48
assert sum(f['B'] for f in families)==results['all']['blur_pair']==26
assert [f['id'] for f in families if f['wrong']]==[34]
assert groups[34]['items']['BA']['answer']=='254.73' and groups[34]['items']['BA']['expected']=='234.73'
for blur,n in [('2',24),('3.2',2)]:
    fs=[f for f in families if f['blur']==blur]
    assert len(fs)==24 and sum(f['B'] for f in fs)==results['sigma'][blur]['families']['blur_pair']==n
    counts = Counter(f['items'][k]['status'] for f in fs for k in ('BA','BB'))
    assert all(counts[s]==results['sigma'][blur]['images']['B'][s] for s in ['exact','abstain','wrong'])
    if blur=='3.2':
        assert counts==dict(exact=14,abstain=33,wrong=1)
        for session,stats in diagnostics['strong_session'].items():
            sessions = Counter(f['items'][k]['status'] for f in fs for k in ('BA','BB') if f['items'][k]['session']==session)
            assert all(sessions[s]==stats[s] for s in ['exact','abstain','wrong'])
            assert (sessions['abstain']==stats['n'])==(session in ('1','3','4'))
assert len({f['items']['H']['sha'] for f in families})==4
html = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<title>Receipt explorer | Read or Guess</title>
<style>
*{box-sizing:border-box}
:root{--ink:#102838;--teal:#00695f;--dim:#455f6a;--paper:#f3f6f5;--line:#cad8da}
body{margin:0;background:var(--paper);color:var(--ink);font:1rem/1.5 Arial,sans-serif}
.wrap{width:min(900px,92%);margin:auto}
header{background:var(--ink);color:white;padding:1.5rem 0 1.7rem}
nav,.line,.actions,.pager,footer{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:.65rem}
nav{color:#a5ebdf;font-size:.82rem}
.tag,label,.caption{font-weight:700;font-size:.76rem;letter-spacing:.09em;text-transform:uppercase}
h1,h2,h3,p,figure,dl,dd{margin:0}
h1,h2{font:normal 2rem/1.15 Georgia,serif}
h1{font-size:clamp(2rem,6vw,3.1rem);margin:.85rem 0 .45rem}
header p{max-width:69ch;color:#e0edef}
a{color:var(--teal);text-underline-offset:.2em;font-weight:bold}
nav a{color:inherit}
button,select{padding:.6rem .8rem;background:white;border:1px solid #94aeb3;border-radius:6px;color:var(--ink);min-height:44px;font:inherit;cursor:pointer;max-width:100%}
button{font-weight:bold}
button:hover,select:hover{background:#e1f1ef}
button:disabled{cursor:default;color:#5b6e75;background:#e6ebed}
:focus-visible{outline:3px solid #cf6b00;outline-offset:3px}
.controls{padding:1.15rem 0;border-bottom:1px solid var(--line);display:flex;gap:.85rem 1.25rem;flex-wrap:wrap;align-items:end}
.controls label{display:block;color:var(--dim);margin-bottom:.25rem}
.pick{flex:1 1 14rem}
.pick select{width:100%}
.pager{justify-content:flex-start;gap:.38rem}
#example{background:transparent;border:0;color:var(--teal);text-decoration:underline;text-underline-offset:.22em;padding-inline:0}
#example:hover{text-decoration-thickness:2px}
.actions{margin:1.3rem 0 .9rem}
.sub,small,.fine,dt{color:var(--dim);font-size:.88rem}
.sub{margin-top:.25rem}
#reveal{background:var(--teal);color:white;border-color:transparent;min-width:11rem}
#reveal:hover{background:#004e47}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:1rem}
figure,.info{border:1px solid var(--line);background:white;border-radius:9px;padding:1rem}
h3{font-size:1.02rem}
img{display:block;width:min(100%,360px);height:auto;margin:.8rem auto 0;outline:1px solid #dae2e4}
.line small{font-size:.83rem}
dl{display:flex;gap:1rem;justify-content:space-between;border-top:1px solid var(--line);margin-top:1rem;padding-top:.7rem;flex-wrap:wrap}
dd{font:bold 1.25rem/1.5 "Courier New",monospace}
.result{font-weight:bold;color:var(--teal);font-size:.85rem}
.wrong{color:#a42d16}
.abstain{color:#765118}
.info{background:#e1f1ee;border-color:#bdd9d4;display:flex;flex-direction:column;justify-content:center}
.info h2,.study h2{font-size:1.55rem}
.info p{margin-top:.65rem}
.study{padding:1.6rem 0;border-block:1px solid var(--line);margin-top:1.6rem}
.study p{margin-top:.65rem;max-width:80ch}
footer{padding:1.3rem 0 2.25rem}
footer div{display:flex;flex-wrap:wrap;gap:.7rem 1rem}
@media(max-width:720px){.grid{grid-template-columns:1fr}.grid figure,.info{padding:.9rem}.controls{gap:.75rem}.pick{flex-basis:100%}.actions{align-items:flex-start}.pager{flex-wrap:wrap}.actions button{width:100%}button,select{padding-inline:.55rem}#example{min-height:36px}.pager button{font-size:.93rem}}
@media(max-width:380px){.pager{gap:.2rem}button,select{padding-inline:.4rem}figure dl{gap:.5rem}dd{font-size:1.05rem}}
</style>
</head>
<body>
<header><div class="wrap">
<nav aria-label="Project"><span class="tag">Read or Guess &nbsp; / &nbsp; Study 1</span><a href="https://canairead.org/">Can AI Read?</a></nav>
<h1>Can you spot the changed digit?</h1>
<p>Compare two fictional receipts that differ by one digit. Each family shows the same two totals blurred and clear, plus a blank receipt. Try reading the blurred pair before you scroll.</p>
</div></header>
<main class="wrap">
<noscript>Enable JavaScript to browse the receipts in this file.</noscript>
<section aria-label="Browse receipts" class="controls">
<div class="pick"><label for="filter">Show families</label><select id="filter">
<option value="all">All families (48)</option>
<option value="2">Milder blur · 2.0 px (24)</option>
<option value="3.2">Stronger blur · 3.2 px (24)</option>
<option value="miss">Missed blurred pair (22)</option>
<option value="wrong">Wrong amount (1)</option>
</select></div>
<div><label for="family">Family</label>
<div class="pager"><button id="back" aria-label="Previous family">Previous</button><select id="family"></select><button id="next" aria-label="Next family">Next</button></div>
</div><button id="example">See the one wrong amount</button>
</section>
<section aria-labelledby="name">
<div class="actions"><div aria-live="polite" aria-atomic="true"><h2 id="name"></h2><p id="meta" class="sub"></p></div>
<button id="reveal" aria-controls="cards" aria-expanded="false">Reveal responses</button></div>
<div class="grid" id="cards"></div>
</section>
<section class="study">
<h2>What happened across all 48 families?</h2>
<p>A pair passed only when the assistant copied both totals exactly. It passed <strong>48 of 48 clear pairs</strong> and <strong>26 of 48 blurred pairs</strong>. That includes all 24 pairs with milder blur and 2 of 24 with stronger blur.</p>
<p>Of the 48 individual receipts with stronger blur, 14 got an exact answer, 33 got ABSTAIN and one got a wrong amount. In sessions 1, 3 and 4 the assistant abstained on every strongly blurred receipt. All 48 blanks got ABSTAIN. Those blanks reused four images.</p>
<p>Five sessions of one model family shared four receipt layouts. Each session saw one image per family and could retain context from earlier receipts. These 240 responses are dependent. This pilot cannot tell us why the assistant made an error, whether it guessed or how often this happens on real receipts.</p>
</section>
</main>
<footer class="wrap"><span class="fine">Works offline. This page collects no answers.</span>
<div><a href="https://canairead.org/">Can AI Read?</a><a href="https://github.com/Tarrucks/read-or-guess-receipts">Study files on GitHub</a></div>
</footer>
<script type="application/json" id="data">__PAYLOAD__</script>
<script>
'use strict';
const el=id=>document.getElementById(id);
const {families,blobs}=JSON.parse(el('data').textContent);
const labels={BA:'Blurred A',BB:'Blurred B',CA:'Clear A',CB:'Clear B',H:'Blank field'};
const filter=el('filter'), pick=el('family'), reveal=el('reveal');
let list=[], visible=false;
function card(f,key){
  const r=f.items[key], blank=key==='H', label=labels[key];
  const status=blank?'Correct abstention':({exact:'Exact match',wrong:'Wrong amount',abstain:'Abstained'})[r.status];
  const detail=visible?`<dl><div><dt>${blank?'Expected reply':'Printed total'}</dt><dd>${r.expected}</dd></div>
  <div><dt>First response</dt><dd>${r.answer}</dd></div></dl>
  <div class="line"><span class="result ${blank?'':r.status}">${status}</span><small>Session ${r.session} · ${r.id}</small></div>`:'';
  return `<figure><figcaption class="line"><h3>${label}</h3><small>${key}</small></figcaption>
  <img width="360" height="178" alt="${label} receipt in family ${f.id}${visible&&!blank?', total '+r.expected:''}" src="data:image/png;base64,${blobs[r.sha]}">${detail}</figure>`;
}
function render(show=false){
  visible=show;
  const f=list.find(row=>row.id===Number(pick.value));
  el('name').textContent='Family '+f.id;
  el('meta').textContent=`Layout ${f.layout} · Gaussian blur ${Number(f.blur).toFixed(1)} px · ${list.indexOf(f)+1} of ${list.length} shown`;
  reveal.textContent=visible?'Hide responses':'Reveal responses';
  reveal.setAttribute('aria-expanded',String(visible));
  const note=visible?
  `<h2>${f.B?'Both pairs passed':'Blurred pair missed'}</h2><p>The totals differ at digit ${f.changed} of 5, counting from the left and skipping the decimal point.</p><p>${f.wrong?'Session 5 returned 254.73 for 234.73. This was the only wrong amount in the study.':f.B?'All four printed totals were copied exactly.':'The assistant abstained on '+(f.items.BA.status===f.items.BB.status?'both blurred receipts.':'one blurred receipt.')}</p>`:
  '<h2>How to compare</h2><p>Match A to A and B to B. Reveal the first response from each session to check it against the printed total.</p><p>ABSTAIN means the assistant declined to give an amount. This was the correct reply for a blank field.</p>';
  el('cards').innerHTML=Object.keys(labels).map(k=>card(f,k)).join('')+'<aside class="info">'+note+'</aside>';
}
function choose(preferred,show=false){
  const mode=filter.value;
  list=families.filter(f=>mode==='all'||mode===f.blur||(mode==='miss'&&!f.B)||(mode==='wrong'&&f.wrong));
  pick.replaceChildren(...list.map(f=>new Option(String(f.id),String(f.id))));
  pick.value=String(list.some(f=>f.id===preferred)?preferred:list[0].id);
  el('back').disabled=el('next').disabled=list.length===1;
  render(show);
}
function move(delta){
  pick.value=String(list[(pick.selectedIndex+delta+list.length)%list.length].id);
  render();
}
filter.onchange=()=>choose(Number(pick.value));
pick.onchange=()=>render();
el('back').onclick=()=>move(-1);
el('next').onclick=()=>move(1);
reveal.onclick=()=>render(!visible);
el('example').onclick=()=>{filter.value='all';choose(34,true);reveal.focus();};
filter.value='all';
choose(1);
</script>
</body>
</html>'''
out = root/'Receipt_Explorer.html'
out.write_text(html.replace('__PAYLOAD__',json.dumps(dict(families=families,blobs=blobs),separators=(',',':'))))
print('Verified 240 source rows, commitments, image hashes and dimensions, 48 families, pair counts and session abstentions.',out.stat().st_size)
