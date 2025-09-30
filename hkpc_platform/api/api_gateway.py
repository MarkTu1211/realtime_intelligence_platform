from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import time
from contextlib import asynccontextmanager

"""Main API gateway for HKPC platform.

Note: This code lives inside the hkpc_platform package. There is a duplicate
top-level 'api' and 'core' package in the repository root. Using unqualified
imports like 'from api...' or 'from core...' will resolve to the ROOT-level
packages instead of the ones under hkpc_platform, leading to ImportError
because the root-level endpoints_features.py lacks init_features_router.

To avoid ambiguity we explicitly import from hkpc_platform.* (or use relative
imports)."""

from hkpc_platform.core.config import API_HOST, API_PORT, PLATFORM_MODE
from hkpc_platform.core.registry_loader import load_registry
from pathlib import Path
from hkpc_platform.core.feature_engine import SlidingWindowFeatureEngine
from hkpc_platform.api.endpoints_features import router as features_router, init_features_router
from hkpc_platform.api.endpoints_replay import router as replay_router  
from hkpc_platform.api.endpoints_rag import get_rag_router
import json

# Global feature engine
feature_engine = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler"""
    global feature_engine
    
    print(f"Starting HKPC Platform in mode: {PLATFORM_MODE}")
    
    # Load feature definitions from this package's internal registry (avoid root-level duplicate)
    internal_registry_dir = Path(__file__).resolve().parent.parent / "feature_registry"
    feature_defs = load_registry(str(internal_registry_dir))
    print(f"Loaded {len(feature_defs)} feature definitions")
    
    # Initialize feature engine
    feature_engine = SlidingWindowFeatureEngine(feature_defs)
    
    # Initialize routers with dependencies
    init_features_router(feature_engine)
    
    print("Platform initialized successfully")
    yield
    
    print("Shutting down platform...")

# Create FastAPI app
app = FastAPI(
    title="HKPC Multi-Domain Real-Time Intelligence Platform",
    description="Unified event → feature/factor → simulation → RAG platform",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(features_router, prefix="/api", tags=["features"])
app.include_router(replay_router, prefix="/api", tags=["replay"])
app.include_router(get_rag_router(), prefix="/api/rag", tags=["rag"])

# Try to mount Prometheus metrics endpoint if prometheus_client is installed
try:
    from prometheus_client import make_asgi_app

    app.mount("/metrics", make_asgi_app())
    print("Mounted /metrics for Prometheus")
except Exception as e:
    # Don't fail startup if prometheus_client is not available; just print a notice
    print("Prometheus metrics not mounted (prometheus_client missing or failed):", e)

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "platform": "HKPC Multi-Domain Intelligence Platform",
        "version": "1.0.0",
        "mode": PLATFORM_MODE,
        "status": "running",
        "timestamp": int(time.time() * 1000),
        "endpoints": {
            "features": "/api/features/{domain}/{entity_id}",
            "ingest": "/api/ingest/simple",
            "rag": "/api/rag/query",
            "replay": "/api/replay/sample",
            "health": "/health"
        }
    }

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    """Simple interactive dashboard (no external assets)"""
    return """
