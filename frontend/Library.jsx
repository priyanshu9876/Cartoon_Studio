import React,{useState} from 'react'
export default function Library({sys,scene,edit,f}){
 const [cast,setCast]=useState(true)
 return <details><summary>Browse cast & locations</summary>
 <div className="bar"><button className={cast?'':'soft'} onClick={()=>setCast(true)}>22 characters</button><button className={cast?'soft':''} onClick={()=>setCast(false)}>25 settings</button></div>
 <div className="picker">{(cast?sys.roles:sys.places).map((name,id)=><button key={name} className={id===(cast?scene.speaker:scene.place)?'':'soft'} onClick={()=>edit(cast?{speaker:id,listener:0,recording:''}:{place:id})}>
 <img loading="lazy" alt="" src={'/library/'+(cast?'actor':'place')+id+'.webp'}/>{cast?f.cast?.[id]?.name||name:name}</button>)}</div>
 <small>Original designs. Your custom costume and lighting appear in the preview.</small></details>
}
