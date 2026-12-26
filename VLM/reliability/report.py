import base64
import json
from sample import OUT, SRC


def render(result):
    pics={k:base64.b64encode((SRC/(k+".png")).read_bytes()).decode() for k in result["runs"][0]["votes"]}
    page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Go2 • Reliability lab</title><style>
*{box-sizing:border-box}body{margin:auto;max-width:1120px;padding:4%;font:16px/1.5 system-ui;color:#172c3c;background:#f4f6f7}
header{background:#102e3e;color:white;padding:28px;border-radius:12px}h1{font-size:clamp(25px,4vw,40px);margin:8px 0}header small{color:#8fddcc;letter-spacing:2px}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}article,details{background:white;padding:16px;border:1px solid #dae2e5;border-radius:9px}
strong{font-size:29px;display:block;color:#07695e}select{font:inherit;padding:8px;background:white;border-radius:6px}table{width:100%;border-collapse:collapse;background:white}td,th{padding:9px;text-align:left;border-bottom:1px solid #dae2e5;white-space:nowrap}th{font-size:13px;background:#dce7ea}
div{overflow:auto}img{width:100px;height:53px;object-fit:contain;background:#132936;vertical-align:middle}tr.flag{background:#fff1d2}small{color:#46606e}summary{cursor:pointer}h2{margin-bottom:8px}meter{width:65px}
</style><header><small>GO2 / OFFLINE · QWEN3-VL 4B</small><h1>When should we ask for another view?</h1>
17 images · 1 archived response and 2 fresh trials per image · 4 simulated pumps</header>
<p><label>Minimum agreeing ID votes <select id="level"><option value="0">1 of 3</option><option value="1" selected>2 of 3 · primary</option><option value="2">3 of 3</option></select></label></p>
<section id="cards"></section>
<p>Support measures agreement across decoding settings. It is not a calibrated probability. Conflicting IDs require review at every threshold. A match needs two distinct source views.</p>
<h2>Identity by pump</h2><div id="assets"></div>
<p><small>One versus rest across 17 inputs. Withheld readable IDs count as misses. A rejected negative counts as a true negative even if inference failed. See failures below.</small></p>
<h2>Response quality</h2><div id="protocol"></div><p>Archived generation used temperature 0 and 3000 tokens maximum. New calls used 0.4 and 1024 tokens with two seeds. The effect of either setting alone cannot be isolated.</p>
<h2>Evidence and uncertainty</h2><p>Amber rows need attention. Zero entropy can also mean repeated failure. The first eight inputs are localized plates. Reduced and partial inputs reuse their source cameras. The wall is one Go2 frame.</p>
<div id="views"></div><h2>Automatic decisions</h2><p id="actions"></p>
<details><summary>Inspect all 40 combinations</summary><div id="cases"></div></details>
<h2>Synthetic stress tests</h2><p>These injected patterns are excluded from measured results. Even a unanimous pair can be wrong if both views share the same systematic error.</p><div id="synthetic"></div>
<p>These are correlated checks on an existing scene. No movement, fault diagnosis, or live inspection completion was tested.</p>
<script>
const data=DATASET,pics=PICTURES,$=id=>document.getElementById(id);
function table(id,head,rows){
 const t=document.createElement('table');
 for(const [cells,bad] of [[head,false],...rows]){
  const r=t.insertRow();if(bad)r.className='flag';
  for(const x of cells){const c=document.createElement(cells===head?'th':'td');if(x instanceof Node)c.append(x);else c.textContent=x??'—';r.append(c)}
 }$(id).replaceChildren(t)
}
const pct=x=>x==null?'—':(100*x).toFixed(1)+'%';
function update(){
 const s=data.runs[+$('level').value];
 $('cards').replaceChildren();
 for(const [n,k] of [[s.accepted+'/17','Accepted IDs'],[s.correct_readable+'/12','Correct readable IDs'],[s.passed+'/40','Policy checks passed'],[s.false_matches,'False pair matches']]){
 const a=document.createElement('article'),b=document.createElement('strong');b.textContent=n;a.append(b,k);$('cards').append(a)}
 table('assets',['ID','TP','FP','FN','TN','Precision','Recall','F1'],Object.entries(s.per_asset).map(([k,v])=>[[k,v.tp,v.fp,v.fn,v.tn,pct(v.precision),pct(v.recall),pct(v.f1)],v.fp+v.fn>0]));
 table('protocol',['Protocol','Calls','Correct readable','UNKNOWN','Invalid','Errors','Unsupported ID'],Object.entries(data.protocols).map(([k,v])=>[[k,v.n,v.exact+'/'+v.readable,v.unknown,v.invalid,v.errors,v.unsupported]]));
 table('views',['Input','Image','Expected','Archive','71','173','Support','Bits','Accepted'],Object.entries(s.votes).map(([k,v])=>{
 const im=new Image();im.src='data:image/png;base64,'+pics[k];im.alt=k;
 return [[k,im,v.expected,...v.states,pct(v.support),v.entropy_bits.toFixed(2),v.tag],!v.tag||v.unsupported.length>0||v.support<1]}));
 $('actions').textContent=Object.entries(s.decisions).map(([k,v])=>k+' '+v).join(' · ');
 table('synthetic',['Injected fault','Decision'],data.synthetic.filter(v=>v.threshold===s.threshold).map(v=>[[v.case,v.action],v.case.startsWith('same incorrect')]));
 table('cases',['Scenario','First','Second','Target','Expected','Decision'],s.checks.map(v=>[[v.group,v.a,v.b,v.target,v.expected,v.action],!v.passed]));
}
$('level').onchange=update;update();
</script></html>"""
    (OUT/"index.html").write_text(page.replace("DATASET",json.dumps(result)).replace("PICTURES",json.dumps(pics)),encoding="utf-8")
