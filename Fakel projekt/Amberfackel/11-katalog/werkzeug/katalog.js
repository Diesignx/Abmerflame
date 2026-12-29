// Seitenumbruch: fuellt Bloecke in Spalten, legt Folgeseiten an, zaehlt Seiten und traegt Verweise ein
(async()=>{
await document.fonts.ready;
await Promise.all([...document.images].map(i=>i.decode().catch(()=>{window.fehlbild=(window.fehlbild||[]).concat(i.src)})));
const voll=s=>s.scrollHeight>s.clientHeight+1;
for(const f0 of [...document.querySelectorAll('.fluss')]){
  // so lange etwas kleiner setzen, bis eine schlecht gefuellte letzte Seite wegfaellt
  const muster=f0.cloneNode(true); let gut=null;
  const setze=(f,gr)=>{ f.dataset.gr=gr; f0.parentNode.insertBefore(f,f0); return brechen(f) };
  const stufen=[1,.975,.95,.925,.90]; let lauf=[];
  for(const g of stufen){const r=setze(muster.cloneNode(true),g); lauf.push([g,r]); if(r.rest>.42||r.seiten.length===1) break}
  const min=Math.min(...lauf.map(x=>x[1].seiten.length)); let wahl=lauf.find(x=>x[1].seiten.length===min); if(lauf[0][1].seiten.length===min) wahl=lauf[0];
  lauf.forEach(x=>{if(x!==wahl) x[1].seiten.forEach(q=>q.remove())}); f0.remove();
}
function brechen(f){
  const n=+f.dataset.spalten, bl=[...f.children]; let seite,sp,k=0,erste=true,kopfzeile=f.querySelector(':scope>.kopfzeile');
  if(kopfzeile) bl.splice(bl.indexOf(kopfzeile),1);
  const neu=()=>{const s=document.createElement('section'); s.className='seite '+(f.dataset.klasse||''); s.style.setProperty('--gr',f.dataset.gr); if(erste&&f.id){s.id=f.id;f.removeAttribute('id')}
    s.innerHTML=`<div class="kopf"><b>${f.dataset.nr}</b><span>${f.dataset.name}</span><span class="r">${f.dataset.titel}${erste?'':' (Fortsetzung)'}</span></div><div class="inhalt">${erste&&f.dataset.h2?`<h2>${f.dataset.h2}</h2>`:''}<div class="spalten" style="top:${erste&&f.dataset.h2?'14mm':'0'}"></div></div><div class="fuss"><span>${f.dataset.fuss}</span><span class="pn"></span></div>`;
    s.dataset.kap=f.dataset.kap||''; f.parentNode.insertBefore(s,f); const w=s.querySelector('.spalten'); sp=[]; for(let i=0;i<n;i++){const c=document.createElement('div'); c.className='spalte'; if(kopfzeile) c.append(kopfzeile.cloneNode(true)); w.append(c); sp.push(c)} seite=s; k=0; erste=false; return s};
  neu(); const seiten=[[seite,sp]]; let i=0;
  while(i<bl.length){const c=sp[k], x=bl[i]; c.append(x);
    if(voll(c)&&c.children.length>(kopfzeile?2:1)){ // passt nicht: mit vorausgehenden Ueberschriften in die naechste Spalte
      let j=i; x.remove(); while(j>0&&bl[j-1].classList.contains('kn')&&bl[j-1].parentNode===c){j--; bl[j].remove()}
      if([...c.children].filter(e=>!e.classList.contains('kopfzeile')).length===0){ j=i; } // alles gehoert zusammen: dann doch trennen
      i=j; k++; if(k>=n){neu(); seiten.push([seite,sp])} continue}
    if(voll(c)) (window.zuhoch=window.zuhoch||[]).push(x.textContent.slice(0,80));
    i++}
  // letzte Seite ausgleichen
  if(n>1){const [s,sp2]=seiten[seiten.length-1]; const alle=sp2.flatMap(c=>[...c.children].filter(e=>!e.classList.contains('kopfzeile')));
    const H=sp2[0].clientHeight; let best=null;
    for(let h=H*.22;h<=H;h+=H*.02){ sp2.forEach(c=>{c.style.height=h+'px'; [...c.children].forEach(e=>{if(!e.classList.contains('kopfzeile'))e.remove()})}); let q=0,ok=true,a=0;
      while(a<alle.length){const c=sp2[q]; c.append(alle[a]); if(voll(c)){ if(c.children.length<=(kopfzeile?2:1)){ok=false;break} let j=a; alle[a].remove(); while(j>0&&alle[j-1].classList.contains('kn')&&alle[j-1].parentNode===c){j--;alle[j].remove()} a=j; q++; if(q>=n){ok=false;break} continue} a++}
      if(ok){best=h;break}}
    if(best===null){sp2.forEach(c=>{c.style.height='100%';[...c.children].forEach(e=>{if(!e.classList.contains('kopfzeile'))e.remove()})}); let q=0; for(let a=0;a<alle.length;a++){sp2[q].append(alle[a]); if(voll(sp2[q])&&q<n-1){let j=a;alle[a].remove();while(j>0&&alle[j-1].classList.contains('kn')&&alle[j-1].parentNode===sp2[q]){j--;alle[j].remove()} a=j-1;q++}}}
  }
  f.remove(); const [ls,lsp]=seiten[seiten.length-1]; const cs=lsp[0].clientHeight, ganz=lsp[0].parentNode.clientHeight; const rest=n>1?cs/ganz:(()=>{const c=lsp[0],l=c.lastElementChild; return (l.offsetTop+l.offsetHeight)/ganz})();
  return {seiten:seiten.map(x=>x[0]),rest};
}
document.querySelectorAll('.fluss').forEach(e=>console.log('uebrig'));
const S=[...document.querySelectorAll('.seite')]; const nr={}; 
S.forEach((s,i)=>{s.querySelectorAll('.pn').forEach(p=>p.textContent=i+1); if(s.id) nr[s.id]=i+1; s.querySelectorAll('[id]').forEach(e=>nr[e.id]=i+1)});
document.querySelectorAll('[data-ziel]').forEach(e=>{const z=nr[e.dataset.ziel]; if(z) e.textContent=(e.dataset.vor||'')+z; else (window.ohneziel=window.ohneziel||[]).push(e.dataset.ziel)});
const mm=96/25.4; const plaene=[...document.querySelectorAll('[data-plan]')].map(e=>{const s=e.closest('.seite'),a=s.getBoundingClientRect(),b=e.getBoundingClientRect(); return {seite:S.indexOf(s),datei:e.dataset.plan,blatt:+e.dataset.blatt,x:(b.left-a.left)/mm,y:(b.top-a.top)/mm,w:b.width/mm,h:b.height/mm}});
// Ueberlauf melden
const ueber=[]; S.forEach((s,i)=>{const r=s.getBoundingClientRect(); s.querySelectorAll('.inhalt,.blick .inhalt,.spalte,.pruef').forEach(e=>{if(e.scrollHeight>e.clientHeight+2||e.scrollWidth>e.clientWidth+2) ueber.push([i+1,e.className,e.scrollHeight-e.clientHeight,e.scrollWidth-e.clientWidth])})});
window.fertig={seiten:S.length,nr,plaene,ueber,zuhoch:window.zuhoch||[],ohneziel:window.ohneziel||[],fehlbild:window.fehlbild||[]};
})();
