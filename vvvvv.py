# مختبر الكيمياء: واجهة Streamlit
# البيانات تُقرأ كما هي من lab_data.py (كودك الأصلي)، والواجهة تعمل داخل المتصفح.
import json
from pathlib import Path

import streamlit as st

st.set_page_config(page_title="مختبر الكيمياء", page_icon="🧪", layout="wide")

MARKER = "الواجهة (PySide6)"

CONDITIONS = {
    "Haber": (400, ["catalyst", "pressure"], False), "Contact": (450, ["catalyst"], False),
    "Ostwald": (850, ["catalyst"], False), "Hydrogenation": (150, ["catalyst"], False),
    "Steam reforming": (800, ["catalyst"], False), "Water-gas": (350, ["catalyst"], False),
    "Hydration of ethylene": (300, ["catalyst", "pressure"], False),
    "Methane chlorination": (-273, ["light"], False), "Hydrogen chloride": (-273, ["light"], False),
    "Blast furnace": (900, [], False), "Thermite": (1300, [], True), "thermite": (1300, [], True),
    "Water formation": (500, [], True), "Methane combustion": (580, [], True),
    "Carbon combustion": (700, [], True), "Sulfur burning": (250, [], True),
    "Magnesium burning": (470, [], True), "Rusting": (20, [], False), "Ester": (60, ["catalyst"], False),
}
NEEDS_AR = {"catalyst": "عامل حفاز", "pressure": "ضغط عالي", "light": "ضوء UV"}


@st.cache_data
def load_payload():
    path = Path(__file__).with_name("lab_data.py")
    if not path.exists():
        return None
    code = path.read_text(encoding="utf-8").split(MARKER)[0]
    d = {"__name__": "lab_data"}
    exec(compile(code, str(path), "exec"), d)

    def condition(name):
        if "(atoms)" in name:
            return (-273, [], False)
        for key, value in CONDITIONS.items():
            if key in name:
                return value
        return (300, [], True) if d["BURN_RE"].search(name) else (-273, [], False)

    rules = []
    for r in d["ALL_RXN"]:
        name, a, ca, b, cb, prods = r
        t, extra, flame = condition(name)
        parts = [f"{t}°C أو أكثر" + (" (أو لهب)" if flame else "")] if t > -273 else []
        need = " + ".join(parts + [NEEDS_AR[e] for e in extra]) or "يصير بحرارة الغرفة"
        rules.append({"name": name, "A": a, "ca": ca, "B": b, "cb": cb, "prods": prods,
                      "t": t, "extra": extra, "flame": flame, "need": need,
                      "burn": bool(d["BURN_RE"].search(name))})

    species = d["SPECIES"]
    return {
        "rules": rules,
        "guide": d["GUIDE"],
        "cats": list(d["CATEGORIES"]),
        "dock": d["DOCK"],
        "safe": d["SAFE_NOTE"],
        "species": {s: {
            "color": d["COLOR"][s], "phase": d["PHASE"][s], "info": d["INFO"][s],
            "counts": d["_counts"](s), "ar": d["ar_species"](s),
            "light": s in d["LIGHT_GASES"], "heavy": s in d["HEAVY_GASES"],
            "simple": bool(d["SIMPLE"].fullmatch(s)),
        } for s in species},
        "z": d["ZMAP"], "mass": d["AMAS"],
    }


