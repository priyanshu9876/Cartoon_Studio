const $=id=>document.getElementById(id), tabs=[...document.querySelectorAll('nav button')]
const keys='story title description hashtags tags chapters category language kids synthetic visibility date headline ink shade size position'.split(' ')
const values=()=>Object.fromEntries(keys.map(k=>[k,$(k).value]))
const initial=values()
let busy=false, current='', background, timer, paused=false, resume, epoch=0
const db='cartoon.v2', work=db+'.work'
function show(i){
 tabs.forEach((b,j)=>b.classList.toggle('active',j===i))
 document.querySelector('main').hidden=i>1
 $('notes').hidden=$('meta').hidden=i!==0
 $('art').hidden=i!==1
 $('library').hidden=i!==2
 $('stats').hidden=i!==3
 if(i===2)render()
}
tabs.forEach((b,i)=>b.onclick=()=>show(i))
function fullDescription(){return ['description','chapters','hashtags'].map(val).filter(Boolean).join('\n\n')}
function validChapters(){
 if(!val('chapters'))return true
 const times=val('chapters').split('\n').map(line=>{
 const m=line.trim().match(/^(?:(\d+):)?(\d{1,2}):([0-5]\d)\s+\S/)
 return m&&(!m[1]||+m[2]<60)?+(m[1]||0)*3600+60*m[2]+Number(m[3]):NaN
 })
 return times.length>=3&&times[0]===0&&times.every((t,i)=>!i||t-times[i-1]>=10)&&(!Number.isFinite($('preview').duration)||$('preview').duration-times.at(-1)>=10)
}
$('mark').onclick=()=>{
 if(!val('marker'))return say('Enter a chapter name.')
 const t=Math.floor($('preview').currentTime)
 $('chapters').value=[val('chapters'),Math.floor(t/60)+':'+String(t%60).padStart(2,'0')+' '+val('marker')].filter(Boolean).join('\n')
 $('marker').value=''
 update()
}
function update(save=true){
 const bytes=new Blob([fullDescription()]).size
 const tags=val('tags').split(',').map(s=>s.trim()).filter(Boolean).map(s=>s.includes(' ')?'"'+s+'"':s).join(',').length
 $('limits').textContent='Title '+val('title').length+'/100 · Description '+bytes+'/5000 bytes · Tags '+tags+'/500'
 $('limits').style.color=bytes>5000||tags>500?'#bf253a':''
 $('when').hidden=val('visibility')!=='scheduled'
 $('watch').textContent=(val('title')||'Your title')+'\n\n'+fullDescription()
 $('summary').textContent=[$('attach').checked?'Custom thumbnail':'Automatic thumbnail',validChapters()?'':'Check chapter times'].filter(Boolean).join(' · ')
 draw()
 if(save){
 clearTimeout(timer)
 $('saved').textContent='Saving…'
 timer=setTimeout(cache,300)
 }
}
function snapshot(){return {data:values(),file:$('file').files[0]?.name||'',time:Date.now(),notify:$('notify').checked}}
function cache(){
 try{localStorage.setItem(work,JSON.stringify({...snapshot(),current}));$('saved').textContent='Autosaved locally'}
 catch{$('saved').textContent='Storage unavailable'}
}
document.addEventListener('input',e=>{if(keys.includes(e.target.id)||['attach','notify'].includes(e.target.id))update()})
window.addEventListener('pagehide',()=>{if($('saved').textContent==='Saving…')cache()})
function list(){return JSON.parse(localStorage.getItem(db)||'[]')}
function write(rows){localStorage.setItem(db,JSON.stringify(rows))}
function record(j,a){write([{...snapshot(),id:crypto.randomUUID(),video:j.id,channel:a.name},...list()])}
function loadDraft(row={},id=''){
 clearTimeout(timer)
 current=id
 $('file').value=''
 $('file').onchange()
 for(const k of keys)$(k).value=row.data?.[k]??initial[k]
 $('notify').checked=row.notify!==false
 show(0)
 update()
 say(row.file?'Reselect video: '+row.file+' · Recreate any custom image.':'Ready to edit.')
}
$('save').onclick=()=>{
 try{
 const id=current||crypto.randomUUID()
 write([{...snapshot(),id},...list().filter(x=>x.id!==id)])
 current=id
 cache()
 say('Draft saved in Library.')
 if(!$('library').hidden)render()
 }catch{say('Could not save draft. Check browser storage.')}
}
$('fresh').onclick=()=>{if(confirm('Replace current workspace? Save a draft first to keep it.'))loadDraft()}
function link(id){
 const a=document.createElement('a')
 a.href='https://youtu.be/'+encodeURIComponent(id)
 a.target='_blank'
 a.rel='noopener'
 a.textContent='Watch on YouTube'
 a.style.color='#6040cd'
 return a
}
function render(){
 $('cards').replaceChildren()
 for(const row of list()){
 if(![row.data.title,row.file].join(' ').toLowerCase().includes(val('search').toLowerCase()))continue
 const box=document.createElement('article'), title=document.createElement('h2'), sub=document.createElement('p')
 title.textContent=row.data.title||row.file||'Untitled'
 sub.textContent=(row.video?'Uploaded · '+row.channel:'Draft')+' · '+new Date(row.time).toLocaleString()+' · '+row.file
 box.append(title,sub)
 if(row.video)box.append(link(row.video))
 for(const action of row.video?['Duplicate','Remove']:['Open','Duplicate','Remove']){
 const b=document.createElement('button')
 b.textContent=action
 b.onclick=()=>{
 if(action==='Remove'){
 if(!confirm('Remove local entry only?'))return
 write(list().filter(x=>x.id!==row.id))
 if(current===row.id){current='';cache()}
 render()
 }else if(confirm('Replace current workspace with this draft?'))loadDraft(row,action==='Open'?row.id:'')
 }
 box.append(b)
 }
 $('cards').append(box)
 }
 if(!$('cards').childElementCount)$('cards').textContent='No matching saved entries.'
}
$('search').oninput=render
function download(blob,name){
 const a=document.createElement('a')
 a.href=URL.createObjectURL(blob)
 a.download=name
 a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),10000)
}
$('backup').onclick=()=>download(new Blob([JSON.stringify(list(),null,2)]),'studio-library.json')
$('restore').onchange=async e=>{
 const f=e.target.files[0]
 if(!f)return
 try{
 if(f.size>5000000)throw Error()
 const rows=JSON.parse(await f.text())
 if(!Array.isArray(rows)||!rows.every(r=>r&&keys.every(k=>typeof r.data[k]==='string')&&typeof r.file==='string'&&Number.isFinite(r.time)&&(!r.video||typeof r.video==='string')))throw Error()
 write([...rows.map(r=>({...r,id:crypto.randomUUID()})),...list()])
 render()
 say('Library imported.')
 }catch{say('Invalid backup or storage full.')}
 e.target.value=''
}
const detailsText=()=>[val('title'),fullDescription(),'Tags: '+val('tags')].join('\n\n')
$('copy').onclick=async()=>{try{await navigator.clipboard.writeText(detailsText());say('Copied.')}catch{say('Clipboard unavailable. Try Export text.')}}
$('download').onclick=()=>download(new Blob([detailsText()]),'details.txt')
function resetMedia(){
 epoch++
 background?.close?.()
 background=null
 $('image').value=''
 $('attach').checked=false
 $('marker').value=''
 draw()
}
function reportFile(f){
 $('info').textContent=f?f.name+' · '+(f.size/1048576).toFixed(1)+' MB':'Drop a video here or browse your files'
 update()
}
const player=$('preview')
player.onloadedmetadata=()=>{$('info').textContent+=' · '+player.videoWidth+' × '+player.videoHeight+' · '+Math.round(player.duration)+'s';update(false)}
player.onerror=()=>{if($('file').files.length)say('Browser cannot preview this format. Try H.264 MP4.')}
document.ondragover=e=>e.preventDefault()
document.ondrop=e=>{
 e.preventDefault()
 if(busy||!e.dataTransfer.files[0]?.type.startsWith('video/'))return
 $('file').files=e.dataTransfer.files
 $('file').onchange()
 show(0)
}
const canvas=$('canvas'), ctx=canvas.getContext('2d')
function draw(){
 const g=ctx.createLinearGradient(0,0,1280,720)
 g.addColorStop(0,'#342182');g.addColorStop(1,'#ec578a')
 ctx.fillStyle=g;ctx.fillRect(0,0,1280,720)
 if(background){
 const w=background.width,h=background.height,s=Math.max(1280/w,720/h)
 ctx.drawImage(background,(1280-w*s)/2,(720-h*s)/2,w*s,h*s)
 }
 ctx.fillStyle='rgba(0,0,0,'+$('shade').value/100+')';ctx.fillRect(0,0,1280,720)
 const size=+$('size').value
 ctx.font='900 '+size+'px sans-serif'
 ctx.fillStyle=$('ink').value
 ctx.textBaseline='middle'
 ctx.lineWidth=8;ctx.strokeStyle='#11162a'
 let lines=['']
 for(const word of $('headline').value.trim().split(/\s+/)){
 const next=(lines.at(-1)+' '+word).trim()
 if(ctx.measureText(next).width>1160&&lines.at(-1)&&lines.length<3)lines.push(word)
 else lines[lines.length-1]=next
 }
 let y=({Top:50+size/2,Center:360-(lines.length-1)*size*.56,Bottom:670-size/2-(lines.length-1)*size*1.12})[$('position').value]
 for(const line of lines){ctx.strokeText(line,56,y,1160);ctx.fillText(line,56,y,1160);y+=size*1.12}
}
async function picture(src){
 const rev=++epoch
 try{
 if(src===player){const temp=document.createElement('canvas');temp.width=player.videoWidth;temp.height=player.videoHeight;temp.getContext('2d').drawImage(player,0,0);src=temp}
 const img=await createImageBitmap(src)
 if(rev!==epoch||busy)return img.close()
 background?.close()
 background=img
 draw()
 say('Thumbnail updated.')
 }catch{say('Choose a valid image or wait for the video to load.')}
}
$('capture').onclick=()=>picture(player)
$('image').onchange=e=>picture(e.target.files[0])
$('clearArt').onclick=()=>{resetMedia();update()}
function jpg(){return new Promise((resolve,reject)=>canvas.toBlob(b=>b?resolve(b):reject(Error('Image export failed')),'image/jpeg',.91))}
$('jpeg').onclick=async()=>download(await jpg(),'thumbnail.jpg')
function disconnect(){
 document.getElementById('report').textContent=''
 auth=null
 $('logout').hidden=true
 $('login').textContent='Sign in with Google'
 $('channel').textContent='No channel connected'
 $('numbers').textContent='Connect your channel to view statistics and recent videos.'
 $('recent').replaceChildren()
 say('Disconnected locally.')
}
$('logout').onclick=disconnect
$('refresh').onclick=async()=>{
 const a=auth
 if(!a)return say('Connect Google first.')
 const get=path=>request('https://www.googleapis.com/youtube/v3/'+path,{headers:{Authorization:'Bearer '+a.token}})
 try{
 const c=(await get('channels?part=statistics,contentDetails&mine=true')).items.find(x=>x.id===a.id)
 if(auth!==a)return
 const s=c.statistics
 $('numbers').textContent=[s.hiddenSubscriberCount?'Hidden subscribers':Number(s.subscriberCount).toLocaleString()+' subscribers',Number(s.viewCount).toLocaleString()+' views',s.videoCount+' public videos'].join(' · ')
 const videos=await get('playlistItems?part=snippet&maxResults=10&playlistId='+encodeURIComponent(c.contentDetails.relatedPlaylists.uploads))
 if(auth!==a)return
 $('recent').replaceChildren()
 for(const {snippet:v} of videos.items){
 const p=document.createElement('p')
 p.append(v.title+' · ',link(v.resourceId.videoId))
 $('recent').append(p)
 }
 say('Channel refreshed.')
 }catch(e){say(e.message)}
}
function lock(on){
 busy=on
 if(on){$('meter').removeAttribute('value');$('meter').hidden=false}
 document.querySelectorAll('button,input,textarea,select').forEach(c=>c.disabled=on&&c.id!=='pause')
 if(!on)$('meter').hidden=$('pause').hidden=true
}
$('pause').onclick=()=>{
 paused=!paused
 $('pause').textContent=paused?'Resume':'Pause'
 if(paused)say('Pausing after this chunk…')
 else resume?.()
}
const api='https://www.googleapis.com/upload/youtube/v3/'
async function transfer(f,a,data){
 const start=await fetch(api+'videos?uploadType=resumable&part=snippet,status&notifySubscribers='+$('notify').checked,{
 method:'POST',headers:{Authorization:'Bearer '+a.token,'Content-Type':'application/json','X-Upload-Content-Type':f.type,'X-Upload-Content-Length':String(f.size)},body:JSON.stringify(data)})
 if(!start.ok)throw Error((await start.json()).error?.message||'Cannot start upload')
 const session=start.headers.get('location')
 if(!session||new URL(session).origin!=='https://www.googleapis.com')throw Error('Upload session unavailable')
 let offset=0,failures=0,probe=false
 paused=false
 $('pause').textContent='Pause'
 $('meter').hidden=$('pause').hidden=false
 while(offset<f.size||probe){
 if(paused){say('Paused. Keep this tab open.');await new Promise(r=>resume=r);resume=null}
 const end=Math.min(f.size,offset+4*1024*1024)
 $('meter').value=100*offset/f.size
 say((probe?'Checking upload':'Uploading')+' · '+Math.floor($('meter').value)+'% · Keep this tab open.')
 let r
 try{
 r=await fetch(session,{method:'PUT',headers:{'Content-Type':f.type,'Content-Range':'bytes '+(probe?'*':offset+'-'+(end-1))+'/'+f.size},body:probe?new Blob():f.slice(offset,end),signal:AbortSignal.timeout(180000)})
 }catch{r=null}
 if(!r||r.status>=500||r.status===429){
 if(++failures>4)throw Error('Upload interrupted.')
 await new Promise(r=>setTimeout(r,1000*2**failures))
 probe=true
 continue
 }
 if(r.ok){$('meter').value=100;return r.json()}
 if(r.status!==308)throw Error((await r.json()).error?.message||'Upload failed')
 const range=r.headers.get('range')?.match(/^bytes=0-(\d+)$/i)
 const next=range?Number(range[1])+1:0
 if(next<offset||next>end||(!probe&&next===offset))throw Error('Cannot verify upload position.')
 if(next>offset)failures=0
 offset=next
 probe=false
 }
 throw Error('Missing final upload confirmation.')
}
async function setThumb(id,token){
 say('Video received. Setting thumbnail…')
 await request(api+'thumbnails/set?uploadType=media&videoId='+encodeURIComponent(id),{method:'POST',headers:{Authorization:'Bearer '+token,'Content-Type':'image/jpeg'},body:await jpg()})
}
window.addEventListener('DOMContentLoaded',()=>{
 try{
 const row=JSON.parse(localStorage.getItem(work))
 if(row)return loadDraft(row,row.current)
 }catch{say('Local restore unavailable.')}
 update(false)
})
window.addEventListener('DOMContentLoaded',async()=>{
 const id=new URLSearchParams(location.search).get('job')
 if(!/^[a-f0-9]{32}$/.test(id))return
 const path='/media/'+id+'/'
 if(val('title')&&!confirm('Replace current workspace with rendered episode?'))return
 lock(true)
 try{
 say('Loading rendered episode…')
 const f=await request(path+'story.json')
 const blob=async name=>{const r=await fetch(path+name);if(!r.ok)throw Error('Missing render');return r.blob()}
 const dt=new DataTransfer()
 dt.items.add(new File([await blob('movie.mp4')],id+'.mp4',{type:'video/mp4'}))
 const image=await blob('cover.jpg')
 loadDraft()
 $('file').files=dt.files
 $('file').onchange()
 $('story').value=f.scenes.map(s=>s.text).join('\n')
 $('title').value=f.title
 $('language').value='hi'
 $('description').value=f.title+'\n\n'+f.scenes.slice(0,2).map(s=>s.text).join(' ')
 $('tags').value='Hindi cartoon, Hindi kahani, '+f.title
 $('hashtags').value='#HindiKahani #Animation'
 background=await createImageBitmap(image)
 $('shade').value=0
 $('attach').checked=true
 update()
 history.replaceState(null,'','/publish')
 say('Review private upload and audience. Suggested playlist · Hindi Kahani')
 }catch(e){say(e.message)}finally{lock(false)}
})
$('reports').onclick=()=>{
 const a=auth, money=$('money').checked
 if(!a||!window.google?.accounts)return say('Connect Google first.')
 const scope='https://www.googleapis.com/auth/'
 google.accounts.oauth2.initTokenClient({client_id:client,scope:scope+'youtube.readonly '+scope+'yt-analytics.readonly'+(money?' '+scope+'yt-analytics-monetary.readonly':''),error_callback:()=>say('Authorization cancelled.'),callback:async result=>{
 try{
 const token=result.access_token
 if(!token||(await channel(token)).id!==a.id||auth!==a)throw Error('Choose the connected channel.')
 const date=n=>new Date(Date.now()-86400000*n).toISOString().slice(0,10)
 const load=async extra=>{
 const qs=new URLSearchParams({ids:'channel==MINE',startDate:date(30),endDate:date(3),...extra})
 const data=await request('https://youtubeanalytics.googleapis.com/v2/reports?'+qs,{headers:{Authorization:'Bearer '+token}})
 return [data.columnHeaders.map(x=>x.name).join(' · '),...(data.rows||[['No data']]).map(row=>row.join(' · '))].join('\n')
 }
 const queries=[{metrics:'views,estimatedMinutesWatched,averageViewDuration'},{metrics:'views',dimensions:'video',sort:'-views',maxResults:10},{metrics:'views',dimensions:'insightTrafficSourceType',sort:'-views'}]
 if(money)queries.push({metrics:'estimatedRevenue',currency:'USD'})
 const results=await Promise.all(queries.map(q=>load(q).catch(e=>e.message)))
 if(auth===a)$('report').textContent=results.join('\n\n')
 }catch(e){say(e.message)}
 }}).requestAccessToken({prompt:'select_account'})
}
