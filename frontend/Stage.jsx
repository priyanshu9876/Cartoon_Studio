import Library from './Library.jsx'
import Asset from './Asset.jsx'
import React,{useEffect,useState} from 'react'
export default function Stage({scene,f,sys,edit,patch,act,select}){
 const [url,setUrl]=useState(''),[time,seek]=useState(.7),[error,fail]=useState('')
 const [drawing,draw]=useState(true)
 const id=scene.speaker
 const profile=f.cast?.[id]||{name:'',coat:sys.colors[id],hair:sys.castCatalog?.[id]?.hair||'turban',voice:''}
 const change=o=>patch({cast:{...f.cast,[id]:{...profile,...o}}})
 useEffect(()=>{
  draw(true);fail('')
  const ctl=new AbortController()
  let current=true,src
  const timer=setTimeout(async()=>{
   try{
    const r=await fetch('/stage?t='+time,{signal:ctl.signal,method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...f,title:f.title||'Draft',scenes:[{...scene,text:scene.text||'…'}]})})
    if(!r.ok)throw Error('Check scene and render settings')
    const blob=await r.blob()
    if(current){src=URL.createObjectURL(blob);setUrl(src);fail('')}
   }catch(e){if(current)fail(e.message)}finally{if(current)draw(false)}
  },130)
  return ()=>{current=false;ctl.abort();clearTimeout(timer);if(src)URL.revokeObjectURL(src)}
 },[f,scene,time])
 return <article className="stage"><div className="eyebrow">SHOT PREVIEW　 /　{sys.places[scene.place]}</div>
 {error?<p>{error}</p>:<div className="screen" aria-busy={drawing}>{drawing&&<span className="drawing" role="status">Drawing scene…</span>}{url&&<img alt="Current scene" src={url}/>}</div>}
 <label>Pose at {Number(time).toFixed(1)} s · silent preview<input type="range" min="0" max="3" step=".05" value={time} onChange={e=>seek(+e.target.value)}/></label>
 <div className="grid">{select('Lighting',f.style||'Classic',['Classic','Dawn','Sunset'],style=>patch({style}))}
 {select('Listener',scene.listener?sys.roles[scene.listener]:'Auto',['Auto',...sys.roles.slice(1).filter(x=>x!==sys.roles[id])],v=>edit({listener:Math.max(0,sys.roles.indexOf(v))}))}</div>
 <Library {...{sys,scene,edit,f}}/>
 <details><summary>Character studio · {profile.name||sys.roles[id]}</summary>
 <label>Character name<input value={profile.name} maxLength="45" onChange={e=>change({name:e.target.value})}/></label>
 {id!==0&&<div className="grid"><label>Costume<input type="color" value={profile.coat} onChange={e=>change({coat:e.target.value})}/></label>{select('Hair',profile.hair,['bun','silver','turban','short'],hair=>change({hair}))}</div>}
 {select('Character voice',profile.voice||'Episode default',['Episode default',...sys.voices,'eSpeak'],v=>change({voice:v==='Episode default'?'':v}))}
 <button onClick={()=>act(async()=>localStorage.setItem('cast',JSON.stringify(f.cast||{})))}>Save cast locally</button>
 <button className="soft" onClick={()=>act(async()=>{if(!localStorage.cast)throw Error('Save a cast first');patch({cast:JSON.parse(localStorage.cast)})})}>Apply saved cast</button></details>
 <details><summary>Import dialogue · PCM WAV</summary>
 <p>Replaces speech for this line. Recordings stay on this computer. Up to 120 seconds and 24 MB.</p>
 <input type="file" accept=".wav" onChange={e=>{const file=e.target.files[0];if(file)act(async()=>{const r=await fetch('/recording',{method:'POST',body:file}),x=await r.json();if(!r.ok)throw Error(x.detail);edit({recording:x})})}}/>
 {scene.recording&&<button onClick={()=>edit({recording:''})}>Remove recording from line</button>}</details>
 <details><summary>Scene assets</summary><Asset {...{act,scene,edit}} field="prop" title="Handheld prop · PNG or SVG"/><Asset {...{act,scene,edit}} field="soundtrack" title="Music · PCM WAV"/><small>Enable Music in render settings for this track. Handheld props appear on visible speakers.</small></details>
 </article>
}
