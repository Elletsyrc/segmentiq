"""SegmentIQ dashboard. Run: py app.py  then open http://127.0.0.1:5000"""
from io import BytesIO
import json

import numpy as np
import pandas as pd
from flask import Flask, Response, jsonify, request, send_file
from plotly.offline import get_plotlyjs

import data_generator as dg
import segmentation as sg

app = Flask(__name__)
state = {"df": None, "scores": {}}  # empty until a file is imported


def run():
    k = min(max(request.args.get("k", 5, type=int), 2), 10)
    features = [f for f in request.args.getlist("f") if f in dg.COLUMNS]
    if len(features) < 2:
        features = dg.COLUMNS
    data, summary = sg.segment(state["df"], features, k)
    return k, features, data, summary


def records(df):
    return json.loads(df.to_json(orient="records"))


@app.get("/")
def home():
    return PAGE


@app.get("/plotly.js")
def plotly_js():
    return Response(get_plotlyjs(), mimetype="application/javascript")


@app.post("/api/clear")
def clear():
    state.update(df=None, scores={})
    return jsonify(ok=True)


@app.get("/api/data")
def api_data():
    if state["df"] is None:
        return jsonify(error="Import a file first."), 400
    k, features, data, summary = run()
    key = tuple(features)
    if key not in state["scores"]:
        state["scores"][key] = sg.evaluate_k(state["df"], features)
    scores = state["scores"][key]
    best = int(scores.loc[scores["Silhouette"].idxmax(), "k"])
    return jsonify(k=k, best=best, features=features, columns=dg.COLUMNS, summary=records(summary),
                   rows=records(data.drop(columns=["Cluster", "Map X", "Map Y"])))


@app.post("/api/upload")
def upload():
    try:
        state["df"] = sg.load(request.files["file"], request.files["file"].filename)
    except Exception as error:
        return jsonify(error=f"Could not read the file. {error}"), 400
    state["scores"] = {}
    return jsonify(total=len(state["df"]))


@app.get("/export")
def export():
    if state["df"] is None:
        return "Import a file first.", 400
    _, _, data, summary = run()
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        data.drop(columns=["Cluster", "Map X", "Map Y"]).to_excel(writer, index=False, sheet_name="Customers")
        summary.to_excel(writer, index=False, sheet_name="Segments")
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="segmented_customers.xlsx")


