import {Activity,Wait} from './Activity.jsx'
import Shot from './Shot.jsx'
import Stage from './Stage.jsx'
import Automation from './automation.jsx'
import Control from './control.jsx'
import React,{useState,useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import './style.css'
async function api(url,data){
 const r=await fetch(url,data?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}:{})
 const j=await r.json()
 if(!r.ok)throw Error(typeof j.detail==='string'?j.detail:JSON.stringify(j.detail||'Request failed').slice(0,240))
 return j
}
function Studio(){
 const [busy,B]=useState(''),[tracked,track]=useState(sessionStorage.lastRender||''),[success,notify]=useState('')
 const pending=React.useRef(false)
 useEffect(()=>{if(success){const timer=setTimeout(()=>notify(''),3500);return()=>clearTimeout(timer)}},[success])

 const pages=['Story','Scenes','Render','Download']
 const route=()=>({'#editor':'Scenes','#render':'Render','#monitor':'Download'}[location.hash]||'Story')
 const [panel,setPanel]=useState(route)
 const show=name=>{location.hash={Story:'story',Scene:'editor',Scenes:'editor',Render:'render',Download:'monitor'}[name]}
 useEffect(()=>{
  const change=()=>{setPanel(route());window.scrollTo(0,0)}
  window.addEventListener('hashchange',change)
  return ()=>window.removeEventListener('hashchange',change)
 },[])
 const [undo,U]=useState([]),[redo,R]=useState([])
 const [sys,S]=useState(),[f,F]=useState(),[p,P]=useState({minutes:1,genre:'Moral',topic:'',model:''}),[live,L]=useState({jobs:[],plans:[]}),[msg,M]=useState(''),[day,D]=useState(1),[start,T]=useState(''),[ix,I]=useState(0),[online,O]=useState(false)
 useEffect(()=>{
 api('/system').then(x=>{S(x);F(JSON.parse(localStorage.getItem('film')||'null')||{...x.sample,defaultVoice:x.sample.defaultVoice||"eSpeak"});P(q=>({...q,model:x.models[0]||''}))}).catch(e=>M(e.message))
 function connect(){let w=new WebSocket((location.protocol==='https:'?'wss://':'ws://')+location.host+'/live');w.onmessage=e=>{L(JSON.parse(e.data));O(true)};w.onclose=()=>{O(false);setTimeout(connect,3000)}}connect()
 },[])
 useEffect(()=>{if(f)localStorage.setItem('film',JSON.stringify(f))},[f])
 useEffect(()=>{const el=document.querySelector('.strip [aria-current=true]');if(el)el.parentElement.scrollLeft=el.offsetLeft-el.parentElement.clientWidth/2+el.clientWidth/2},[ix,f?.scenes?.length,panel])
 if(!f)return msg?<p role="alert">{msg} <button onClick={()=>location.reload()}>Retry</button></p>:<Wait label="Checking local tools"/>
 const patch=o=>{U([...undo.slice(-29),f]);R([]);F({...f,...o})},scene=f.scenes[ix]||f.scenes[0],edit=o=>patch({scenes:f.scenes.map((s,i)=>i===ix?{...s,...o}:s)})
 function select(label,v,a,fn){return <label>{label}<select aria-label={label} value={v} onChange={e=>fn(e.target.value)}>{a.map(k=><option key={k}>{k}</option>)}</select></label>}
 const task=async(label,fn)=>{
  if(pending.current)return
  pending.current=true
  B(label);M('');notify('')
  try{await fn();notify(label.startsWith('Submitting')?'Render submitted':label==='Writing episode'?'Episode ready':'Done')}
  catch(e){M(e.message||'Request failed. Please try again.')}
  finally{pending.current=false;B('')}
 }
 const act=fn=>task('Updating studio',fn)
 const submit=async(url,film)=>{
  B('Adding video to render queue')
  const id=await api(url,film);track(id);sessionStorage.lastRender=id
  show('Download')
 }
 const action=(id,a)=>task('Updating queue',()=>Promise.all([].concat(id).map(key=>api('/action/'+key+'/'+a,{}))))
 const load=x=>{show("Scene");I(0);U([...undo.slice(-29),f]);R([]);F(x)}
 
 const voice=scene.voice||f.cast?.[scene.speaker]?.voice||f.defaultVoice

 const job=live.jobs.find(j=>j.id===tracked)
 
 const compose=()=>task('Writing episode',async()=>load(await api('/compose',{...p,language:f.language,defaultVoice:f.defaultVoice})))
 return <><div inert={!!busy} className="wizard">
 <header><b><i>▶</i> Cartoon Studio V0.2</b><small>{online?'● Connected':'Connecting…'}</small><a href="/cast-studio.html">Cast &amp; voices</a><a href="/publish">Publish ↗</a></header>
 <nav aria-label="Creation steps">{pages.map((name,i)=><button key={name} aria-current={panel===name?'step':undefined} onClick={()=>show(name)}><span>{i+1}</span>{name}</button>)}</nav>
 {panel!=='Download'&&<Activity jobs={live.jobs} online={online} tracked={tracked} clear={()=>{track('');delete sessionStorage.lastRender}}/>}
 {panel==='Story'&&<div className="sheet">
 <article><div className="hero"><small>STEP 01 / 04</small><h1>Start a story</h1><p>Describe your cartoon, then review the scenes before rendering.</p></div>
 {sys.models.length>0?select('AI provider',p.model,sys.models,model=>P({...p,model})):<p role="status">For AI stories, set GEMINI_API_KEY or OPENAI_API_KEY in the project .env file and restart Studio. You can try a sample below.</p>}
 <label>Story idea<textarea rows="3" maxLength={200} placeholder="एक किसान को ऐसा पेड़ मिला जो सच बोलता था…" value={p.topic} onChange={e=>P({...p,topic:e.target.value})}/></label>
 <div className="grid">{select('Language',f.language||'Hindi',['Hindi','English'],language=>patch({language}))}
 {select('Episode voice',f.defaultVoice||'Configured Piper',['Configured Piper',...sys.voices,'eSpeak'],v=>patch({defaultVoice:v==='Configured Piper'?'':v}))}</div>
 <div className="grid">{select('Genre',p.genre,['Moral','Funny','Riddle','Village','Adventure','Educational','Suspense','King and minister'],genre=>P({...p,genre}))}
 <label>Target minutes<input type="number" min=".2" max="30" list="times" value={p.minutes} onChange={e=>P({...p,minutes:+e.target.value})}/><datalist id="times">{[.5,1,3,5,10,15,20,30].map(n=><option key={n}>{n}</option>)}</datalist></label></div>

 {p.model&&<><small>Blank topic creates a surprise story. Story text goes to {p.model}. Multiple API requests may incur charges.</small>
 <button className="next" onClick={compose}>Generate story →</button></>}
 <button className="soft" onClick={()=>load({...sys.sample,defaultVoice:f.defaultVoice||'eSpeak'})}>Try a sample →</button>
 <button className="soft" onClick={()=>show('Scenes')}>Edit current draft →</button>
 <details><summary>Offline stories &amp; scheduling</summary>
  <button onClick={()=>task('Creating maths episode',async()=>load(await api('/lesson/'+Math.round(p.minutes*60)+'?voice='+encodeURIComponent(f.defaultVoice||''),{})))}>Offline maths episode</button> <button onClick={()=>task('Loading demo',async()=>load(await api('/mango')))}>आम का चोर · V5 demo</button>
 <button onClick={()=>task('Loading episode',async()=>load(await api('/bell')))}>घंटी का रहस्य · Hindi Piper</button>
 <small>Mango uses diagnostic speech. Bell requires licensed Hindi Piper models.</small>
{p.model&& <details><summary>Schedule automatic generation</summary><input type="datetime-local" value={start} onChange={e=>T(e.target.value)}/><label>Repeat every N days<input type="number" min="1" value={day} onChange={e=>D(+e.target.value)}/></label><button onClick={()=>task('Scheduling generation',()=>api('/schedule/'+day+'/'+Math.floor(new Date(start)/1000),{...p,language:f.language,defaultVoice:f.defaultVoice}))}>Schedule generation</button></details>} {live.plans.map(q=><p key={q.id}>{new Date(q.next*1000).toLocaleString()} · Every {q.days} days <button onClick={()=>action(q.id,'toggle')}>{q.paused?'Resume':'Pause'}</button><button onClick={()=>action(q.id,'cancel')}>Remove schedule</button></p>)}

 </details></article></div>}
 {panel==='Scenes'&&<>
 <div className="bar"><h2>Review your scenes</h2><button onClick={()=>show('Render')}>Next · Render →</button></div>
  <div className="reel"><b>Storyboard　{ix+1} / {f.scenes.length}</b><button className="soft" aria-label="Previous shot" disabled={!ix} onClick={()=>I(ix-1)}>‹</button><button className="soft" aria-label="Next shot" disabled={ix>=f.scenes.length-1} onClick={()=>I(ix+1)}>›</button></div>
  <div className="strip">{f.scenes.map((s,i)=><button key={i} aria-current={ix===i} draggable onDragStart={e=>e.dataTransfer.setData('application/x-scene',String(i))} onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault();const n=e.dataTransfer.getData('application/x-scene');if(n==='')return;const scenes=[...f.scenes];scenes.splice(i,0,...scenes.splice(Number(n),1));patch({scenes});I(i)}} className={i===ix?'':'soft'} onClick={()=>{I(i);show('Scene')}}><Shot s={s} f={f}/><span>{String(i+1).padStart(2,'0')}　{sys.roles[s.speaker]}</span><small>{s.camera} · {s.mood}</small></button>)}</div>
 <main id="editor"><div className="viewer"><Stage {...{scene,f,sys,edit,patch,act,select}}/>
 <small>{sys.cpu} threads · {sys.ram} GB RAM · {sys.free} GB free · {sys.gpu||'CPU'} · {sys.ffmpeg?'FFmpeg ready':'Install FFmpeg'}</small></div>

 <div className="inspector"><article><h2>Scene {ix+1} · {sys.roles[scene.speaker]}</h2>
  <p className="voice">{scene.recording?'WAV recording':voice==='eSpeak'?'Diagnostic speech':voice?(sys.voices.includes(voice)?'Voice · ':'Unavailable voice · ')+voice:'Configured voice'} · {scene.camera}</p><button disabled={!undo.length} onClick={()=>{I(Math.min(ix,undo.at(-1).scenes.length-1));R([...redo,f]);F(undo.at(-1));U(undo.slice(0,-1))}}>Undo</button><button disabled={!redo.length} onClick={()=>{I(Math.min(ix,redo.at(-1).scenes.length-1));U([...undo,f]);F(redo.at(-1));R(redo.slice(0,-1))}}>Redo</button>
 <label>Episode title<input maxLength="90" value={f.title} onChange={e=>patch({title:e.target.value})}/></label>
 <label>Dialogue<textarea rows="3" maxLength="350" value={scene.text} onChange={e=>edit({text:e.target.value})}/></label>
 <button onClick={()=>task('Creating voice preview',async()=>{let r=await fetch('/listen',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...f,target:0,scenes:[scene]})});if(!r.ok)throw Error(JSON.stringify((await r.json()).detail));let url=URL.createObjectURL(await r.blob()),a=new Audio(url);a.onended=()=>URL.revokeObjectURL(url);await a.play()})}>Hear voice</button>
 <button className="soft" onClick={()=>{patch({scenes:[...f.scenes,{...scene,text:'',english:'',recording:''}]});I(f.scenes.length)}}>+ Scene</button>

 <details><summary>Characters, movement &amp; captions</summary> <div className="grid">{select('Speaker',sys.roles[scene.speaker],sys.roles,v=>edit({speaker:sys.roles.indexOf(v),listener:0,recording:''}))}{select('Setting',sys.places[scene.place],sys.places,v=>edit({place:sys.places.indexOf(v)}))}</div>
 <label><input type="checkbox" checked={!!scene.courtyardCat} onChange={e=>edit({courtyardCat:e.target.checked})}/>Cat and bell insert</label><div className="grid">{select('Weather',scene.weather||'clear',['clear','rain','stars'],weather=>edit({weather}))}{select('Speech engine',scene.voice||'Inherit',['Inherit','eSpeak',...sys.voices],v=>edit({voice:v==='Inherit'?'':v,recording:''}))}</div>
 <label>English caption · optional<input value={scene.english} onChange={e=>edit({english:e.target.value})}/></label>
 <div className="grid">{Object.entries({motion:['gesture','stand','enter','exit','walk','sit','run','jump','turn','wave','point','bow'],camera:['pan','zoom','still','close','medium','reaction','shoulder','push','auto'],mood:['calm', 'happy', 'sad', 'surprise', 'angry', 'think', 'fear', 'confused', 'suspicious', 'excited', 'curious', 'embarrassed', 'confident', 'disappointed', 'laugh', 'proud', 'worried', 'relieved', 'stern', 'amused', 'shocked', 'doubtful', 'determined', 'sleepy', 'grateful'],sound:['bell','steps','birds','none']}).map(([k,a])=><div key={k}>{select(k,scene[k],a,v=>edit({[k]:v}))}</div>)}</div>
 <label><input type="checkbox" checked={scene.night} onChange={()=>edit({night:!scene.night})}/>Night</label>
 {[-1,1].map(n=><button className="soft" key={n} disabled={!f.scenes[ix+n]} onClick={()=>{const a=[...f.scenes];a.splice(ix,1);a.splice(ix+n,0,scene);patch({scenes:a});I(ix+n)}}>{n<0?'← Earlier':'Later →'}</button>)}

 </details><details><summary>Story files &amp; direction</summary> <input type="file" accept=".json" aria-label="Import story JSON" onChange={e=>{const file=e.target.files[0];if(file)task('Checking project',async()=>load(await api('/validate',JSON.parse(await file.text()))))}}/>
 <button className="soft" onClick={()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(f)]));a.download='episode.json';a.click()}}>Export story</button>
 <button className="soft" onClick={()=>task('Directing scenes',async()=>load(await api('/direct',f)))}>Auto-direct scenes</button>
 <small>Updates shots, listeners and gestures. Undo restores your previous choices.</small>
 <button className="soft" disabled={f.scenes.length===1} onClick={()=>{patch({scenes:f.scenes.filter((s,i)=>i!==ix)});I(Math.max(0,ix-1))}}>Remove</button>

 </details><button className="next" onClick={()=>show('Render')}>Next · Render →</button>
 </article></div></main></>}
 {panel==='Render'&&<div className="sheet"><article><small>STEP 03 / 04</small><h1>Make your video</h1>
 <p>{f.title} · {f.scenes.length} scenes · {f.language}</p>
  {select('Episode voice',f.defaultVoice||'Configured Piper',['Configured Piper',...sys.voices,'eSpeak'],v=>patch({defaultVoice:v==='Configured Piper'?'':v}))}
 <small>cast-local: offline role voices (synthetic). cast-piper: licensed Hindi models. Edge voices: online. {sys.localModels?.length===0?'No local Piper models detected.':''}</small>
 <div className="grid">{select('Mode',f.mode,sys.gpu?['Draft','Low','Standard','Ultra','GPU']:['Draft','Low','Standard','Ultra'],mode=>patch(mode==='Ultra'?{mode,height:1080,fps:30}:{mode}))}
 {select('Resolution',f.height,[720,1080,1440,2160],v=>patch({height:+v}))}{select('FPS',f.fps,[24,30,60],v=>patch({fps:+v}))}
 {select('Format',f.square?'1:1':f.vertical?'9:16':'16:9',['16:9','9:16','1:1'],v=>patch({vertical:v==='9:16',square:v==='1:1'}))}
 {['vertical','burn','top','music'].slice(1).map((k,i)=><label key={k}><input type="checkbox" checked={f[k]} onChange={()=>patch({[k]:!f[k]})}/>{['Burn captions','Top captions','Music'][i]}</label>)}</div>

 <details><summary>Advanced settings</summary> {['speed','pitch','size'].map((k,i)=><label key={k}>{['Voice speed','Pitch offset','Caption size'][i]} · {f[k]}<input type="range" min={[100,-15,16][i]} max={[220,15,36][i]} value={f[k]} onChange={e=>patch({[k]:+e.target.value})}/></label>)}
 <label>Video kbps · 0 for automatic<input type="number" min="0" max="80000" value={f.bitrate||0} onChange={e=>patch({bitrate:+e.target.value})}/></label><label>Watermark<input maxLength="35" value={f.watermark||''} onChange={e=>patch({watermark:e.target.value})}/></label><label>Encoder threads<input type="number" value={f.threads||2} min="1" max="12" onChange={e=>patch({threads:+e.target.value})}/></label>

 </details><button className="next" disabled={!online} onClick={()=>task('Submitting render',()=>submit('/render',f))}>Render {f.scenes.length} scenes →</button>
 {!online&&<p>Waiting for the local server…</p>}
 <button className="soft" onClick={()=>show('Scenes')}>← Scenes</button>
 <button className="soft" onClick={()=>task('Submitting render',()=>submit('/render?test=true',{...f,target:0,scenes:[scene]}))}>Test scene</button>
 <button className="soft" onClick={()=>task('Submitting vertical clip',async()=>{await submit('/render?test=true',{...f,vertical:true,square:false,target:0,scenes:[scene]})})}>Vertical scene clip</button><p>Duration follows speech. Ultra presets 1080p30 and requires Piper or WAV. Low mode repeats frames to save CPU.</p></article>

 </div>}
 {panel==='Download'&&<div className="output"><article><small>STEP 04 / 04</small>
 <h1>{!online?'Connecting…':job?.status==='done'?'Video ready':job?'Video · '+job.status:'Your videos'}</h1>
 {job&&<p>{job.title} · {job.step}</p>}
 {job?.status==='done'&&<a className="save" download href={'/media/'+job.id+'/movie.mp4'}>↓ Download MP4</a>}
 {!job&&<p>{tracked?'Checking render history…':'Render a video or find an earlier export below.'}</p>}
 <button className="soft" onClick={()=>show('Render')}>← Render settings</button>
 <button className="soft" onClick={()=>show('Story')}>New story</button></article>
  <Control {...{live,action,act,load,api,sys}}/>
 <Automation {...{api,act}}/>

 </div>}
  </div>
 {busy?<footer className="notice"><Wait label={busy}/></footer>:(msg||success)&&<footer className="notice" role={msg?'alert':'status'} onClick={()=>{M('');notify('')}}>{msg||success}<button aria-label="Dismiss">×</button></footer>}</>
}
createRoot(document.getElementById('root')).render(<Studio/>)
