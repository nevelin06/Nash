'use strict';
const el=id=>document.getElementById(id);
let active=null, generation=0;
for(const b of document.querySelectorAll('[data-tab]')) b.onclick=()=>{for(const s of document.querySelectorAll('section'))s.hidden=s.id!==b.dataset.tab};
function stop(){generation++;active?.abort();active=null;el('results').replaceChildren();el('status').textContent='Stopped';}
el('stop').onclick=stop;
function numeric(x){return (typeof x==='number'||(typeof x==='string'&&x.trim()!==''))&&Number.isFinite(Number(x));}
el('scan').onclick=async()=>{stop();const id=generation;const request=new AbortController();active=request;const timer=setTimeout(()=>request.abort(),12000);el('status').textContent='Fetching public market data';try{const r=await fetch('https://api.dexscreener.com/latest/dex/search?q='+encodeURIComponent(el('query').value.trim()||'SOL'),{signal:request.signal,cache:'no-store'});if(!r.ok)throw Error('HTTP '+r.status);const d=await r.json();if(!Array.isArray(d.pairs))throw Error('Invalid feed');if(id!==generation)return;const rows=d.pairs.filter(p=>p?.chainId==='solana'&&numeric(p.priceUsd)&&Number(p.priceUsd)>0).slice(0,30);for(const p of rows){const li=document.createElement('li');li.textContent=(p.baseToken?.symbol||'Unknown')+' | USD '+Number(p.priceUsd)+' | Liquidity USD '+(numeric(p.liquidity?.usd)?Number(p.liquidity.usd).toLocaleString():'unknown')+' | Security unverified';el('results').append(li)}el('status').textContent='Received '+rows.length+' observations at '+new Date().toLocaleTimeString()+' (receipt time only)';}catch(e){if(id===generation){el('results').replaceChildren();el('status').textContent='Feed unavailable; no fresh data';}}finally{clearTimeout(timer);if(id===generation)active=null;}};
function network(){el('network').textContent=navigator.onLine?'Device online; feed not necessarily reachable':'Device offline';}
window.addEventListener('online',network);window.addEventListener('offline',()=>{stop();network();el('status').textContent='Offline; no fresh data';});network();
if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
