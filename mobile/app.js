'use strict';
const el=id=>document.getElementById(id);
let controller=null, generation=0;
for(const b of document.querySelectorAll('[data-tab]')) b.onclick=()=>{for(const s of document.querySelectorAll('section'))s.hidden=s.id!==b.dataset.tab};
function stop(){generation++;controller?.abort();controller=null;el('results').replaceChildren();el('status').textContent='Stopped';}
el('stop').onclick=stop;
el('scan').onclick=async()=>{stop();const id=generation;controller=new AbortController();const request=controller;const timer=setTimeout(()=>request.abort(),12000);el('status').textContent='Fetching public market data…';try{const r=await fetch('https://api.dexscreener.com/latest/dex/search?q='+encodeURIComponent(el('query').value.trim()||'SOL')+'',{signal:request.signal,cache:'no-store'});if(!r.ok)throw Error('HTTP '+r.status);const d=await r.json();if(!Array.isArray(d.pairs))throw Error('Invalid feed');if(id!==generation)return;const rows=d.pairs.filter(p=>p?.chainId==='solana'&&(typeof p.priceUsd==='string'||typeof p.priceUsd==='number')&&Number.isFinite(Number(p.priceUsd))&&Number(p.priceUsd)>0).slice(0,30);for(const p of rows){const li=document.createElement('li');li.textContent=(p.baseToken?.symbol||'Unknown')+' · $'+Number(p.priceUsd)+' · Liquidity ;el('results').append(li)}el('status').textContent='Received '+rows.length+' observations at '+new Date().toLocaleTimeString()+' (not exchange timestamps)';}catch(e){if(id===generation){el('results').replaceChildren();el('status').textContent='Feed unavailable; no fresh data';}}finally{clearTimeout(timer);if(id===generation)controller=null;}};
if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
window.addEventListener('offline',()=>{stop();el('status').textContent='Offline; no fresh data';});
+(Number.isFinite(p.liquidity?.usd)?p.liquidity.usd.toLocaleString():'unknown')+' · Security unverified';el('results').append(li)}el('status').textContent='Received '+rows.length+' observations at '+new Date().toLocaleTimeString()+' (not exchange timestamps)';}catch(e){if(id===generation){el('results').replaceChildren();el('status').textContent='Feed unavailable; no fresh data';}}finally{clearTimeout(timer);if(id===generation)controller=null;}};
if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});
window.addEventListener('offline',()=>{stop();el('status').textContent='Offline; no fresh data';});

function network(){el('network').textContent=navigator.onLine?'Device online; feed not necessarily reachable':'Device offline';}window.addEventListener('online',network);window.addEventListener('offline',network);network();
