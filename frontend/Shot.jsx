import React,{useEffect,useRef,useState} from 'react'
// Only draw visible storyboard cells. Drop stale previews on edits.
export default function Shot({s,f}){
 const ref=useRef(null),[url,set]=useState(''),[visible,show]=useState(false)
 const body=JSON.stringify({title:'Shot',scenes:[{...s,text:'…'}],style:f.style,cast:f.cast,burn:false})
 useEffect(()=>{
  const observer=new IntersectionObserver(([entry])=>show(entry.isIntersecting))
  observer.observe(ref.current)
  return ()=>observer.disconnect()
 },[])
 useEffect(()=>{
  if(!visible)return
  const ctl=new AbortController()
  let src
  const timer=setTimeout(async()=>{
   try{
    const r=await fetch('/stage?t=1.35',{method:'POST',body,signal:ctl.signal,headers:{'Content-Type':'application/json'}})
    if(!r.ok)return
    const blob=await r.blob()
    if(!ctl.signal.aborted){src=URL.createObjectURL(blob);set(src)}
   }catch{}
  },240)
  return ()=>{ctl.abort();clearTimeout(timer);if(src)URL.revokeObjectURL(src);set('')}
 },[body,visible])
 return <img ref={ref} draggable={false} alt="" src={url||'/library/place'+s.place+'.webp'}/>
}
