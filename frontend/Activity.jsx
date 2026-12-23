import React,{useState,useEffect} from 'react'

export function Wait({label}){
 const [seconds,set]=useState(0)
 useEffect(()=>{
  const start=Date.now()
  const timer=setInterval(()=>set(Math.floor((Date.now()-start)/1000)),1000)
  return ()=>clearInterval(timer)
 },[])
 return <div className="waiting"><b role="status">{label}…</b>
 <progress aria-label={label}/>
 <small>{seconds}s elapsed · Keep this tab open</small></div>
}

export function Activity({jobs,online,tracked,clear}){
 const active=jobs.find(j=>['running','stopping','pausing'].includes(j.status))
 const mine=jobs.find(j=>j.id===tracked)
 const waiting=jobs.filter(j=>j.status==='queued')
 const terminal=mine&&!['running','queued','stopping','pausing'].includes(mine.status)
 const job=active||waiting[0]
 if(!job&&!tracked)return null
 const pct=job?.total?Math.min(100,Math.floor(100*(job.units??job.n??0)/job.total)):0
 return <aside className="activity">
 {!online?<span role="status">Reconnecting · Render status unavailable</span>:<>
 {terminal&&<div role="status"><a href="#monitor">{mine.status==='done'?'Video ready · View result':'Render '+mine.status} · {mine.title}</a> <button aria-label="Dismiss result" onClick={clear}>×</button></div>}
 {job&&<a href="#monitor">
 <strong>{active?job.step||job.status:'Waiting to render'} · {job.title}</strong>
 {active&&<progress aria-label="Animation" max="100" value={pct}/>}
 {active&&pct+'% animated · '+(job.n||0)+'/'+job.total+' scenes · '}{waiting.length} queued · Monitor ↗</a>}
 {!mine&&tracked&&<span>Checking submitted render… <button onClick={clear}>Dismiss</button></span>}
 </>}
 </aside>
}