HTML = r"""<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans+Arabic:wght@400;600;700&display=swap" rel="stylesheet">
<style>
:root{--bg:#10141c;--panel:#181e29;--line:#2c3547;--ink:#eef1f7;--mute:#9aa6bd;--teal:#5eead4}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:14px 'IBM Plex Sans Arabic','Segoe UI',sans-serif;padding:8px}
button,select,input{font:inherit;color:var(--ink);background:#252c3c;border:1px solid var(--line);border-radius:8px;padding:6px 10px}
button{cursor:pointer}button:hover{border-color:var(--teal)}button.on{background:#0f766e;border-color:var(--teal)}
button:disabled{opacity:.3;cursor:default}:focus-visible{outline:2px solid var(--teal)}
header,.row{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
h1{font-size:21px;color:var(--teal);margin:0 6px}header .sp{flex:1}
fieldset{border:1px solid var(--line);border-radius:12px;background:var(--panel);margin:0}
legend{color:#a5b4fc;font-weight:700}
.controls{display:grid;grid-template-columns:1.2fr 1.4fr 1fr;gap:8px;margin:8px 0}
.controls label{display:inline-flex;align-items:center;gap:5px}input[type=range]{padding:0;width:100px;accent-color:var(--teal)}
main{display:grid;grid-template-columns:270px minmax(0,1fr) 270px;gap:8px;align-items:start}
.col{display:flex;flex-direction:column;gap:8px;min-width:0}
.box{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:8px}
canvas{display:block;width:100%;border-radius:12px;touch-action:none}
#lab{height:560px;cursor:crosshair}#mol{height:260px;cursor:grab}
#chips{display:grid;grid-template-columns:repeat(auto-fill,minmax(58px,1fr));gap:4px;max-height:260px;overflow:auto}
#chips button{direction:ltr;font-weight:700;padding:6px 2px;overflow:hidden}
#info{max-height:560px;overflow:auto}#log{height:150px;overflow:auto;font-size:13px}
.card{border-radius:8px;padding:8px;margin-top:6px;overflow-wrap:anywhere}
#safety{border-radius:8px;padding:6px;text-align:center;font-weight:700;color:#08101c}
#glist{max-height:220px;overflow:auto;margin-top:6px}
#glist button{display:block;width:100%;text-align:right;margin-bottom:4px}
.eq{direction:ltr;color:var(--mute);text-align:left}
@media(max-width:900px){main,.controls{grid-template-columns:1fr}#lab{height:520px}}
</style></head><body>
<header><h1>🧪 مختبر الكيمياء</h1><b id="badge" class="box"></b><span id="total"></span><span class="sp"></span>
<button id="pause">⏸ إيقاف</button><button id="clear">🗑 امسح الكل</button><button id="erase">✂️ حذف مادة</button>
<button id="view" class="on">التبديل إلى 2D</button><button id="funnel">⚱️ قمع ودورق</button>
<button id="full">⛶ ملء الشاشة</button></header>
<div class="controls">
<fieldset><legend>🌡️ الحرارة</legend><div class="row"><input id="temp" type="range" min="-273" max="1500" value="25" style="flex:1">
<input id="deg" type="number" min="-273" max="1500" value="25" style="width:85px">°C</div>
<div class="row" id="presets"></div></fieldset>
<fieldset><legend>🎛️ الحركة والإضافة</legend><div class="row">
<label>السرعة<input id="speed" type="range" max="300" value="100"></label>
<label>الجاذبية<input id="grav" type="range" max="200" value="100"></label>
<label>التيار<input id="cur" type="range" max="100" value="40"></label>
<label>العدد<input id="count" type="number" min="1" max="300" value="1" style="width:70px"></label>
<label>الصلب<select id="shape"><option value="0">حجر</option><option value="1">مكعب</option></select></label>
<button id="elec">⚡ كهرباء</button></div></fieldset>
<fieldset><legend>⚗️ ظروف التفاعل</legend><div class="row">
<button id="flame">🔥 لهب</button><button id="catalyst">⚗️ حفاز</button><button id="pressure">🗜️ ضغط</button><button id="light">💡 ضوء UV</button></div></fieldset>
</div>
<main>
<div class="col"><div id="safety"></div><div id="info" class="box"></div><div id="log" class="box"></div></div>
<div class="col">
<button id="gbtn"></button>
<div id="guide" class="box" hidden><div class="row"><input id="gq" placeholder="ابحث، ثم اضغط التفاعل لتجربته" style="flex:1"><select id="gcat"></select></div><div id="glist"></div></div>
<canvas id="lab"></canvas>
<div style="color:var(--mute)">اضغط في المختبر لإضافة المادة، واسحب أي مادة لتحريكها أو دمجها. للحذف: الزر الأيمن أو «حذف مادة».</div>
<div class="row"><select id="tabs"></select><input id="search" placeholder="ابحث بالرمز" style="flex:1"></div>
<div id="chips"></div></div>
<div class="col"><canvas id="mol"></canvas><div id="stats" class="box"></div></div>
</main>
<script>
const D=__DATA__, S=D.species, $=id=>document.getElementById(id);
const MAXU=300, MAXV=1000, TAU=Math.PI*2, STATE={s:"صلب",l:"سائل",g:"غاز"};
let parts=[], flashes=[], known=new Set(), current="H", paused=false, view3d=true, erasing=false, drag=null, press=null;
let toast="", toastT=0, warned={}, wiki={};
const on={funnel:false,elec:false,flame:false,catalyst:false,pressure:false,light:false};
const PAIRS={}; const key=(a,b)=>[a,b].sort().join("|");
D.rules.forEach(r=>(PAIRS[key(r.A,r.B)]??=[]).push(r));
const val=id=>+$(id).value, esc=t=>String(t).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const phaseOf=(s,t)=>t<S[s].phase[0]?"s":t<S[s].phase[1]?"l":"g";
const radius=p=>Math.min(100,{s:20,l:9,g:13}[p.st]*Math.cbrt(p.vol));
function mk(s,x,y,vx=0,vy=0){return{s,x,y,vx,vy,vol:1,dead:false,seed:Math.random()*6,st:phaseOf(s,val("temp"))}}
function rgb(h){const n=parseInt(h.slice(1),16);return[n>>16&255,n>>8&255,n&255]}
function shade(h,k){const t=k<0?0:255,f=Math.abs(k);return"#"+rgb(h).map(v=>Math.round(v+(t-v)*f).toString(16).padStart(2,"0")).join("")}
const textOn=h=>{const[r,g,b]=rgb(h);return .299*r+.587*g+.114*b>140?"#0b1020":"#ffffff"};
function say(t){const d=document.createElement("div");d.dir="auto";d.textContent=t;$("log").append(d);
 while($("log").children.length>100)$("log").firstChild.remove();$("log").scrollTop=1e9}
function add(s,x,y,n){n=Math.min(n,MAXU-parts.length);if(n<=0){say("المختبر مليان، امسح شي عشان تكمل.");return}
 const cols=Math.max(1,Math.ceil(Math.sqrt(n)));
 for(let k=0;k<n;k++)parts.push(mk(s,x+(k%cols-cols/2)*22+Math.random(),y-Math.floor(k/cols)*22))}

/* ---------- الفيزياء والتفاعلات ---------- */
const lab=$("lab"); let W=600,H=560;
function fit(c){const d=devicePixelRatio||1,w=c.clientWidth,h=c.clientHeight;
 if(c.width!==Math.round(w*d)||c.height!==Math.round(h*d)){c.width=Math.round(w*d);c.height=Math.round(h*d)}
 const q=c.getContext("2d");q.setTransform(d,0,0,d,0,0);return[q,w,h]}
function glass(){const c=W/2,f=H-26;return[[c-130,f-450,c-30,f-340],[c+130,f-450,c+30,f-340],[c-30,f-340,c-30,f-290],[c+30,f-340,c+30,f-290],
 [c-45,f-230,c-45,f-180],[c+45,f-230,c+45,f-180],[c-45,f-180,c-140,f],[c+45,f-180,c+140,f],[c-140,f,c+140,f]]}
function step(dt){const floor=H-26,t=val("temp"),g=val("grav")/100,heat=(t-25)/100;
 for(const p of parts){p.st=phaseOf(p.s,t);
  if(p!==drag){if(p.st==="g"){const lift=S[p.s].light?-14:S[p.s].heavy?4:0,kick=600*Math.max(.15,1+heat)*dt;
     p.vx=(p.vx+(Math.random()-.5)*kick)*.98;p.vy=(p.vy+(Math.random()-.5)*kick+lift*g*dt)*.98;
     const v=Math.hypot(p.vx,p.vy);if(v>80){p.vx*=80/v;p.vy*=80/v}}
   else{p.vy+=900*g*dt;p.vx*=.99}
   p.x+=p.vx*dt;p.y+=p.vy*dt}
  const r=radius(p);
  if(on.funnel&&p.st!=="g"&&p!==drag)for(const[x1,y1,x2,y2]of glass()){const dx=x2-x1,dy=y2-y1,
     k=Math.max(0,Math.min(1,((p.x-x1)*dx+(p.y-y1)*dy)/(dx*dx+dy*dy))),ox=p.x-x1-k*dx,oy=p.y-y1-k*dy,d=Math.hypot(ox,oy),lim=Math.min(r,22);
    if(d>0&&d<lim){const nx=ox/d,ny=oy/d;p.x+=nx*(lim-d);p.y+=ny*(lim-d);const vn=Math.min(0,p.vx*nx+p.vy*ny);p.vx-=vn*nx;p.vy-=vn*ny}}
  if(p.x<r||p.x>W-r)p.vx*=-.4; if(p.y<r)p.vy*=-.4;
  if(p.y>floor-r){p.vy=-p.vy*.2;p.vx*=.9}
  p.x=Math.max(r,Math.min(W-r,p.x));p.y=Math.max(r,Math.min(floor-r,p.y))}
 interact(heat); if(on.elec)electrolysis(dt); parts=parts.filter(p=>!p.dead)}
function interact(heat){const grid=new Map(),cell=Math.max(64,2*parts.reduce((m,p)=>Math.max(m,radius(p)),20)+12);
 for(const p of [...parts]){const gx=Math.floor(p.x/cell),gy=Math.floor(p.y/cell);
  for(let i=-1;i<2;i++)for(let j=-1;j<2;j++)for(const q of grid.get((gx+i)+","+(gy+j))||[])pair(q,p,heat);
  const k=gx+","+gy;(grid.get(k)||grid.set(k,[]).get(k)).push(p)}}
function pair(a,b,heat){if(a.dead||b.dead)return;
 const dx=b.x-a.x,dy=b.y-a.y,d=Math.hypot(dx,dy)||.01,R=radius(a)+radius(b);if(d>R+4)return;
 if(a.s===b.s&&a.st==="l"&&b.st==="l"&&a.vol+b.vol<=MAXV){const n=a.vol+b.vol;a.x=(a.x*a.vol+b.x*b.vol)/n;a.y=(a.y*a.vol+b.y*b.vol)/n;a.vol=n;b.dead=true;if(drag===b)drag=a;return}
 if(PAIRS[key(a.s,b.s)]){const fast=Math.hypot(b.vx-a.vx,b.vy-a.vy)>70||drag===a||drag===b,rate=heat>=0?1+8*heat:Math.max(.02,1+heat);
  if(Math.random()<(fast?1:.02)*rate&&react(a,b))return}
 if(d<R&&a.st!=="g"&&b.st!=="g"){const push=(R-d)/2,nx=dx/d,ny=dy/d;
  for(const[p,s]of[[a,-1],[b,1]])if(p!==drag){p.x+=s*nx*push;p.y+=s*ny*push;p.vx*=.9;p.vy*=.9}}}
function react(a,b){const mx=(a.x+b.x)/2,my=(a.y+b.y)/2,lim=100+radius(a)+radius(b),dist=q=>Math.hypot(q.x-mx,q.y-my);
 const near=parts.filter(q=>!q.dead&&dist(q)<lim).sort((p,q)=>dist(p)-dist(q));
 for(const r of PAIRS[key(a.s,b.s)]){
  if(!((val("temp")>=r.t||(r.flame&&on.flame))&&r.extra.every(e=>on[e]))){
   if(Date.now()-(warned[r.name]||0)>8000){warned[r.name]=Date.now();say(`🔒 ${r.name} يحتاج: ${r.need}`)}continue}
  const need={};need[r.A]=r.ca;need[r.B]=(need[r.B]||0)+r.cb;
  if(Object.entries(need).some(([s,n])=>near.reduce((t,q)=>t+(q.s===s?q.vol:0),0)<n))continue;
  for(let[s,n]of Object.entries(need))for(const q of near)if(q.s===s&&n>0){const u=Math.min(q.vol,n);q.vol-=u;n-=u;q.dead=q.vol<=0}
  for(const[s,n]of r.prods){for(let i=0;i<n;i++)parts.push(mk(s,mx+Math.random()*50-25,my+Math.random()*50-25));discover(s)}
  flashes.push([mx,my,0]);
  const side=(n,s)=>n>1?n+" "+s:s;
  say(`${r.burn?"🔥":"•"} ${r.name}: ${side(r.ca,r.A)} + ${side(r.cb,r.B)} ⟶ ${r.prods.map(([s,n])=>side(n,s)).join(" + ")}`);
  return true}
 return false}
function electrolysis(dt){for(const p of [...parts])if(p.s==="H2O"&&p.st==="l"&&p.vol>=2&&!p.dead&&(p.x<80||p.x>W-80)&&Math.random()<val("cur")/100*1.2*dt){
  p.vol-=2;p.dead=p.vol<=0;for(const[s,o]of[["H2",-14],["H2",14],["O2",0]]){parts.push(mk(s,p.x+o,p.y-radius(p)-14,o*2,-50));discover(s)}}}
function discover(s){if(known.has(s)||S[s].simple)return;known.add(s);say(`🎉 مبروك، تعلمت شي جديد: ${s} ${S[s].ar}`);
 toast=`🎉 اكتشفت: ${s}  ${S[s].ar}`;toastT=4;if(D.dock[val("tabs")].k==="compound")chips()}

/* ---------- الرسم ---------- */
const molCache={};
function molecule(f){if(molCache[f])return molCache[f];const n=S[f].counts,atoms=Object.entries(n).flatMap(([e,k])=>Array(k).fill(e)).slice(0,30);
 let e0=n.C?"C":Object.keys(n).filter(e=>e!=="H").sort((a,b)=>n[a]-n[b])[0]||atoms[0];
 let hubs=atoms.map((e,i)=>e===e0?i:-1).filter(i=>i>=0);if(!n.C)hubs=hubs.slice(0,1);
 const pos=atoms.map(()=>[0,0,0]),bonds=[];
 hubs.forEach((i,k)=>{pos[i]=[(k-(hubs.length-1)/2)*1.1,hubs.length>1?.25*(k%2?-1:1):0,0];if(k)bonds.push([hubs[k-1],i])});
 const rest=atoms.map((_,i)=>i).filter(i=>!hubs.includes(i)).sort((a,b)=>(atoms[a]==="H")-(atoms[b]==="H")),ox=[];
 rest.forEach((i,k)=>{let host=hubs[k%hubs.length];if(atoms[i]==="H"&&ox.length)host=ox.shift();else if(atoms[i]==="O"&&atoms[hubs[0]]!=="O")ox.push(i);
  const a=k*2.39996,y=1-2*(k+.5)/rest.length,h=Math.sqrt(Math.max(0,1-y*y)),v=[Math.cos(a)*h,y,Math.sin(a)*h];pos[i]=pos[host].map((c,j)=>c+v[j]);bonds.push([host,i])});
 const mid=[0,1,2].map(j=>pos.reduce((t,v)=>t+v[j],0)/atoms.length);
 return molCache[f]={atoms,pos:pos.map(v=>v.map((c,j)=>c-mid[j])),bonds}}
function disc(q,x,y,r,c){q.beginPath();q.arc(x,y,Math.max(0,r),0,TAU);q.fillStyle=c;q.fill()}
function ball(q,x,y,r,c){const g=q.createRadialGradient(x-r*.3,y-r*.3,0,x-r*.3,y-r*.3,r*1.5);g.addColorStop(0,shade(c,.4));g.addColorStop(1,shade(c,-.4));disc(q,x,y,r,g)}
function text(q,t,x,y,c,size){q.fillStyle=c;q.font=`700 ${Math.max(8,size)}px 'IBM Plex Sans Arabic',sans-serif`;q.textAlign="center";q.textBaseline="middle";q.direction="ltr";q.fillText(t,x,y)}
function line(q,a,b,c,w){q.beginPath();q.moveTo(...a);q.lineTo(...b);q.strokeStyle=c;q.lineWidth=w;q.stroke()}
function drawMol(q,f,cx,cy,size,ang,tilt){const m=molecule(f),flat=!view3d;if(flat)ang=tilt=0;
 const span=Math.max(.5,...m.pos.map(v=>Math.hypot(...v)))+.5,u=size/span;
 const pts=m.pos.map(([x,y,z],i)=>{[x,z]=[x*Math.cos(ang)+z*Math.sin(ang),z*Math.cos(ang)-x*Math.sin(ang)];
  [y,z]=[y*Math.cos(tilt)-z*Math.sin(tilt),y*Math.sin(tilt)+z*Math.cos(tilt)];const k=flat?1:5/(5-z/span);return{x:cx+x*u*k,y:cy+y*u*k,z,k,e:m.atoms[i]}});
 for(const[a,b]of m.bonds)line(q,[pts[a].x,pts[a].y],[pts[b].x,pts[b].y],"#c9d3ea",Math.max(2,u*.13));
 for(const p of [...pts].sort((a,b)=>a.z-b.z)){const r=u*p.k*(p.e==="H"?.28:.4),c={H:"#f5f7fa",O:"#ff5a5a",C:"#5b6575",N:"#4f7dff"}[p.e]||S[p.e]?.color||"#b0bec5";
  flat?disc(q,p.x,p.y,r,c):ball(q,p.x,p.y,r,c);if(r>7)text(q,p.e,p.x,p.y,textOn(c),r*.7)}}
let spin=0;
function draw(){const[q]=fit(lab),t=val("temp");
 q.fillStyle="#11141d";q.fillRect(0,0,W,H);
 for(let x=0;x<W;x+=40)line(q,[x,0],[x,H],"#7896dc19",1);for(let y=0;y<H;y+=40)line(q,[0,y],[W,y],"#7896dc19",1);
 if(view3d){const L=W*.1,R=W*.9,T=H*.08,B=H-110,poly=(c,...a)=>{q.beginPath();a.forEach(p=>q.lineTo(...p));q.closePath();q.fillStyle=c;q.fill();q.strokeStyle="#33487e";q.lineWidth=1;q.stroke()};
  poly("#141824",[0,0],[L,T],[L,B],[0,H]);poly("#141824",[W,0],[R,T],[R,B],[W,H]);poly("#1b2130",[L,T],[R,T],[R,B],[L,B]);poly("#232a3d",[L,B],[R,B],[W,H],[0,H]);
  for(let i=0;i<11;i++){const x=L+(R-L)*i/10;line(q,[x,B],[W*i/10,H],"#78a0ff2d",1);line(q,[x,T],[x,B],"#78a0ff2d",1)}}
 if(t!==25){const a=Math.min(1,Math.abs(t-25)/100)*.27;q.fillStyle=t>25?`rgba(255,40,20,${a})`:`rgba(40,120,255,${a})`;q.fillRect(0,0,W,H)}
 if(!view3d){q.fillStyle="#2a3553";q.fillRect(0,H-26,W,26)}
 if(on.elec)for(const[x,c,s]of[[6,"#3d8bff","−"],[W-18,"#ff5a4a","+"]]){q.fillStyle=c;q.fillRect(x,H-276,12,250);text(q,s,x+6,H-290,"#fff",20)}
 for(const p of parts){const r=radius(p),c=p.s==="H2O"&&p.st==="l"?"#32a8ff":p.s==="H2O"&&p.st==="s"?"#bfe9ff":S[p.s].color;
  const label=p.vol===1?p.s:`${p.s} ×${p.vol}`,cube=val("shape")===1;
  if(view3d&&p.st!=="g"){const k=Math.max(.35,1-(H-26-p.y-r)/H);q.beginPath();q.ellipse(p.x,H-24,r*k*1.2,r*k*.3,0,0,TAU);q.fillStyle=`rgba(0,0,0,${.43*k})`;q.fill()}
  if(view3d&&molecule(p.s).atoms.length>1){if(p.st!=="s"){disc(q,p.x,p.y,r*1.3,c+"3c");q.strokeStyle=c;q.lineWidth=1;q.stroke()}
   drawMol(q,p.s,p.x,p.y,r*1.2,spin+p.seed,.4);text(q,label,p.x,p.y+r+10,"#fff",12);continue}
  if(p.st==="g"){disc(q,p.x,p.y,r,c+"46");q.strokeStyle=c;q.lineWidth=1.5;q.stroke()}
  else if(p.st==="l")ball(q,p.x,p.y,r,c);
  else{q.beginPath();if(cube)q.rect(p.x-r,p.y-r,2*r,2*r);else for(let i=0;i<11;i++){const k=r*(.9+.15*Math.sin(i*2.7+p.seed));q.lineTo(p.x+k*Math.cos(i*TAU/11),p.y+k*Math.sin(i*TAU/11))}
   q.closePath();q.fillStyle=c;q.fill()}
  if(r>=9)text(q,label,p.x,p.y,p.st==="g"?"#fff":textOn(c),Math.min(22,r*.5))}
 if(on.funnel)for(const[a,b,c,d]of glass()){q.lineCap="round";line(q,[a,b],[c,d],"#bee1ffbe",4)}
 if(on.flame)text(q,"🔥🔥",W/2,H-13,"#ffb74d",18);
 for(const[x,y,a]of flashes){q.beginPath();q.arc(x,y,10+a*40,0,TAU);q.strokeStyle=`rgba(255,170,60,${Math.max(0,1-a)})`;q.lineWidth=3;q.stroke()}
 if(toastT>0){q.fillStyle="#0e1830f0";q.fillRect(W-Math.min(320,W)-6,12,Math.min(320,W),48);text(q,toast,W-Math.min(320,W)/2-6,36,"#8fe6a8",13)}}

/* ---------- المجسم الدوار ---------- */
const molC=$("mol");let ang=0,tilt=.35,zoom=1,last=null;
function drawSide(){const[q,w,h]=fit(molC);q.fillStyle="#111a3a";q.fillRect(0,0,w,h);
 const atoms=Object.entries(S[current].counts).flatMap(([e,n])=>Array(n).fill(e));
 if(atoms.length>1){drawMol(q,current,w/2,h/2,100*zoom,ang,tilt);return}
 const e=atoms[0],z=D.z[e],n=Math.min(z,30)+Math.min(D.mass[e]-z,30),items=[];
 for(let i=0;i<n;i++){const y=n===1?0:1-2*i/(n-1),k=Math.sqrt(Math.max(0,1-y*y)),a=i*2.39996;items.push([Math.cos(a)*k*18,y*18,Math.sin(a)*k*18,7,i%2?"#9aa6c9":"#ff5f6d"])}
 let left=z,sh=0;for(const cap of[2,8,8,18,18,32,32]){const m=Math.min(cap,left),R=40+sh*12;
  for(let i=0;i<m;i++){const a=i*TAU/m+ang*3/(sh+1);items.push([R*Math.cos(a),R*Math.sin(a)*.8,R*Math.sin(a)*.5,4,"#5ef0ff"])}left-=m;sh++;if(left<=0)break}
 const A=view3d?ang:0,B=view3d?tilt:0,sc=zoom*Math.min(1,130/(40+sh*12));
 items.map(([x,y,z,r,c])=>{[x,z]=[x*Math.cos(A)+z*Math.sin(A),z*Math.cos(A)-x*Math.sin(A)];[y,z]=[y*Math.cos(B)-z*Math.sin(B),y*Math.sin(B)+z*Math.cos(B)];
  const f=sc*400/(400-z);return[x*f,y*f,z,r*f,c]}).sort((a,b)=>a[2]-b[2]).forEach(([x,y,,r,c])=>ball(q,w/2+x,h/2+y,r,c))}
molC.onpointerdown=e=>{last=[e.clientX,e.clientY];molC.setPointerCapture(e.pointerId)};
molC.onpointermove=e=>{if(!last)return;ang+=(e.clientX-last[0])*.01;tilt=Math.max(-1.4,Math.min(1.4,tilt-(e.clientY-last[1])*.01));last=[e.clientX,e.clientY]};
molC.onpointerup=molC.onpointercancel=()=>last=null;
molC.addEventListener("wheel",e=>{e.preventDefault();zoom=Math.max(.5,Math.min(2.5,zoom*(e.deltaY<0?1.1:.9)))},{passive:false});

/* ---------- المعلومات والقوائم ---------- */
const card=(title,color,rows)=>`<div class="card" style="background:${color}"><b>${title}</b>${rows.map(x=>`<div dir="auto">• ${esc(x)}</div>`).join("")}</div>`;
function select(s){current=s;const d=S[s].info,t=val("temp"),[mp,bp]=S[s].phase,c=S[s].color;
 $("badge").textContent=`${s} : ${STATE[phaseOf(s,t)]}`;
 const rx=D.rules.filter(r=>r.A===s||r.B===s).slice(0,4),w=wiki[s];
 $("info").innerHTML=(w?.img?`<img src="${esc(w.img)}" alt="" style="width:100%;height:170px;object-fit:contain">`:"")+
 `<div class="card" style="background:${c};color:${textOn(c)};text-align:center"><div style="font-size:30px;font-weight:700" dir="ltr">${s}</div>${esc(d.ar||"")}<div>${esc(d.cat)}</div></div>`+
 card("🌡️ الحالة","#16244a",[`الآن: ${STATE[phaseOf(s,t)]}`,`ينصهر: ${mp}°C`,`يغلي: ${bp}°C`])+
 (d.fact?card("💡 هل تعلم؟","#3a2d5c",[d.fact]):"")+card("✅ الفوائد","#12382c",d.uses||["لا توجد بيانات بعد"])+
 card("⚠️ المخاطر","#44201f",d.hazards||[D.safe])+(rx.length?card("🔬 جرّب تفاعلاتها","#232a3d",rx.map(r=>`${r.name}: ${r.need}`)):"")+
 (w?.text?`<p>${esc(w.text)}</p>`:"");
 const n=Object.entries(S[s].counts),sum=f=>n.reduce((a,[e,k])=>a+f(e)*k,0),pr=sum(e=>D.z[e]),m=sum(e=>D.mass[e]);
 $("stats").innerHTML=`<h3 style="margin:0">${esc(d.ar||s)} (${s})</h3>عدد الذرات: ${sum(()=>1)}<br>البروتونات: ${pr}<br>الإلكترونات: ${pr}<br>النيوترونات (تقريباً): ${m-pr}<br>الكتلة التقريبية: ${m}`;
 if(d.wiki&&!w){wiki[s]={};fetch("https://ar.wikipedia.org/api/rest_v1/page/summary/"+encodeURIComponent(d.wiki)).then(r=>r.ok?r.json():null).then(j=>{
   if(!j)return;wiki[s]={text:j.extract,img:j.thumbnail?.source};if(current===s)select(s)}).catch(()=>{})}}
function chips(){const g=D.dock[val("tabs")],q=$("search").value.trim().toLowerCase();$("chips").replaceChildren(...g.items.filter(s=>s.toLowerCase().includes(q)).map(s=>{
  const b=document.createElement("button");b.textContent=s;b.title=S[s].ar;
  if(g.k==="compound"&&!known.has(s))b.disabled=true;else{b.style.background=S[s].color;b.style.color=textOn(S[s].color);b.onclick=()=>select(s)}return b}))}
function guide(){const q=$("gq").value.trim(),cat=$("gcat").value;$("glist").replaceChildren(...D.guide.map((g,i)=>[g,D.rules[i]]).filter(([g])=>(!cat||g.cat===cat)&&(g.ar+g.eq).includes(q)).map(([g,r])=>{
  const b=document.createElement("button");b.innerHTML=`${esc(g.ar)}<div class="eq">${esc(g.eq)}</div>`;b.onclick=()=>{setTemp(Math.max(25,r.t));
   for(const k of["flame","catalyst","pressure","light"])toggle(k,r.extra.includes(k));say("المتطلبات: "+r.need);add(r.A,W*.45,H-80,r.ca);add(r.B,W*.55,H-80,r.cb)};return b}))}

/* ---------- التحكم ---------- */
function toggle(k,v=!on[k]){on[k]=v;$(k).classList.toggle("on",v)}
Object.keys(on).forEach(k=>$(k).onclick=()=>toggle(k));
function setTemp(v){v=Math.max(-273,Math.min(1500,Math.round(v)||0));$("temp").value=$("deg").value=v;select(current)}
$("temp").oninput=()=>setTemp(val("temp"));$("deg").onchange=()=>setTemp(val("deg"));
for(const[n,v]of[["❄️ تجميد",-50],["🏠 الغرفة",25],["🔥 تسخين",600],["🌋 أقصى",1500]]){const b=document.createElement("button");b.textContent=n;b.onclick=()=>setTemp(v);$("presets").append(b)}
const doPause=()=>{paused=!paused;$("pause").textContent=paused?"▶ تشغيل":"⏸ إيقاف"};
const doClear=()=>{parts=[];drag=null;$("log").replaceChildren()};
const doView=()=>{view3d=!view3d;$("view").textContent=view3d?"التبديل إلى 2D":"التبديل إلى 3D";$("view").classList.toggle("on",view3d)};
$("pause").onclick=doPause;$("clear").onclick=doClear;$("view").onclick=doView;
$("erase").onclick=()=>{erasing=!erasing;$("erase").classList.toggle("on",erasing)};
$("full").onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen?.().catch(()=>say("المتصفح منع ملء الشاشة."));
document.documentElement.style.overflow="auto";document.documentElement.style.background="#10141c";
addEventListener("keydown",e=>{if(/INPUT|SELECT|BUTTON/.test(e.target.tagName))return;
 if(e.code==="Space"){e.preventDefault();doPause()}else if(e.code==="Delete")doClear();else if(e.code==="KeyV")doView();else if(e.code==="KeyF")toggle("flame")});
const at=e=>{const b=lab.getBoundingClientRect();return[e.clientX-b.left,e.clientY-b.top]};
const hit=(x,y)=>[...parts].reverse().find(p=>Math.hypot(p.x-x,p.y-y)<=radius(p)+4);
const remove=p=>{if(p)parts=parts.filter(q=>q!==p)};
lab.oncontextmenu=e=>{e.preventDefault();remove(hit(...at(e)))};
lab.onpointerdown=e=>{if(e.button)return;const[x,y]=at(e);if(erasing){remove(hit(x,y));return}drag=hit(x,y)||null;press=[x,y];lab.setPointerCapture(e.pointerId)};
lab.onpointermove=e=>{if(!drag)return;const[x,y]=at(e);drag.vx=(x-drag.x)*20;drag.vy=(y-drag.y)*20;drag.x=x;drag.y=y};
lab.onpointerup=e=>{const[x,y]=at(e);if(press&&Math.hypot(x-press[0],y-press[1])<5){drag?select(drag.s):add(current,x,y,Math.max(1,val("count")))}drag=press=null};
lab.onpointercancel=()=>drag=press=null;
D.dock.forEach((g,i)=>$("tabs").add(new Option(g.name,i)));$("tabs").onchange=chips;$("search").oninput=chips;
$("gcat").add(new Option("كل الأنواع",""));D.cats.forEach(c=>$("gcat").add(new Option(c,c)));$("gcat").onchange=guide;$("gq").oninput=guide;
$("gbtn").textContent=`📘 دليل التفاعلات (${D.guide.length} تفاعل)`;$("gbtn").onclick=()=>$("guide").hidden=!$("guide").hidden;

const danger=s=>["F2","F","Cl2","Cl","Na","K","Rb","Cs","HF","CO","H2SO4","Hg","Rn","U","Ra","As"].includes(s)?92:S[s].info.hazards?65:20;
let before=0,n=0;
function tick(now){requestAnimationFrame(tick);if(now-before<30)return;before=now;W=lab.clientWidth;H=lab.clientHeight;
 const dt=.03*val("speed")/100;if(!paused&&dt)for(let i=0;i<3;i++)step(dt/3);
 flashes.forEach(f=>f[2]+=.06);flashes=flashes.filter(f=>f[2]<1);toastT-=.03;spin+=.02;if(!last)ang+=.02;
 draw();drawSide();
 if(n++%10===0){const worst=[current,...parts.map(p=>p.s)].reduce((a,b)=>danger(b)>danger(a)?b:a),l=danger(worst);
  $("safety").textContent=`السلامة: ${l>80?"خطر عالي ☠️":l>40?"انتبه ⚠️":"آمن نسبياً ✅"} (${worst})`;$("safety").style.background=l>80?"#ff6b70":l>40?"#f5a524":"#4ade80";
  $("total").textContent=`الأجسام: ${parts.length}`}}
chips();guide();select("H");requestAnimationFrame(tick);
</script></body></html>"""

payload = load_payload()
if payload is None:
    st.error("الملف lab_data.py غير موجود. ضع كودك الأصلي بهذا الاسم بجانب vvvvv.py ثم أعد تشغيل التطبيق.")
    st.stop()

st.markdown("<style>.block-container{padding:3.5rem .5rem 0;max-width:100%}</style>", unsafe_allow_html=True)
data = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
st.iframe(HTML.replace("__DATA__", data), height=980)
