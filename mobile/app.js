'use strict';
const el=id=>document.getElementById(id);
let active=null, generation=0;
for(const b of document.querySelectorAll('[data-tab]')) b.onclick=()=>{for(const s of document.querySelectorAll('section'))s.hidden=s.id!==b.dataset.tab};
function stop(){generation++;active?.abort();active=null;el('results').replaceChildren();el('status').textContent='Stopped';}
el('stop').onclick=stop;
function numeric(x){return (typeof x==='number'||(typeof x==='string'&&x.trim()!==''))&&Number.isFinite(Number(x));}
el('scan').onclick=async()=>{stop();const id=generation;const request=new AbortController();active=request;const timer=setTimeout(()=>request.abort(),12000);el('status').textContent='Fetching public market data';try{const r=await fetch('https://api.dexscreener.com/latest/dex/search?q='+encodeURIComponent(el('query').value.trim()||'SOL'),{signal:request.signal,cache:'no-store'});if(!r.ok)throw Error('HTTP '+r.status);const d=await r.json();if(!Array.isArray(d.pairs))throw Error('Invalid feed');if(id!==generation)return;const rows=d.pairs.filter(p=>['solana','base','ethereum'].includes(p?.chainId)&&numeric(p.priceUsd)&&Number(p.priceUsd)>0).slice(0,30);for(const p of rows){const li=document.createElement('li');li.textContent=(p.baseToken?.symbol||'Unknown')+' | '+p.chainId+' | USD '+Number(p.priceUsd)+' | Liquidity USD '+(numeric(p.liquidity?.usd)?Number(p.liquidity.usd).toLocaleString():'unknown')+' | Security unverified';el('results').append(li)}el('status').textContent='Received '+rows.length+' observations at '+new Date().toLocaleTimeString()+' (receipt time only)';}catch(e){if(id===generation){el('results').replaceChildren();el('status').textContent='Feed unavailable; no fresh data';}}finally{clearTimeout(timer);if(id===generation)active=null;}};
function network(){el('network').textContent=navigator.onLine?'Device online; feed not necessarily reachable':'Device offline';}
window.addEventListener('online',network);window.addEventListener('offline',()=>{stop();network();el('status').textContent='Offline; no fresh data';});network();
if('serviceWorker'in navigator)navigator.serviceWorker.register('sw.js').catch(()=>{});

el('refreshBackend').onclick=async()=>{
 const status=el('backendStatus');const raw=el('backend').value.trim();
 const request=new AbortController();const timer=setTimeout(()=>request.abort(),12000);
 el('refreshBackend').disabled=true;status.textContent='Connecting...';
 try {
   let url='/research';
   if(raw){const u=new URL(raw);if(u.protocol!=='https:'||u.username||u.password||u.search||u.hash)throw Error('HTTPS server URL required');url=new URL('/research',u.origin).href;}
   else if(location.hostname==='appassets.androidplatform.net')throw Error('Enter deployed HTTPS server URL');
   const r=await fetch(url,{signal:request.signal,cache:'no-store',credentials:'omit'});if(!r.ok)throw Error('HTTP '+r.status);
   const d=await r.json();if(d.portfolio?.mode!=='PAPER_ONLY'||!Array.isArray(d.markets))throw Error('Invalid server response');
   status.textContent=['Mode: PAPER ONLY','Status: '+d.status,'Markets: '+d.markets.length,'Paper cash: $'+d.portfolio.cash,'Open paper positions: '+d.portfolio.open_positions,'Closed paper trades: '+d.portfolio.closed.length,'Live trading: DISABLED'].join('\n');
 }catch(e){status.textContent='Backend unavailable: '+e.message;}
 finally{clearTimeout(timer);el('refreshBackend').disabled=false;}
};

let walletEpoch=0;
const validAddress=x=>typeof x==='string'&&/^0x[0-9a-fA-F]{40}$/.test(x);
function clearWallet(message='Wallet cleared; no trading authorization'){
 walletEpoch++;el('publicAddress').value='';el('walletStatus').textContent=message;
}
el('disconnectWallet').onclick=()=>clearWallet();
el('watchWallet').onclick=()=>{
 const a=el('publicAddress').value.trim();walletEpoch++;
 el('walletStatus').textContent=validAddress(a)?'Public address recorded locally for this session: '+a+' | Ownership unverified; no balance check or trading access.':'Invalid public address. Enter only a 0x address, never a secret.';
};
el('connectWallet').onclick=async()=>{
 const provider=window.ethereum;
 if(!provider||typeof provider.request!=='function'){clearWallet('No compatible browser wallet detected. Android WalletConnect integration is not installed. You can enter a public address for reference only.');return;}
 const epoch=++walletEpoch;el('connectWallet').disabled=true;
 try{
   const accounts=await provider.request({method:'eth_requestAccounts'});
   const chain=await provider.request({method:'eth_chainId'});
   if(epoch!==walletEpoch)return;
   if(!Array.isArray(accounts)||!validAddress(accounts[0]))throw Error('No valid account');
   el('publicAddress').value=accounts[0];
   el('walletStatus').textContent='Browser wallet account exposed: '+accounts[0]+(chain==='0x2105'?' | Base':' | Not on Base')+' | No trading permission.';
 }catch(e){if(epoch===walletEpoch)clearWallet('Wallet connection unavailable or rejected.');}
 finally{el('connectWallet').disabled=false;}
};
if(typeof window.ethereum?.on==='function'){
 window.ethereum.on('accountsChanged',()=>clearWallet('Account changed. Reconnect.'));
 window.ethereum.on('chainChanged',()=>clearWallet('Network changed. Reconnect.'));
}
