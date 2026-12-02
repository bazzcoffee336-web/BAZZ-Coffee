const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});
const errs=[];p.on('pageerror',e=>errs.push(e.message));
const spec=process.argv[2],out=process.argv[3];await p.goto('file://'+__dirname+'/engine.html?s='+spec);await p.evaluate(()=>window.ready);
const S=await p.evaluate(()=>SPEC.secs.map(s=>s.t).concat([SPEC.dur]));const ts=[];for(let i=0;i<S.length-1;i++)ts.push(Math.min(S[i]+Math.max(2.2,(S[i+1]-S[i])*.7),S[i+1]-.1));
const shots=[];for(const t of ts){await p.evaluate(t=>window.seek(t),t);shots.push(await p.evaluate(()=>document.getElementById('c').toDataURL('image/jpeg',.8)))}
await p.setContent('<body style="margin:0;background:#000;display:flex;width:'+(ts.length*216)+'px">'+shots.map(s=>'<img src="'+s+'" width=216 height=384>').join('')+'</body>');
await p.setViewportSize({width:ts.length*216,height:384});await p.screenshot({path:out});console.log(errs.join('\n')||'ok');await b.close()})();
