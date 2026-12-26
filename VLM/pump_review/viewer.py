"""Standalone point viewer with depth buffering and per-component filters."""
import json,base64
import numpy as np

def render(out,xyz,ids,n,result):
    raw=np.c_[np.rint(xyz*1000),ids,n].astype("<i2").tobytes()
    page="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Go2 | Fused inspection</title>
<style>
*{box-sizing:border-box}body{background:#0b141f;color:#f5f8fc;font:15px system-ui;margin:0}
main{display:grid;grid-template-columns:1fr 310px;min-height:100vh}
aside{background:#111f2e;padding:24px}article{padding:24px;min-width:0}h1{font-size:30px;font-weight:550;margin:8px 0}
small,b{color:#74e4d7;letter-spacing:1px}p,summary{color:#adc0d3;line-height:1.55}
canvas{width:100%;height:62vh;cursor:grab;touch-action:none}
button,select{background:#20364b;color:white;padding:9px;border:0;border-radius:6px;cursor:pointer;margin:3px}
label{display:block;padding:10px 0;border-bottom:1px solid #264059;cursor:pointer}
span{display:block;font-size:12px;color:#acbdd2;margin:5px 0 0 23px}
@media(max-width:850px){main{display:block}canvas{height:45vh}}
</style>
<main><article><small>GO2 &nbsp; / &nbsp; MISSION 01 &nbsp; / &nbsp; D455</small>
<h1>Pump assembly</h1><p id="stat"></p>
<button onclick="reset(-.34,.32)">Oblique</button><button onclick="reset(0,0)">Front</button>
<button onclick="reset(0,1.5708)">Top</button><button onclick="reset(1.5708,0)">Side</button>
<button onclick="zoom*=1.2;draw()">+</button><button onclick="zoom/=1.2;draw()">−</button>
<canvas id="screen3"></canvas><p>Drag to rotate · Scroll to zoom · 10 mm voxels · Orthographic projection</p></article>
<aside><small>VISIBLE SURFACES</small><h2>Component candidates</h2>
<select id="filter"><option value="1">All views</option><option value="2">Seen in 2+ views</option><option value="3">Seen in 3 views</option></select>
<div id="parts"></div><button onclick="toggle(true)">All</button><button onclick="toggle(false)">None</button>
<p>Letters identify views where a compatible model box covers at least half the selected component samples. Geometry can be observed without a matching label.</p>
<p>Partial surfaces only. Motor, shaft and connector functions remain hypotheses.</p></aside></main>
<script>
const meta=METADATA,pts=new Int16Array(Uint8Array.from(atob('DATA64'),c=>c.charCodeAt(0)).buffer);
const cv=document.querySelector('canvas'),ctx=cv.getContext('2d'),sel=document.querySelector('select');
let yaw,pitch,zoom,buttons=[],colors=[];
for(const p of meta.parts){
 const row=document.createElement('label'),chk=document.createElement('input');chk.type='checkbox';chk.checked=true;
 buttons[p.id]=chk;colors[p.id]=p.color;chk.onchange=draw;
 row.style.color='rgb('+p.color.join(',')+')';row.append(chk,' '+p.name.replaceAll('_',' '));
 const info=document.createElement('span');info.textContent=p.cells.toLocaleString()+' cells · label: '+(p.box_coverage_ABC.map((v,i)=>v>=.5?'ABC'[i]:'').join(' ')||'—');
 row.append(info);document.querySelector('#parts').append(row)
}
function toggle(b){buttons.forEach(c=>c.checked=b);draw()}
function reset(a,b){yaw=a;pitch=b;zoom=1;draw()}
function draw(){
 const w=cv.width=Math.round(cv.clientWidth*1.5),h=cv.height=Math.round(cv.clientHeight*1.5);
 const scale=Math.min(w/3300,h/2150)*zoom,im=ctx.createImageData(w,h),depth=new Float32Array(w*h).fill(Infinity);
 const c=Math.cos(yaw),s=Math.sin(yaw),a=Math.cos(pitch),b=Math.sin(pitch),r=Math.min(7,Math.max(1,Math.round(scale*5)));
 let total=0;
 for(let i=0;i<pts.length;i+=5){
 const k=pts[i+3];if(!buttons[k].checked||pts[i+4]<+sel.value)continue;total++;
 const x=pts[i],y=pts[i+1]-500,z=pts[i+2]-540,t=x*s+y*c,d=t*a-z*b;
 const X=Math.round(w/2+scale*(x*c-y*s)),Y=Math.round(h/2-scale*(z*a+t*b));
 const col=colors[k],f=Math.min(1.12,Math.max(.55,.9-d*.0004));
 for(let j=Math.max(0,Y-r);j<=Math.min(h-1,Y+r);j++)for(let u=Math.max(0,X-r);u<=Math.min(w-1,X+r);u++){
 let m=j*w+u;if(depth[m]<=d)continue;depth[m]=d;m*=4;
 im.data[m]=col[0]*f;im.data[m+1]=col[1]*f;im.data[m+2]=col[2]*f;im.data[m+3]=255}
 }
 ctx.putImageData(im,0,0);document.querySelector('#stat').textContent=total.toLocaleString()+' / '+meta.total.toLocaleString()+' voxels selected · 3 camera positions';
}
sel.onchange=draw;cv.onpointerdown=e=>cv.setPointerCapture(e.pointerId);
cv.onpointermove=e=>{if(cv.hasPointerCapture(e.pointerId)){yaw+=e.movementX*.009;pitch-=e.movementY*.009;draw()}};
cv.onwheel=e=>{e.preventDefault();zoom=Math.max(.2,Math.min(6,zoom*Math.exp(-e.deltaY*.001)));draw()};
window.onresize=draw;reset(-.34,.32);
</script>"""
    page=page.replace("METADATA",json.dumps(result)).replace("DATA64",base64.b64encode(raw).decode())
    (out/"viewer.html").write_text(page,encoding="utf8")

