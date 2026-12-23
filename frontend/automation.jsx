import React,{useState,useEffect} from 'react'
export default function Automation({api,act}){
 const [state,X]=useState({accounts:[],posts:[]}),[p,P]=useState({channel:'',kids:'',synthetic:'',limit:1,interval:120,publicHour:-1})
 const refresh=()=>api('/automation').then(X).catch(()=>{})
 const send=(path,body={})=>act(async()=>{await api(path,body);await refresh()})
 useEffect(()=>{refresh();const t=setInterval(refresh,10000);return()=>clearInterval(t)},[])
 return <details><summary>YouTube automation · {state.policy?'Enabled · '+state.policy.channel:'Manual review'}</summary>
 <p>Only newly queued full renders that pass media checks qualify. Test scenes are excluded. Keep this server running. A public schedule publishes the next day in this computer's local time.</p>
 <button onClick={()=>send('/connect')}>Connect via desktop OAuth</button>
 {state.accounts.map(c=><p key={c.id}>{c.name} · {c.id} <button onClick={()=>send('/disconnect/'+c.id)}>Disconnect & stop</button></p>)}
 {state.policy?<><p>{state.policy.publicHour<0?'Private':'Public tomorrow at '+state.policy.publicHour+':00'} · {state.policy.limit} per 24 h · Kids {String(state.policy.kids)} · Synthetic {String(state.policy.synthetic)}</p><button onClick={()=>send('/disable')}>Stop future uploads</button></>:state.accounts.length>0&&<form onSubmit={e=>{e.preventDefault();if(confirm('Authorize future eligible uploads to '+p.channel+' with these disclosures? '+(p.publicHour<0?'Private.':'PUBLIC tomorrow at '+p.publicHour+':00 local time.')))send('/enable',{...p,kids:p.kids==='yes',synthetic:p.synthetic==='yes'})}}>
 <label>Channel<select required value={p.channel} onChange={e=>P({...p,channel:e.target.value})}><option value="">Choose</option>{state.accounts.map(c=><option key={c.id} value={c.id}>{c.name} · {c.id}</option>)}</select></label>
 {['kids','synthetic'].map((k,i)=><label key={k}>{i?'Realistic altered or synthetic content':'Made for kids'}<select required value={p[k]} onChange={e=>P({...p,[k]:e.target.value})}><option value="">Choose for this series</option><option>yes</option><option>no</option></select></label>)}
 <label>Publish<select value={p.publicHour} onChange={e=>P({...p,publicHour:+e.target.value})}><option value="-1">Keep private</option>{Array.from({length:24},(_,i)=><option value={i} key={i}>Public tomorrow at {i}:00</option>)}</select></label>
 <label>Max per 24h<input required type="number" min="1" max="20" value={p.limit} onChange={e=>P({...p,limit:+e.target.value})}/></label>
 <label>Minimum minutes apart<input required type="number" min="10" max="1440" value={p.interval} onChange={e=>P({...p,interval:+e.target.value})}/></label>
 <button>Authorize automation</button></form>}
 {state.posts.map(j=><p key={j.id}>{j.id.slice(0,7)} · {j.state} · {j.detail}</p>)}
 </details>
}