PAGE = r"""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>SegmentIQ</title><script src="/plotly.js"></script><style>
*{box-sizing:border-box}body{margin:0;font:15px/1.5 Inter,Segoe UI,Arial,sans-serif;background:#f6f7f9;color:#18181b}
header{background:#14261a;color:#fff;padding:12px 24px;display:flex;gap:12px;align-items:center;flex-wrap:wrap;position:sticky;top:0;z-index:5}header b{font-size:19px;margin-right:auto;cursor:pointer}
.btn,select,input[type=search]{font:inherit;padding:9px 16px;border-radius:9px;border:1px solid #ddd;background:#fff;color:#18181b;cursor:pointer;text-decoration:none}.go{background:#ff5666;border:0;color:#fff;font-weight:600}
[hidden]{display:none!important}.hero{position:relative;background:#14261a;color:#fff;min-height:82vh;display:flex;align-items:center;overflow:hidden}canvas{position:absolute;inset:0;width:100%;height:100%}
.hero div{position:relative;max-width:1100px;margin:auto;width:100%;padding:24px}h1{font-size:clamp(36px,7vw,76px);line-height:1.05;margin:0 0 14px}.hero p{max-width:520px;color:#ffccc9;font-size:18px}
main,section{max-width:1150px;margin:auto;padding:36px 24px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:18px}
.card{background:#fff;border:1px solid #e4e4e7;border-radius:14px;padding:20px;min-width:0;overflow:auto}.card h3{margin:0 0 6px;font-size:16px}
.charts{display:grid;grid-template-columns:1fr 1fr;gap:18px}.plot{height:380px}.empty{text-align:center;padding:80px 20px;border:2px dashed #bbb;border-radius:16px}
table{width:100%;border-collapse:collapse;font-size:13px;background:#fff}th,td{text-align:left;padding:9px;border-bottom:1px solid #eee}
.tabs{display:flex;gap:8px;margin:0 0 18px;flex-wrap:wrap}.tabs .on{background:#2e5339;color:#fff}
.reveal{animation:up linear both;animation-timeline:view();animation-range:entry 0% entry 35%}@keyframes up{from{opacity:0;transform:translateY(30px)}}
@media(max-width:850px){.charts{grid-template-columns:1fr}}@media(prefers-reduced-motion:reduce){.reveal{animation:none}}
</style>
<header><b onclick="show(false)">✳ SegmentIQ</b><button class="btn" onclick="show(false)">About</button><button class="btn go" onclick="show(true)">Open dashboard</button></header>
<div id="home"><div class="hero"><canvas id="fx" aria-hidden="true"></canvas><div><h1>SegmentIQ<br>Customer Segmentation</h1><p>Turn a customer spreadsheet into clear groups of shoppers, using k-means clustering.</p><button class="btn go" onclick="show(true)">Import your data</button></div></div>
<section class="reveal"><h2>What it is for</h2><div class="grid"><div class="card"><h3>Find groups</h3>Customers with similar age, income and shopping habits are grouped together.</div><div class="card"><h3>See patterns</h3>Charts show who buys, how often and how much.</div><div class="card"><h3>Plan actions</h3>Each group gets a suggested next step.</div></div></section>
<section class="reveal"><h2>Why it was made</h2><p>Sending every customer the same offer wastes money and misses what people actually need. SegmentIQ was made so that students and small businesses can study their customers without writing analysis code themselves.</p></section>
<section class="reveal"><h2>Real-life uses and help to society</h2><div class="grid"><div class="card"><h3>Sari-sari and local stores</h3>Stock what regular buyers want and reduce unsold goods.</div><div class="card"><h3>Cooperatives and markets</h3>Time promos around paydays and fiestas.</div><div class="card"><h3>Banks and telecoms</h3>Offer plans that fit what people can afford.</div><div class="card"><h3>Public services and libraries</h3>Group users by need to schedule programs fairly.</div></div></section>
<section class="reveal"><h2>Tutorial</h2><ol><li>Press <b>Open dashboard</b>.</li><li>Import an .xlsx or .csv file. Try customers_1000_filipino.csv from the project folder.</li><li>Pick the number of groups. The best-scoring number is marked recommended.</li><li>Read the Charts tab, then Groups and actions.</li><li>Download the results, or clear the data when done.</li></ol><p>Required columns: Age, Annual Income (PHP thousands), Spending Score (1-100), Purchases per Year, Average Basket (PHP), Online Share (%), Days Since Last Purchase.</p></section>
<section class="reveal"><h2>Made by</h2><div class="card"><h3>Crystelle Villanueva</h3>Developer of SegmentIQ</div></section></div>
<main id="app" hidden><div class="tabs"><label class="btn go">Import .xlsx or .csv<input type="file" id="file" accept=".xlsx,.csv" hidden></label><span id="tools" hidden>Groups <select id="k"></select> <a class="btn" id="dl">Download results</a> <button class="btn" onclick="clearData()">Clear data</button></span></div>
<div id="empty" class="empty"><h2>No data yet</h2>Import an .xlsx or .csv file to see your customer groups.</div>
<div id="full" hidden><div class="tabs" id="nav"></div><div id="view"></div></div></main>
<script>
const $=s=>document.querySelector(s),C=['#2f66f6','#dc2638','#e0a800','#10a37f','#8b5cf6','#f97316','#0891b2','#db2777','#64748b','#65a30d'];
const AGE='Age',INC='Annual Income (PHP thousands)',SP='Spending Score (1-100)',FQ='Purchases per Year',BK='Average Basket (PHP)',ON='Online Share (%)',RC='Days Since Last Purchase';
const GEO={'Daet':[14.11,122.96],'Naga City':[13.62,123.19],'Legazpi City':[13.14,123.74],'Calamba':[14.21,121.17],'Lucena City':[13.94,121.61],'Quezon City':[14.68,121.04],'Manila':[14.6,120.98],'Baguio City':[16.4,120.6],'San Fernando':[15.03,120.69],'Cebu City':[10.32,123.89],'Iloilo City':[10.72,122.56],'Tacloban City':[11.24,125],'Davao City':[7.19,125.46],'Cagayan de Oro':[8.45,124.63],'Zamboanga City':[6.92,122.08]};
let D,k=5,tab='Charts';
const esc=v=>String(v??'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const sum=a=>a.reduce((x,y)=>x+y,0),avg=a=>a.length?sum(a)/a.length:0;
function show(app){$('#home').hidden=app;$('#app').hidden=!app;scrollTo(0,0);if(app&&D)render()}
const table=(rows,cols)=>'<div class="card"><table><tr>'+cols.map(c=>`<th>${esc(c)}</th>`).join('')+'</tr>'+rows.map(r=>'<tr>'+cols.map(c=>`<td>${esc(r[c])}</td>`).join('')+'</tr>').join('')+'</table></div>';
function charts(){const R=D.rows,S=D.summary,G=S.map((s,i)=>'Group '+(i+1)),mine=S.map(s=>R.filter(r=>r.Segment===s.Segment)),col=(a,c)=>a.map(r=>r[c]),count=S.map(s=>s.Customers);
const bands=[18,25,35,45,55,200],names=['18–24','25–34','35–44','45–54','55+'],by=names.map((_,i)=>R.filter(r=>r.Age>=bands[i]&&r.Age<bands[i+1]));
const sales=mine.map(a=>Math.round(sum(a.map(r=>r[FQ]*r[BK]))/1e5)/10),tally=key=>R.reduce((o,r)=>(o[r[key]]=(o[r[key]]||0)+1,o),{});
const M=[INC,SP,FQ,BK,ON],ML=['Income','Spending','Purchases','Basket','Online'],all=M.map(c=>avg(col(R,c))),top=M.map(c=>Math.max(...S.map(s=>s[c])));
const z=S.map(s=>M.map((c,i)=>Math.round(s[c]/all[i]*100)));
const gk=R[0].Gender?'Gender':'Segment',g=tally(gk),city=R[0].City?tally('City'):null,region=R[0].Region?tally('Region'):null;
const tl=region?Object.keys(region):G,tv=region?Object.values(region):count;
const list=[['Bar: customers per group',[{type:'bar',x:G,y:count,text:count,marker:{color:C}}],'','Customers'],
['Line: spending score by age',[{type:'scatter',mode:'lines+markers+text',x:names,y:by.map(a=>Math.round(avg(col(a,SP)))),text:by.map(a=>Math.round(avg(col(a,SP)))),textposition:'top center'}],'Age','Average score'],
['Pie: share by '+(gk==='Gender'?'gender':'group'),[{type:'pie',labels:Object.keys(g),values:Object.values(g),textinfo:'label+percent',marker:{colors:C}}]],
['Scatter: income and spending',mine.map((a,i)=>({type:'scatter',mode:'markers',name:G[i],x:col(a,INC),y:col(a,SP),marker:{color:C[i]}})),'Income (₱ thousands)','Spending score'],
['Histogram: ages of customers',[{type:'histogram',x:col(R,AGE),xbins:{start:15,end:80,size:5},texttemplate:'%{y}'}],'Age','Customers'],
['Box and whisker: basket size per group',mine.map((a,i)=>({type:'box',name:G[i],y:col(a,BK),marker:{color:C[i]}})),'','₱ per visit'],
['Heatmap: group vs overall average (100 = average)',[{type:'heatmap',x:ML,y:G,z,texttemplate:'%{z}',colorscale:[[0,'#ffccc9'],[1,'#00fddc']]}]],
['Area: total yearly purchases by age',[{type:'scatter',mode:'lines+markers+text',fill:'tozeroy',cliponaxis:false,x:names,y:by.map(a=>sum(col(a,FQ))),text:by.map(a=>sum(col(a,FQ)).toLocaleString()),textposition:'top center'}],'Age','Purchases'],
['Waterfall: estimated yearly sales (₱ millions)',[{type:'waterfall',x:[...G,'Total'],y:[...sales,0],measure:[...G.map(()=>'relative'),'total'],text:[...sales,Math.round(sum(sales)*10)/10],textposition:'outside'}],'','₱ millions'],
['Funnel: how recently customers bought',[{type:'funnel',y:['All customers','Within 90 days','Within 30 days','Within 14 days'],x:[R.length,...[90,30,14].map(d=>R.filter(r=>r[RC]<=d).length)],textinfo:'value+percent initial'}]],
['Radar: group profiles (% of highest group)',S.map((s,i)=>({type:'scatterpolar',fill:'toself',opacity:.6,name:G[i],r:[...M,M[0]].map((c,j)=>Math.round(s[c]/top[j%5]*100)),theta:[...ML,ML[0]],line:{color:C[i]}}))],
['Treemap: customers by '+(region?'region':'group'),[{type:'treemap',labels:tl,parents:tl.map(()=>''),values:tv,textinfo:'label+value'}]],
['Map: customers per city',city?[{type:'scattergeo',mode:'markers',lat:Object.keys(city).map(c=>GEO[c]?.[0]),lon:Object.keys(city).map(c=>GEO[c]?.[1]),text:Object.entries(city).map(([c,n])=>c+': '+n),hoverinfo:'text',marker:{size:Object.values(city).map(n=>Math.sqrt(n)*2.5),color:'#dc2638'}}]:null]];
$('#view').innerHTML='<p>'+S.map((s,i)=>`<b style="color:${C[i]}">Group ${i+1}</b>: ${esc(s.Segment.replace(/^\d+\. /,''))}`).join(' &nbsp; ')+'</p><div class="charts">'+list.map((c,i)=>`<div class="card"><h3>${c[0]}</h3><div class="plot" id="p${i}">${c[1]?'':'This file has no City column, so there is nothing to map.'}</div></div>`).join('')+'</div>';
list.forEach(([t,data,x,y],i)=>data&&Plotly.newPlot('p'+i,data,{margin:{t:30,r:20,l:60,b:50},xaxis:{title:{text:x||''}},yaxis:{title:{text:y||''},automargin:true},geo:{scope:'asia',center:{lat:12,lon:122},projection:{scale:4},showland:true,landcolor:'#e8efe9'},polar:{radialaxis:{range:[0,100]}},legend:{orientation:'h',y:-.2}},{responsive:true,displayModeBar:false}))}
function render(){$('#empty').hidden=!!D;$('#full').hidden=$('#tools').hidden=!D;if(!D){$('#view').innerHTML='';return}
$('#k').innerHTML=[2,3,4,5,6,7,8,9,10].map(n=>`<option value="${n}" ${n===k?'selected':''}>${n}${n===D.best?' (recommended)':''}</option>`).join('');$('#dl').href='/export?k='+k;
$('#nav').innerHTML=['Charts','Groups and actions','Customer list'].map(t=>`<button class="btn ${t===tab?'on':''}" onclick="tab='${t}';render()">${t}</button>`).join('');
if(tab==='Charts')return charts();
if(tab==='Groups and actions'){$('#view').innerHTML=table(D.summary,['Segment','Customers','Suggested action']);return}
$('#view').innerHTML='<input type="search" id="q" placeholder="Search name, ID, city…"><p id="count"></p><div id="list"></div>';
const find=()=>{const q=$('#q').value.toLowerCase(),f=D.rows.filter(r=>Object.values(r).join(' ').toLowerCase().includes(q));$('#count').textContent=f.length+' customers, showing up to 100';$('#list').innerHTML=table(f.slice(0,100),Object.keys(D.rows[0]))};$('#q').oninput=find;find()}
async function load(){const r=await fetch('/api/data?k='+k),j=await r.json();if(!r.ok){alert(j.error);D=null}else D=j;render()}
async function clearData(){await fetch('/api/clear',{method:'POST'});D=null;render()}
$('#k').onchange=e=>{k=+e.target.value;load()};
$('#file').onchange=async e=>{const f=new FormData();f.append('file',e.target.files[0]);const r=await fetch('/api/upload',{method:'POST',body:f}),j=await r.json();e.target.value='';if(!r.ok)return alert(j.error);k=5;load()};
const cv=$('#fx'),x=cv.getContext('2d'),still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const dots=Array.from({length:240},(_,i)=>({x:Math.random(),y:Math.random(),g:i%5,a:Math.random()*6.3,r:Math.random()*.07}));
const centers=[[.66,.22],[.87,.34],[.72,.55],[.9,.74],[.62,.82]],hue=['#00fddc','#ff5666','#ffccc9','#7fae86','#ffffff'];
function frame(t){const w=cv.width=cv.clientWidth,h=cv.height=cv.clientHeight,together=still||Math.floor(t/5000)%2;
dots.forEach(d=>{const c=centers[d.g],tx=together?c[0]+Math.cos(d.a+t/2000)*d.r:.5+.48*Math.cos(d.a*3+t/9000),ty=together?c[1]+Math.sin(d.a+t/2000)*d.r*1.6:(d.a/6.3+d.r*7)%1;d.x+=(tx-d.x)*(still?1:.025);d.y+=(ty-d.y)*(still?1:.025);x.fillStyle=hue[d.g];x.globalAlpha=w<700?.3:.85;x.beginPath();x.arc(d.x*w,d.y*h,4,0,7);x.fill()});
if(!still)requestAnimationFrame(frame)}
requestAnimationFrame(frame);
</script>"""

if __name__ == "__main__":
    app.run(port=5000)
