"""Technical evidence and a separate human review rubric."""
import json,subprocess
from media_tools import tool
weights={'Character artwork':15,'Animation smoothness':15,'Voice naturalness':15,
         'Lip synchronization':10,'Facial expressions':10,'Background quality':10,
         'Body movement':10,'Camera direction':5,'Music and effects':5,'Storytelling':5}
def loudness(movie):
 p=subprocess.run([tool('ffmpeg'),'-hide_banner','-nostats','-i',str(movie),'-vn','-af',
 'loudnorm=I=-16:TP=-2:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
 data=json.JSONDecoder().raw_decode(p.stderr[p.stderr.rindex('{'):])[0]
 return {key:float(data[key]) if data[key] not in ('-inf','inf') else None for key in ('input_i','input_tp','input_lra')}
def valid_clip(path,seconds):
 try:
  data=json.loads(subprocess.check_output([tool('ffprobe'),'-v','error','-show_entries','stream=codec_type:format=duration','-of','json',str(path)],timeout=10))
  return {s['codec_type'] for s in data['streams']}=={'video','audio'} and abs(float(data['format']['duration'])-float(seconds))<.12
 except (ValueError,KeyError,subprocess.SubprocessError):return False
def review_page():
 return """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Studio · Human review</title><style>body{background:#17182a;color:#fff;font:16px/1.5 system-ui;max-width:840px;margin:3% auto;padding:1rem}
section{display:flex;flex-wrap:wrap;gap:1rem}article{flex:1;min-width:240px}video{width:100%;background:#10101a}
label{display:flex;justify-content:space-between;padding:.4rem;border-bottom:1px solid #43445b}input{max-width:180px}output{color:#ffdd89;font-size:22px}</style>
<h1>Studio · Human review</h1><section><article>Reference <input aria-label="Reference" type=file accept="video/*"><video controls></video></article>
<article>Studio <input aria-label="Studio" type=file accept="video/*"><video controls src="showcase/movie.mp4"></video></article></section>
<p>Select your reference locally. Compare matching shot types with headphones. Rate each from 0 to 10. Use 5 for a noticeable gap, 8 for close with visible differences and 10 for equivalent quality. This is your weighted opinion. It cannot certify similarity.</p>
<form></form><output>Awaiting all ten ratings</output>
<script>const weights="""+json.dumps(weights)+""";
document.querySelectorAll('article').forEach(a=>a.querySelector('input').onchange=e=>{
if(e.target.files[0]){a.querySelector('video').src=URL.createObjectURL(e.target.files[0]);document.forms[0].reset();update()}})
const f=document.forms[0];
for(let [name,w] of Object.entries(weights))f.insertAdjacentHTML('beforeend','<label>'+name+' · '+w+'%<input required type=number min=0 max=10 step=.1></label>');
function update(){document.querySelector('output').textContent=f.checkValidity()?'Human rating '+Object.values(weights).reduce((s,w,j)=>s+w*f.elements[j].value/10,0).toFixed(1)+' / 100':'Awaiting all ten ratings'}
f.oninput=update;f.onsubmit=e=>e.preventDefault()</script></html>"""
if __name__=='__main__':
 from pathlib import Path
 Path('Review.html').write_text(review_page(),'utf8')
