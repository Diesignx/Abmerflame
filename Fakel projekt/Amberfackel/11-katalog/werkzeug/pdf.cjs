const {chromium}=require('/opt/node-tools/node_modules/playwright'); const fs=require('fs');
(async()=>{const [,,html,pdf,json]=process.argv; const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--allow-file-access-from-files']}).catch(()=>chromium.launch({channel:'chrome',args:['--no-sandbox','--allow-file-access-from-files']}));
const p=await b.newPage({viewport:{width:1123,height:794}}); p.on('pageerror',e=>console.log('JS',e.message)); p.on('requestfailed',r=>console.log('fehlt',r.url()));
await p.goto('file://'+html,{waitUntil:'load',timeout:120000}); await p.waitForFunction('window.fertig',{timeout:150000}); const f=await p.evaluate('window.fertig'); fs.writeFileSync(json,JSON.stringify(f));
console.log('Seiten',f.seiten,'Ueberlauf',JSON.stringify(f.ueber),'zu hoch',JSON.stringify(f.zuhoch),'ohne Ziel',JSON.stringify([...new Set(f.ohneziel)]),'Bilder',JSON.stringify(f.fehlbild));
await p.pdf({path:pdf,preferCSSPageSize:true,printBackground:true,timeout:300000}); await b.close()})();
