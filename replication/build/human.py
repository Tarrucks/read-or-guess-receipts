"""Build eight separate, offline receipt-reading forms with Python's standard library."""

import argparse
import base64
import json
from pathlib import Path


PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'; script-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="no-referrer">
<title>Receipt reading · Form @FORM@</title>
<style>
* {box-sizing:border-box}
[hidden] {display:none!important}
body {margin:0;background:#edf4f4;color:#183347;font:100%/1.55 system-ui,sans-serif}
main {max-width:40rem;margin:clamp(.5rem,4vh,3rem) auto;background:white;
  padding:clamp(1rem,4vw,2rem);border-top:5px solid #006c69;box-shadow:0 3px 22px #17344b0e}
header,.row {display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:.75rem}
header {margin-bottom:.75rem}
header span {font-weight:700;color:#006663}
h1,h2,p {margin:0 0 .85rem}
h1 {font-size:1.55rem;line-height:1.25;margin:0}
h2 {font-size:1.2rem;line-height:1.3}
#instructions {padding-block:.85rem;border-block:1px solid #d2e2e2}
#consent label {display:flex;align-items:flex-start;gap:.75rem;margin:1rem 0;cursor:pointer}
input[type=checkbox] {width:1.3rem;height:1.3rem;flex:none;accent-color:#006663}
progress {width:100%;height:.65rem;accent-color:#006663;display:block;margin:.35rem 0 .85rem}
#receipt {display:block;width:360px;max-width:100%;height:auto;margin:0 auto 1rem;
  outline:1px solid #bad3d3}
button,input[type=text] {font:inherit;padding:.62rem .9rem;border:1px solid #006663;border-radius:.4rem}
button {min-height:46px;font-weight:650;background:#006663;color:white;cursor:pointer}
button.alt {background:white;color:#006663}
button:hover:enabled {background:#004b4d;color:white}
button:disabled {background:#d3e2e3;color:#405769;border-color:#d3e2e3;cursor:default}
:focus-visible {outline:3px solid #1357af;outline-offset:3px}
input[type=text] {width:100%;margin:.35rem 0 .9rem;color:#102c43;font:1.35rem/1.3 monospace}
#entry label,#counter {font-weight:650}
#reading {font:700 1.4rem/1.5 monospace;overflow-wrap:anywhere;color:#005f61}
#format {color:#973821}
@media(max-width:30rem) {main {margin:0} .row button {flex:1 1 9rem}}
</style>
</head>
<body>
<main>
<header><h1>Receipt reading</h1><span>Form @FORM@</span></header>
<p id="instructions">For each receipt, copy the amount printed beside TOTAL exactly as digits with a decimal point and two cents digits, omitting the dollar sign. If you cannot read the complete amount reliably or it is missing, answer ABSTAIN. Do not infer or correct it. Treat each receipt separately.</p>
<noscript>This offline form requires JavaScript to display receipts and save your responses.</noscript>
<section id="consent">
<h2>Optional usability pilot for adults</h2>
<p>You’ll read 56 receipts at your own pace. Each reading is final once you confirm it. Closing or reloading this page clears your progress.</p>
<p>This form works offline. It collects no identifying information and uses no uploads or analytics. The response file contains only receipt IDs and your readings. You may stop at any time before sharing. The study lead receives your results only if you choose to share the file with them privately.</p>
<label><input id="agree" type="checkbox" autocomplete="off">I am at least 18 and choose to take part.</label>
<button id="start" type="button" disabled>Start reading</button>
</section>
<section id="task" hidden>
<div id="counter" role="status" aria-atomic="true"></div>
<progress id="progress" aria-label="Readings confirmed" value="0" max="56"></progress>
<img id="receipt" width="360" height="178" alt="Receipt">
<div id="entry">
<label for="amount">Amount beside TOTAL</label>
<input type="text" inputmode="decimal" id="amount" autocomplete="off" autocorrect="off"
  autocapitalize="off" spellcheck="false" aria-describedby="counter format">
<p id="format" role="alert" hidden>Enter digits, a decimal point and two cents digits, or choose ABSTAIN.</p>
<div class="row">
<button type="button" id="review">Review reading</button>
<button type="button" id="abstain" class="alt">ABSTAIN</button>
</div>
</div>
<div id="preview" hidden>
<h2 tabindex="-1" id="check">Confirm your reading of <span id="reading"></span></h2>
<div class="row">
<button type="button" id="change" class="alt">Edit reading</button>
<button type="button" id="confirm">Confirm and continue</button>
</div>
</div>
</section>
<section id="finish" hidden>
<h2 tabindex="-1" id="complete">All 56 readings confirmed</h2>
<p>Save your responses before closing this page. Sharing the file privately with the study lead is optional. Nothing is sent automatically.</p>
<button type="button" id="save">Download responses (CSV)</button>
</section>
</main>
<script>
"use strict";
const form = "@FORM@";
const images = @IMAGES@;
const byId = id => document.getElementById(id);
const amount = byId("amount");
const agree = byId("agree");
const responses = [];
let pending = "";
let stage = "consent";
let readyAt = 0;
const valid = value => /^(?:[0-9]+[.][0-9]{2}|ABSTAIN)$/.test(value);
agree.checked = false;
agree.addEventListener("change", () => {byId("start").disabled = !agree.checked});
byId("start").addEventListener("click", () => {
  if (!agree.checked || stage !== "consent") return;
  byId("consent").hidden = true;
  byId("task").hidden = false;
  showReceipt();
});
function showReceipt() {
  const i = responses.length;
  byId("progress").value = i;
  byId("counter").textContent = "Receipt " + (i+1) + " of " + images.length;
  byId("receipt").alt = "Receipt " + (i+1);
  byId("receipt").src = "data:image/png;base64," + images[i];
  amount.value = "";
  edit();
}
function edit() {
  stage = "entry";
  pending = "";
  byId("preview").hidden = true;
  byId("entry").hidden = false;
  byId("format").hidden = true;
  amount.focus();
}
function review(value) {
  if (stage !== "entry") return;
  if (!valid(value)) {
    byId("format").hidden = false;
    amount.focus();
    return;
  }
  stage = "preview";
  pending = value;
  byId("reading").textContent = value;
  byId("confirm").textContent = responses.length+1 === images.length ?
    "Confirm and finish" : "Confirm and continue";
  byId("entry").hidden = true;
  byId("preview").hidden = false;
  readyAt = performance.now() + 350;
  byId("check").focus();
}
amount.addEventListener("input", () => {byId("format").hidden = true});
amount.addEventListener("keydown", event => {
  if (event.key === "Enter" && !event.isComposing) {
    event.preventDefault();
    if (!event.repeat) review(amount.value);
  }
});
byId("review").addEventListener("click", () => review(amount.value));
byId("abstain").addEventListener("click", () => review("ABSTAIN"));
byId("change").addEventListener("click", () => {if (stage === "preview") edit()});
byId("confirm").addEventListener("click", event => {
  if (stage !== "preview" || event.detail > 1 || performance.now() < readyAt || !valid(pending)) return;
  responses.push(pending);
  pending = "";
  if (responses.length < images.length) {
    showReceipt();
    return;
  }
  stage = "finish";
  byId("task").hidden = true;
  byId("instructions").hidden = true;
  byId("finish").hidden = false;
  byId("complete").focus();
});
byId("save").addEventListener("click", () => {
  if (stage !== "finish" || responses.length !== images.length || !responses.every(valid)) return;
  const rows = responses.map((response,i) => form+"_"+String(i+1).padStart(2,"0")+","+response);
  const csv = "id,response\r\n"+rows.join("\r\n")+"\r\n";
  const url = URL.createObjectURL(new Blob([csv], {type:"text/csv;charset=utf-8"}));
  const link = document.createElement("a");
  link.href = url;
  link.download = "responses_"+form+".csv";
  document.body.appendChild(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(url), 30000);
});
</script>
</body>
</html>
"""


def build(source: Path, destination: Path) -> None:
    destination.mkdir(parents=True, exist_ok=True)
    for number in range(1, 9):
        form = f"f{number}"
        images = []
        for position in range(1, 57):
            path = source / form / f"{form}_{position:02d}.png"
            images.append(base64.b64encode(path.read_bytes()).decode("ascii"))
        html = PAGE.replace("@FORM@", form).replace("@IMAGES@", json.dumps(images))
        (destination / f"Read_{form}.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.input, args.output)