<!DOCTYPE html>
<html lang=\"zh-cn\">
<head>
    <meta charset=\"UTF-8\" />
    <title>HKPC Real-Time Intelligence Dashboard</title>
    <meta name=\"viewport\" content=\"width=device-width,initial-scale=1\" />
    <style>
        body { font-family: system-ui, Arial, sans-serif; margin: 0; background:#0f141a; color:#eee; }
        header { padding:14px 24px; background:#18222c; display:flex; justify-content:space-between; align-items:center; }
        h1 { font-size:18px; margin:0; }
        .tag { background:#2d3c4a; padding:2px 8px; border-radius:4px; font-size:12px; }
        main { padding:16px 24px 60px; max-width:1080px; margin:0 auto; }
        section { margin-bottom:28px; }
        h2 { font-size:16px; border-left:4px solid #3fa7ff; padding-left:8px; font-weight:600; }
        .grid { display:grid; gap:16px; grid-template-columns: repeat(auto-fill,minmax(250px,1fr)); }
        .card { background:#18222c; border:1px solid #23313f; padding:14px 16px; border-radius:10px; box-shadow:0 2px 4px #00000055; position:relative; }
        .card h3 { margin:0 0 8px; font-size:14px; letter-spacing:.5px; text-transform:uppercase; color:#8ab4d7; }
        small { opacity:.7; }
        code { background:#23313f; padding:2px 4px; border-radius:4px; font-size:12px; }
        button, select, input[type=text], input[type=number] { background:#23313f; color:#eee; border:1px solid #345066; border-radius:6px; padding:6px 10px; font-size:13px; }
        button:hover { background:#2d4354; cursor:pointer; }
        table { width:100%; border-collapse: collapse; font-size:13px; }
        th, td { padding:6px 8px; border-bottom:1px solid #23313f; text-align:left; }
        tr:hover td { background:#1c2731; }
        .ok { color:#56c07b; }
        .warn { color:#ffb347; }
        .err { color:#ff6b6b; }
        footer { position:fixed; left:0; right:0; bottom:0; background:#18222c; border-top:1px solid #23313f; padding:6px 14px; font-size:12px; display:flex; justify-content:space-between; }
        .flex { display:flex; gap:8px; flex-wrap:wrap; }
        .mono { font-family:ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
        .pill { background:#314152; padding:2px 8px; border-radius:999px; font-size:11px; letter-spacing:.5px; }
        .muted { opacity:.6; }
        .fade-in { animation:fade .4s ease; }
        pre { white-space: pre-wrap; word-break: break-word; font-size:12px; background:#10161c; padding:8px 10px; border-radius:6px; border:1px solid #23313f; max-height:300px; overflow:auto; }
        @keyframes fade { from { opacity:0; transform:translateY(4px);} to { opacity:1; transform:translateY(0);} }
        .wide { grid-column: 1 / -1; }
    </style>
</head>
<body>
    <header>
        <h1>HKPC 实时智能平台 <span class=\"tag\">Demo Dashboard</span></h1>
        <div id=\"modeTag\" class=\"pill\">加载中...</div>
    </header>
    <main>
        .wide { grid-column: 1 / -1; }
        .delta-up { color:#56c07b; font-size:11px; margin-left:6px; }
        .delta-down { color:#ff6b6b; font-size:11px; margin-left:6px; }
        .lang-box { display:flex; gap:8px; align-items:center; }
        .subgrid { display:grid; gap:12px; grid-template-columns:1fr 1fr; }
        .tbl-scroll { max-height:200px; overflow:auto; }
            <h2>平台状态</h2>
            <div class=\"grid\" id=\"statusGrid\">
                <div class=\"card\"><h3>Health</h3><div id=healthState class=\"mono\">...</div><small id=healthTime></small></div>
                <div class=\"card\"><h3>Engine</h3><div class=\"mono\">实体:<span id=entCount>0</span><br/>事件:<span id=evtCount>0</span><br/>特征定义:<span id=featDefs>0</span></div></div>
        <h1 id=titleBar>HKPC 实时智能平台 <span class=\"tag\" id=demoTag>Demo Dashboard</span></h1>
        <div class="lang-box">
           <label style="font-size:12px;">
             <span id=langLabel>语言</span>
             <select id=langSel>
               <option value="zh_cn" selected>简体</option>
               <option value="zh_tw">繁體</option>
               <option value="en">EN</option>
             </select>
           </label>
           <div id=\"modeTag\" class=\"pill\">加载中...</div>
        </div>
            </div>
        <section>
        <section>
            <h2 id=sectionStatus>平台状态</h2>
            <div class=\"card wide\">
                <div class=\"flex\" style=\"align-items:flex-end;\">
                    <div>
                        <label>Domain<br/><select id=domainSel><option value=\"finance\" selected>finance</option><option value=\"iot\">iot</option><option value=\"energy\">energy</option></select></label>
                    </div>
                    <div>
                        <label>Entity<br/><input id=entityInput type=text value=\"DEMOCOIN\"/></label>
                    </div>
            <h2 id=sectionFeatures>特征实时查询</h2>
                        <label>字段(field)<br/><input id=fieldInput type=text value=\"price\"/></label>
                    </div>
                    <div>
                        <label><span id=labelDomain>Domain</span><br/><select id=domainSel><option value=\"finance\" selected>finance</option><option value=\"iot\">iot</option><option value=\"energy\">energy</option></select></label>
                    </div>
                    <div>
                        <label><span id=labelEntity>Entity</span><br/><input id=entityInput type=text value=\"DEMOCOIN\"/></label>
                    </div>
                    <div>
                        <label><span id=labelField>字段(field)</span><br/><input id=fieldInput type=text value=\"price\"/></label>
                    </div>
                </div>
                        <label><span id=labelValue>值(value)</span><br/><input id=valueInput type=number value=\"101\" step=\"0.1\"/></label>
                    <table id=featureTable>
                        <thead><tr><th>特征名</th><th>值</th></tr></thead>
                        <button id=ingestBtn>注入事件 + 刷新特征</button>
                    </table>
                </div>
                        <button id=refreshBtn>仅刷新特征</button>
        </section>
                    <div>
                        <label style="font-size:12px;">对比实体(逗号分隔)<br/><input id=multiEntities type=text placeholder="DEMOCOIN,ABC" style="width:140px;"/></label>
                    </div>
                    <div>
                        <button id=compareBtn style="font-size:12px;">更新对比</button>
                    </div>
        <section>
            <h2>价格时间序列 (最近 100 点)</h2>
            <div class="card wide">
                        <thead><tr><th id=ftHeadName>特征名</th><th id=ftHeadVal>值</th></tr></thead>
                    <button id=autoSimBtn data-running="0">启动自动模拟</button>
                    <small class="muted">自动模拟会每 1.5 秒随机注入一条 price (±1% 随机扰动)</small>
                    <div style="margin-top:10px;" class=subgrid>
                       <div>
                         <h3 style="margin-top:8px;" id=recentEventsTitle>最近事件</h3>
                         <div class="tbl-scroll">
                           <table id=eventsTable style="width:100%;">
                             <thead><tr><th id=colTime>时间</th><th id=colField>字段</th><th id=colVal>值</th></tr></thead>
                             <tbody></tbody>
                           </table>
                         </div>
                       </div>
                       <div>
                         <h3 style="margin-top:8px;">Admin</h3>
                         <div class="flex" style="flex-direction:column;align-items:flex-start;">
                           <button id=resetBtn style="width:140px;">重置实体</button>
                           <button id=bulkSimBtn style="width:140px;">批量模拟30</button>
                         </div>
                         <small class=muted style="display:block;margin-top:6px;">重置会清空该实体所有事件与特征缓存</small>
                       </div>
                    </div>
                </div>
                <canvas id=priceChart height=160 style="width:100%;margin-top:12px;background:#10161c;border:1px solid #23313f;border-radius:6px;">
                </canvas>
            </div>
            <h2 id=sectionPrice>价格时间序列 (最近 100 点)</h2>
        <section>
            <h2>Metrics 预览 (片段)</h2>
            <div class=\"card wide\">
                <button id=metricsBtn>刷新 /metrics 片段</button>
                <pre id=metricsBox class=\"fade-in\">(尚未加载)</pre>
            </div>
        </section>
                <canvas id=multiChart height=160 style="width:100%;margin-top:12px;background:#10161c;border:1px solid #23313f;border-radius:6px;"></canvas>
        <section>
            <h2>RAG 语义检索</h2>
            <div class=\"card wide\">
            <h2 id=sectionMetrics>Metrics 预览 (片段)</h2>
                    <div><label>Query<br/><input id=ragInput type=text value=\"能源优化策略\"/></label></div>
                    <div><label>TopK<br/><input id=ragTopK type=number value=3 min=1 max=10 /></label></div>
                    <div><button id=ragBtn>执行 RAG 查询</button></div>
                </div>
                <pre id=ragBox>(未查询)</pre>
            </div>
            <h2 id=sectionRag>RAG 语义检索</h2>
    </main>
    <footer>
        <span class=\"muted\">© HKPC Real-Time Intelligence Demo</span>
        <span class=\"muted\">自动刷新: <span id=autoTick>开启</span></span>
    </footer>
<script>
const $$ = sel => document.querySelector(sel);
const api = (p, opt={}) => fetch(p,opt).then(r=>{ if(!r.ok) throw new Error(r.status); return r.text(); });
let I18N = {};
let CUR_LANG = 'zh_cn';
async function loadI18n(){
    try { const r = await fetch('/i18n'); I18N = await r.json(); applyLang(); } catch(e){ console.log('i18n load failed', e); }
}
function t(key){ return (I18N[CUR_LANG] && I18N[CUR_LANG][key]) || (I18N['en']?I18N['en'][key]:key) || key; }
function applyLang(){
    $$('#titleBar').childNodes[0].textContent = t('platform_title')+' ';
    $$('#demoTag').textContent = t('demo_dashboard');
    $$('#langLabel').textContent = t('lang_label');
    $$('#sectionStatus').textContent = t('section_status');
    $$('#sectionFeatures').textContent = t('section_features');
    $$('#sectionPrice').textContent = t('section_price_series');
    $$('#sectionMetrics').textContent = t('section_metrics');
    $$('#sectionRag').textContent = t('section_rag');
    $$('#ingestBtn').textContent = t('ingest_and_refresh');
    $$('#refreshBtn').textContent = t('refresh');
    $$('#autoSimBtn').textContent = ($$('#autoSimBtn').getAttribute('data-running')==='1')? t('auto_sim_stop'): t('auto_sim_start');
    $$('#ftHeadName').textContent = t('features_table_name');
    $$('#ftHeadVal').textContent = t('features_table_val');
    $$('#recentEventsTitle').textContent = t('recent_events');
    $$('#colTime').textContent = t('col_time');
    $$('#colField').textContent = t('col_field');
    $$('#colVal').textContent = t('col_val');
    $$('#labelDomain').textContent = t('domain');
    $$('#labelEntity').textContent = t('entity');
    $$('#labelField').textContent = t('field');
    $$('#labelValue').textContent = t('value');
}
document.addEventListener('DOMContentLoaded', loadI18n);
$('#langSel').addEventListener('change', e=>{ CUR_LANG=e.target.value; applyLang(); drawPriceChart(); drawMultiChart(); });
let priceSeries = []; // {t: epoch_ms, v: number}
let featurePrev = {}; // previous feature values for delta
let multiEntitySeries = {}; // entity -> array of {t,v}
function pushPrice(v){
    priceSeries.push({t: Date.now(), v: v});
    if(priceSeries.length>100) priceSeries.shift();
    drawPriceChart();
}
function drawPriceChart(){
    const canvas = document.getElementById('priceChart');
    if(!canvas) return; const ctx = canvas.getContext('2d');
    const W = canvas.width = canvas.clientWidth; const H = canvas.height;
    ctx.clearRect(0,0,W,H);
    if(priceSeries.length<2){
        ctx.fillStyle='#556'; ctx.font='12px monospace'; ctx.fillText(t('waiting_data'),10,20); return;
    }
    const vals = priceSeries.map(p=>p.v);
    const min = Math.min(...vals); const max = Math.max(...vals);
    const span = (max-min)||1;
    // grid
    ctx.strokeStyle='#1e2a33'; ctx.lineWidth=1; ctx.beginPath();
    for(let i=0;i<=5;i++){ const y= i*(H/5); ctx.moveTo(0,y); ctx.lineTo(W,y);} ctx.stroke();
    // line
    ctx.strokeStyle='#3fa7ff'; ctx.lineWidth=2; ctx.beginPath();
    priceSeries.forEach((p,i)=>{ const x = i/(priceSeries.length-1)*W; const y = H - (p.v-min)/span*H; i?ctx.lineTo(x,y):ctx.moveTo(x,y);});
    ctx.stroke();
    // last label
    const last = priceSeries[priceSeries.length-1];
    ctx.fillStyle='#ddd'; ctx.font='12px monospace';
        ctx.fillText(last.v.toFixed(4)+`  (${t('chart_min')}:${min.toFixed(2)} ${t('chart_max')}:${max.toFixed(2)})`,10,H-8);
}
function drawMultiChart(){
    const canvas = document.getElementById('multiChart'); if(!canvas) return; const ctx = canvas.getContext('2d');
    const W = canvas.width = canvas.clientWidth; const H = canvas.height; ctx.clearRect(0,0,W,H);
    const entities = Object.keys(multiEntitySeries);
    if(!entities.length){ ctx.fillStyle='#556'; ctx.font='12px monospace'; ctx.fillText(t('waiting_data'),10,20); return; }
    // gather all values
    let allVals=[]; entities.forEach(e=> multiEntitySeries[e].forEach(p=> allVals.push(p.v)) );
    if(!allVals.length){ ctx.fillStyle='#556'; ctx.font='12px monospace'; ctx.fillText(t('waiting_data'),10,20); return; }
    const min=Math.min(...allVals), max=Math.max(...allVals), span=(max-min)||1;
    // grid
    ctx.strokeStyle='#1e2a33'; ctx.lineWidth=1; ctx.beginPath(); for(let i=0;i<=5;i++){ const y=i*(H/5); ctx.moveTo(0,y); ctx.lineTo(W,y);} ctx.stroke();
    const colors=['#3fa7ff','#56c07b','#ffb347','#ff6b6b','#9d7bff','#4dd0e1'];
    entities.forEach((ent,idx)=>{
        const series = multiEntitySeries[ent]; if(series.length<2) return; ctx.beginPath(); ctx.lineWidth=2; ctx.strokeStyle=colors[idx%colors.length];
        series.forEach((p,i)=>{ const x=i/(series.length-1)*W; const y=H-(p.v-min)/span*H; i?ctx.lineTo(x,y):ctx.moveTo(x,y); }); ctx.stroke();
        ctx.fillStyle=colors[idx%colors.length]; ctx.font='11px monospace'; ctx.fillText(ent+':'+series[series.length-1].v.toFixed(2), 8, 14+idx*12);
    });
}
async function loadHealth(){
    try {
        const t0=performance.now();
        const r = await fetch('/health');
        const data = await r.json();
        $$('#healthState').textContent = data.status;
        $$('#healthState').className = data.status==='healthy'? 'ok mono':'warn mono';
        $$('#healthTime').textContent = new Date(data.timestamp).toLocaleTimeString();
        if(data.engine_stats){
            $$('#entCount').textContent = data.engine_stats.total_entities;
            $$('#evtCount').textContent = data.engine_stats.total_events;
            $$('#cacheSize').textContent = data.engine_stats.cached_features;
            $$('#featDefs').textContent = data.engine_stats.feature_definitions;
        }
        $$('#modeTag').textContent = data.platform_mode || '—';
    } catch(e){ $$('#healthState').textContent = 'error'; $$('#healthState').className='err mono'; }
}
async function loadFeatures(){
    const domain = $$('#domainSel').value.trim();
    const entity = $$('#entityInput').value.trim();
    if(!entity) return;
    const url = `/api/features/${domain}/${entity}`;
    const t = await fetch(url);
    const j = await t.json();
    const body = $$('#featureTable tbody');
    body.innerHTML = '';
    Object.entries(j.features||{}).forEach(([k,v])=>{
        const prev = featurePrev[k];
        const tr=document.createElement('tr');
        let deltaHtml='';
        if(prev!==undefined && typeof v==='number' && typeof prev==='number'){
           if(v>prev) deltaHtml=`<span class='delta-up'>▲</span>`; else if(v<prev) deltaHtml=`<span class='delta-down'>▼</span>`;
        }
        tr.innerHTML = `<td class='mono'>${k}</td><td class='mono'>${(v!==null&&v!==undefined)? (typeof v==='number'? v.toPrecision(6):v):''}${deltaHtml}</td>`;
        body.appendChild(tr);
        featurePrev[k]=v;
    });
    $$('#lastAction').textContent = 'features@'+new Date().toLocaleTimeString();
    loadRecentEvents();
}
async function ingestAndRefresh(){
    const domain = $$('#domainSel').value.trim();
    const entity = $$('#entityInput').value.trim();
    const field = $$('#fieldInput').value.trim();
    let val = parseFloat($$('#valueInput').value);
    if(isNaN(val)) val = 100 + Math.random()*5;
    const url = `/api/ingest/simple?domain=${encodeURIComponent(domain)}&entity=${encodeURIComponent(entity)}&value=${val}&field=${encodeURIComponent(field)}`;
        await fetch(url,{method:'POST'}).then(r=>r.json()).then(()=>pushPrice(val));
    $$('#lastAction').textContent = 'ingest@'+new Date().toLocaleTimeString();
    setTimeout(loadFeatures, 150);
}
async function loadRecentEvents(){
    const domain = $$('#domainSel').value.trim();
    const entity = $$('#entityInput').value.trim();
    const url = `/api/features/${domain}/${entity}/recent?limit=30`;
    try { const r = await fetch(url); const j = await r.json(); const tb=$$('#eventsTable tbody'); tb.innerHTML='';
        j.events.forEach(ev=>{
            const row=document.createElement('tr');
            const dt=new Date(ev.ts).toLocaleTimeString();
            const data=ev.data; const field=Object.keys(data).filter(k=>k!=='timestamp')[0]||''; const val=data[field];
            row.innerHTML = `<td class='mono'>${dt}</td><td class='mono'>${field}</td><td class='mono'>${(typeof val==='number')? val.toPrecision(6):val}</td>`;
            tb.appendChild(row);
        });
    }catch(e){ /* ignore */ }
}
async function resetEntity(){
    const ent=$$('#entityInput').value.trim(); if(!ent) return; await fetch(`/api/admin/reset?entity=${encodeURIComponent(ent)}`,{method:'POST'}); featurePrev={}; priceSeries=[]; multiEntitySeries={}; drawPriceChart(); drawMultiChart(); loadFeatures(); loadRecentEvents(); }
async function bulkSim(){
    const domain=$$('#domainSel').value.trim(); const ent=$$('#entityInput').value.trim(); if(!ent) return;
    await fetch(`/api/admin/simulate?domain=${encodeURIComponent(domain)}&entity=${encodeURIComponent(ent)}&count=30`,{method:'POST'});
    loadFeatures();
}
async function updateComparison(){
    const ents = ($$('#multiEntities').value||'').split(/[,\s]+/).map(s=>s.trim()).filter(Boolean);
    const domain = $$('#domainSel').value.trim();
    // fetch latest features and also add price series snapshot
    const promises = ents.map(e=> fetch(`/api/features/${domain}/${e}`).then(r=>r.json()).catch(()=>null));
    const results = await Promise.all(promises);
    results.forEach((res,i)=>{
         if(!res||!res.features) return; // look for any price-like feature fallback just simulate with a random for now
         const priceFeat = Object.entries(res.features).find(([k,v])=>k.includes('price') && typeof v==='number');
         const val = priceFeat? priceFeat[1]: (100+Math.random()*5);
         if(!multiEntitySeries[res.entity_id]) multiEntitySeries[res.entity_id]=[];
         multiEntitySeries[res.entity_id].push({t:Date.now(), v: val});
         if(multiEntitySeries[res.entity_id].length>100) multiEntitySeries[res.entity_id].shift();
    });
    drawMultiChart();
}
async function loadMetrics(){
    try {
        const txt = await api('/metrics');
        const head = txt.split('\n').slice(0,40).join('\n');
        $$('#metricsBox').textContent = head;
        $$('#metricsBox').classList.remove('fade-in'); void $$('#metricsBox').offsetWidth; $$('#metricsBox').classList.add('fade-in');
    } catch(e){ $$('#metricsBox').textContent = '加载失败: '+e; }
}
async function doRAG(){
    const q = $$('#ragInput').value.trim();
    const topK = $$('#ragTopK').value || 3;
    const r = await fetch(`/api/rag/query?q=${encodeURIComponent(q)}&top_k=${topK}`);
    const j = await r.json();
    $$('#ragBox').textContent = JSON.stringify(j, null, 2);
}
// Wire events
$('#ingestBtn').addEventListener('click', ingestAndRefresh);
$('#refreshBtn').addEventListener('click', loadFeatures);
$('#metricsBtn').addEventListener('click', loadMetrics);
$('#ragBtn').addEventListener('click', doRAG);
$('#resetBtn').addEventListener('click', resetEntity);
$('#bulkSimBtn').addEventListener('click', bulkSim);
$('#compareBtn').addEventListener('click', updateComparison);
// Auto refresh loop
function loop(){ loadHealth(); loadFeatures(); setTimeout(loop, 5000);} loop();
loadMetrics();

// Auto simulation
let autoTimer=null; function toggleAuto(){
    const btn=$$('#autoSimBtn');
    const running = btn.getAttribute('data-running')==='1';
    if(running){ clearInterval(autoTimer); autoTimer=null; btn.setAttribute('data-running','0'); btn.textContent=t('auto_sim_start'); return; }
    // start
    btn.setAttribute('data-running','1'); btn.textContent=t('auto_sim_stop');
    // seed with last known or 100
    let base = priceSeries.length? priceSeries[priceSeries.length-1].v : (parseFloat($$('#valueInput').value)||100);
    autoTimer = setInterval(()=>{
         // random walk ±1%
         base = base * (1 + (Math.random()-0.5)*0.02);
         $$('#valueInput').value = base.toFixed(4);
         ingestAndRefresh();
    },1500);
}
document.addEventListener('visibilitychange',()=>{ if(document.hidden && autoTimer){ toggleAuto(); } });
document.getElementById('autoSimBtn').addEventListener('click', toggleAuto);
</script>
</body>
</html>
"""

@app.get("/i18n", response_class=JSONResponse)
async def get_i18n():
    """Serve i18n messages.json contents so frontend can switch language dynamically."""
    try:
        here = Path(__file__).resolve().parent.parent / "i18n" / "messages.json"
        with open(here, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return JSONResponse(content=data)
    except Exception as e:
        return JSONResponse(content={"error":"i18n_load_failed","detail":str(e)}, status_code=500)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    global feature_engine
    
    health_status = {
        "status": "healthy",
        "timestamp": int(time.time() * 1000),
        "platform_mode": PLATFORM_MODE,
        "feature_engine": "initialized" if feature_engine else "not_initialized"
    }
    
    if feature_engine:
        stats = feature_engine.get_stats()
        health_status["engine_stats"] = stats
    
    return health_status

@app.get("/modes")
async def available_modes():
    """Get available platform modes"""
    return {
        "current_mode": PLATFORM_MODE,
        "available_modes": [
            "finance",
            "industrial", 
            "robotics",
            "energy",
            "security",
            "full"
        ],
        "mode_descriptions": {
            "finance": "Financial market data and factor analysis",
            "industrial": "Industrial IoT and predictive maintenance",
            "robotics": "Robot telemetry and navigation optimization", 
            "energy": "Microgrid and energy management",
            "security": "Security monitoring and threat detection",
            "full": "All domains enabled"
        }
    }

if __name__ == "__main__":
    print(f"Starting HKPC Platform API server...")
    print(f"Mode: {PLATFORM_MODE}")
    print(f"Access at: http://{API_HOST}:{API_PORT}")
    
    uvicorn.run(
        "api_gateway:app",
        host=API_HOST,
        port=API_PORT,
        reload=True,
        log_level="info"
    )