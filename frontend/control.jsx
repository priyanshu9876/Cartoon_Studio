import React,{useState,useEffect} from 'react'
const fmt=t=>Number.isFinite(t)?[Math.floor(t/3600),Math.floor(t/60)%60,Math.floor(t)%60].map(x=>String(x).padStart(2,'0')).join(':'):'—'
const date=t=>t?new Date(t*1000).toLocaleString():'—'
const mb=n=>((n||0)/1048576).toFixed(1)+' MB'
export default function Control({live,action,act,load,api,sys}){
 const [alerts,N]=useState(false)
 const [query,Q]=useState(''),[view,V]=useState('All'),[sort,S]=useState('Recent'),[grid,G]=useState(false),[archive,A]=useState(false),[dark,D]=useState(localStorage.dark!=='false')
 useEffect(()=>{localStorage.dark=dark;document.body.classList.toggle('dark',dark)},[dark])
 const latest=live.events?.[0]
 useEffect(()=>{if(alerts&&latest&&/Completed|Error|YouTube|failed/.test(latest.msg))new Notification(latest.msg)},[latest?.t])
 const jobs=live.jobs,done=jobs.filter(j=>j.status==='done'&&j.active)
 const sum=key=>done.reduce((a,j)=>a+key(j),0)
 const list=jobs.filter(j=>!!j.archived===archive&&(view==='All'||view===j.status)&&[j.title,j.id,date(j.created),j.height,j.mode,...(j.cast||[]).map(i=>sys.roles[i])].join(' ').toLowerCase().includes(query.toLowerCase())).sort((a,b)=>sort==='Recent'?b.created-a.created:sort==='Size'?(b.qa?.bytes||0)-(a.qa?.bytes||0):sort==='Duration'?(b.qa?.seconds||0)-(a.qa?.seconds||0):(b.active||0)-(a.active||0))
 const batch=(status,op)=>action(jobs.filter(j=>status.includes(j.status)).map(j=>j.id),op)
 return <section id="monitor">
 <div className="bar"><h2>Production monitor</h2>{'Notification' in window&&<button className="soft" onClick={async()=>N(!alerts&&await Notification.requestPermission()==='granted')}>{alerts?'Mute':'Desktop alerts'}</button>}<button className="soft" onClick={()=>D(!dark)}>{dark?'Light':'Dark'} mode</button><button onClick={()=>batch(['queued','running'],'pause')}>Pause all</button><button onClick={()=>batch(['paused'],'resume')}>Resume all</button>
 <button className="soft" onClick={()=>act(async()=>{let r=await fetch('/backup',{method:'POST'});if(!r.ok)throw Error('Backup failed');let a=document.createElement('a');a.href=URL.createObjectURL(await r.blob());a.download='studio.db';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000)})}>Backup database</button></div>
 <div className="stats"><span>CPU　{live.cpu??'—'}%<progress value={live.cpu||0} max="100"/></span><span>RAM　{live.ram??'—'}%<progress value={live.ram||0} max="100"/></span><span>Video time<br/><b>{fmt(sum(j=>j.qa?.seconds||0))}</b></span><span>Active time<br/><b>{fmt(sum(j=>j.active))}</b></span><span>Mean per job<br/><b>{fmt(sum(j=>j.active)/done.length)}</b></span><span>MP4 files<br/><b>{mb(sum(j=>j.qa?.bytes))}</b></span></div>
 {jobs.filter(j=>['running','pausing','stopping'].includes(j.status)).map(j=>{
 const frac=(j.units||0)/j.total,path='/preview/'+j.id
 return <article className="running" key={j.id}><div>{j.frame!=null&&j.units<j.total&&<img src={path+'?t='+j.updated}/>}</div><div><b>{j.title}</b><p>{j.step} · {j.status}</p><progress max="1" value={frac}/><p>{j.n} / {j.total} scenes · {Math.floor(100*frac)}% animation · {j.frame||0} / {j.frames||'—'} frames in scene</p>
 <p>Elapsed {fmt(Date.now()/1000-j.started)}　Active {fmt(j.active)} · {j.renderRate?.toFixed(1)} output fps<br/>ETA {frac>0&&frac<1?fmt(j.active*(1-frac)/frac):'Measuring'}　·　{mb(j.size)} intermediate clips</p>
 <button onClick={()=>action(j.id,'pause')}>Pause</button><button className="soft" onClick={()=>action(j.id,'stop')}>Cancel</button></div></article>})}
 <details><summary>Activity log & generation times</summary>{done.slice(0,12).map(j=><div key={j.id}>{j.title} · {fmt(j.active)}<progress value={j.active} max={Math.max(...done.map(k=>k.active))}/></div>)}<div className="logs">{live.events?.map((e,i)=><p key={i}>{date(e.t)}　{e.id.slice(0,7)}　{e.msg}</p>)}</div></details>
 <div className="bar"><h2>Video history</h2><button onClick={()=>G(!grid)}>{grid?'List':'Grid'}</button><button className="soft" onClick={()=>A(!archive)}>{archive?'Back to projects':'Archived'}</button></div>
 <div className="grid"><input type="search" value={query} onChange={e=>Q(e.target.value)} placeholder="Title, character, ID, date or resolution"/><div className="grid">{[[view,V,['All','queued','running','done','paused','failed','cancelled']],[sort,S,['Recent','Size','Duration','Active time']]].map(([v,fn,choices],i)=><select key={i} value={v} onChange={e=>fn(e.target.value)}>{choices.map(x=><option key={x}>{x}</option>)}</select>)}</div></div>
 <div className={grid?'grid':''}>{list.map(j=>{
 const path='/media/'+j.id+'/',qa=j.qa
 return <article key={j.id} className="job"><h2>{j.title}</h2><p>{date(j.created)}　·　{j.status}　·　{j.step}　·　{j.n}/{j.total} scenes</p>
 {j.status==='done'&&<><video controls preload="none" poster={path+'cover.jpg'} src={path+'movie.mp4'}/><p>{qa?.resolution}　{j.mode}　{mb(qa?.bytes)}　·　Generated in {fmt(j.active)}</p>
 {qa?.audio&&<small>{qa.audio.input_i??"—"} LUFS · {qa.audio.input_tp??"—"} dBTP · A/V duration difference {qa.avDifferenceMs} ms</small>}
 {qa&&<p className={qa.issues.length?'warn':'ok'}>{qa.issues.join(' / ')||'Media checks passed'}</p>}
 {['movie.mp4','cover.jpg','story.json','hi.srt','hi.vtt',...(qa?['quality.json']:[])].map(k=><a download key={k} href={path+k}>{k}　</a>)}
 <p><a href={'/publish?job='+j.id}>Review for YouTube →</a>　{j.published&&<a href={'https://youtu.be/'+encodeURIComponent(j.published)}>View upload</a>}</p>
 <button className="soft" onClick={()=>act(async()=>{const film=await api(path+'story.json');if(!film.scenes.every(s=>s.english))throw Error('Add English to every scene before rendering');location.href=path+'en.srt'})}>English SRT</button>
 <a download href={path+'audio.m4a'}> Audio </a></>}
 <details><summary>Timing & project details</summary><p>{j.id}<br/>Queued {date(j.created)} · Started {date(j.started)} · Finished {date(j.finished)}<br/>Wait {fmt(j.started-j.created)} · Active {fmt(j.active)} · Paused {fmt(j.pausedSeconds||0)} · Total {fmt(j.finished-j.created)}<br/>{j.words} words · {j.fps} fps · {j.target||'No'} target seconds · {(j.cast||[]).map(i=>sys.roles[i]).join(', ')}</p>
 {Object.entries(j.times||{}).map(([k,t])=><div key={k}>{k}　{t.toFixed(2)}s</div>)}</details>
 <button onClick={()=>act(async()=>{load(await api('/source/'+j.id));location.hash='editor'})}>Edit copy</button>
 {['queued','running'].includes(j.status)&&<button onClick={()=>action(j.id,'pause')}>Pause</button>}
 {j.status==='queued'&&<button onClick={()=>action(j.id,'first')}>Move to front</button>}
 {j.status==='paused'&&<button onClick={()=>action(j.id,'resume')}>Resume</button>}
 {['queued','paused','running'].includes(j.status)&&<button className="soft" onClick={()=>action(j.id,'stop')}>Cancel</button>}
 {['failed','cancelled'].includes(j.status)&&<button onClick={()=>action(j.id,'retry')}>Retry</button>}
 {['done','failed','cancelled'].includes(j.status)&&<><button className="soft" onClick={()=>action(j.id,'archive')}>{archive?'Restore':'Archive'}</button><button className="soft" onClick={()=>confirm('Delete local render and all files?')&&action(j.id,'delete')}>Delete</button></>}</article>})}</div>
 </section>
}
