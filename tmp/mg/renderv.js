const {chromium}=require('playwright');const fs=require('fs');const {spawn}=require('child_process');
(async()=>{const spec=process.argv[2],out=process.argv[3];const b=await chromium.launch({args:['--allow-file-access-from-files']});
const pages=[];for(let w=0;w<6;w++){const p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto('file://'+__dirname+'/engine.html?s='+spec);await p.evaluate(()=>window.ready);pages.push(p)}
const dur=await pages[0].evaluate(()=>SPEC.dur);const N=Math.ceil(dur*30);const dir='fr_'+spec.replace('.js','');fs.rmSync(dir,{recursive:true,force:true});fs.mkdirSync(dir);
await Promise.all(pages.map(async(p,w)=>{for(let n=w;n<N;n+=6){const d=await p.evaluate(t=>{window.seek(t);return document.getElementById('c').toDataURL('image/jpeg',.93)},n/30);fs.writeFileSync(dir+'/'+String(n).padStart(5,'0')+'.jpg',Buffer.from(d.split(',')[1],'base64'))}}));
await b.close();await new Promise(r=>spawn('ffmpeg',['-v','error','-y','-framerate','30','-i',dir+'/%05d.jpg','-c:v','libx264','-preset','slow','-crf','20','-pix_fmt','yuv420p','-movflags','+faststart',out],{stdio:'inherit'}).on('close',r));
fs.rmSync(dir,{recursive:true,force:true});console.log(out)})();
