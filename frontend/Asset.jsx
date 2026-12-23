import React from 'react'
async function raster(file){
 const img=new Image(),url=URL.createObjectURL(file)
 try{
  img.src=url
  await img.decode()
  const canvas=document.createElement('canvas')
  const scale=Math.min(1,512/Math.max(img.width,img.height))
  canvas.width=Math.max(1,Math.round(img.width*scale))
  canvas.height=Math.max(1,Math.round(img.height*scale))
  canvas.getContext('2d').drawImage(img,0,0,canvas.width,canvas.height)
  return await new Promise(resolve=>canvas.toBlob(resolve))
 }finally{URL.revokeObjectURL(url)}
}
export default function Asset({act,scene,edit,field,title}){
 const image=field==='prop'
 return <div><label>{title}<input type="file" accept={image?'.png,.svg':'.wav'} onChange={e=>{
  const file=e.target.files[0]
  if(file)act(async()=>{
   const r=await fetch(image?'/prop':'/recording',{method:'POST',body:image?await raster(file):file})
   const result=await r.json()
   if(!r.ok)throw Error(result.detail)
   edit({[field]:result})
  })
 }}/></label>
 {scene[field]&&<button className="soft" onClick={()=>edit({[field]:''})}>Detach {field}</button>}</div>
}
