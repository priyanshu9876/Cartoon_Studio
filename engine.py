from lips import Event,track
from media_tools import tool
import ctypes as c, threading, math, subprocess, wave, json, os, shutil
from pathlib import Path
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from pydantic import BaseModel,Field
from typing import Literal
import espeakng_loader as es
from cast_profiles import CAST, roles, colors, edge_settings, piper_model
places=['दरबार','बगीचा','बाज़ार','नदी','गाँव','जंगल','महल','आँगन','सड़क','सिंहासन कक्ष','गलियारा','घर']
places+=['पहाड़','झरना','पाठशाला','खेत','शहर','कमल ताल','किला','आम बाग','पुल','पुस्तकालय','नदी घाट','मरुस्थल','समुद्र तट']
class Profile(BaseModel):
 name:str=Field(default='',max_length=45)
 coat:str=Field(default='#467373',pattern='^#[a-fA-F0-9]{6}$')
 hair:Literal['turban','bun','short','silver']='turban'
 voice:str=Field(default='',pattern=r'^[A-Za-z0-9_.-]*$')
class Scene(BaseModel):
 voice:str=Field(default='',max_length=100,pattern=r'^[A-Za-z0-9_.-]*$')
 courtyardCat:bool=False
 weather:Literal['clear','rain','stars']='clear'
 speaker:int=Field(ge=0,le=21)
 listener:int=Field(default=0,ge=0,le=21)
 prop:str=Field(default='',pattern="^([0-9a-f]{64})?$")
 soundtrack:str=Field(default='',pattern="^([0-9a-f]{64})?$")
 recording:str=Field(default="",pattern="^([0-9a-f]{64})?$")
 text:str=Field(min_length=1,max_length=350)
 english:str=Field(default='',max_length=400)
 place:int=Field(default=0,ge=0,le=24)
 mood:str=Field(default='calm',pattern='^(calm|happy|sad|surprise|angry|think|fear|confused|suspicious|excited|curious|embarrassed|confident|disappointed|laugh|proud|worried|relieved|stern|amused|shocked|doubtful|determined|sleepy|grateful)$')
 motion:str=Field(default='gesture',pattern='^(gesture|enter|exit|sit|stand|walk|run|jump|turn|wave|point|bow)$')
 camera:str=Field(default='zoom',pattern='^(zoom|pan|still|close|reaction|medium|shoulder|push|auto)$')
 night:bool=False
 sound:str=Field(default='none',pattern='^(bell|birds|steps|none)$')
class Film(BaseModel):
 cast:dict[int,Profile]=Field(default_factory=dict)
 language:Literal['Hindi','English']='Hindi'
 prompt:str=Field(default='',max_length=200)
 defaultVoice:str=Field(default='',pattern=r'^[A-Za-z0-9_.-]*$')
 square:bool=False
 bitrate:int=Field(default=0,ge=0,le=80000)
 style:Literal['Classic','Sunset','Dawn']='Classic'
 target:float=Field(default=0,ge=0,le=1800)
 watermark:str=Field(default='',max_length=35)
 threads:int=Field(default=2,ge=1,le=12)
 title:str=Field(min_length=1,max_length=90)
 scenes:list[Scene]=Field(min_length=1,max_length=400)
 height:Literal[720,1080,1440,2160]=720
 fps:Literal[24,30,60]=24
 vertical:bool=False
 burn:bool=True
 top:bool=False
 size:int=Field(default=26,ge=16,le=36)
 music:bool=True
 speed:int=Field(default=150,ge=100,le=220)
 pitch:int=Field(default=0,ge=-15,le=15)
 mode:str=Field(default='Low',pattern='^(Draft|Low|Standard|Ultra|GPU)$')
sample=Film(title='खाली घड़े का राज़',scenes=[Scene(speaker=i,text=t,place=p,mood=m,motion=a) for i,t,p,m,a in [
(0,'सुबह दरबार में दो एक जैसे घड़े आए। एक खाली था, दूसरे में सिक्के थे।',0,'calm','enter'),
(1,'तारा, बिना ढक्कन खोले बताओ, खज़ाना किसमें है?',0,'surprise','sit'),
(2,'महाराज, दोनों घड़ों के पास एक बार ताली बजाइए।',0,'think','gesture'),
(1,'अरे वाह! पहले घड़े में तो गूँज उठी।',0,'happy','gesture'),
(2,'वही खाली है। सिक्कों ने दूसरे घड़े की गूँज दबा दी।',0,'happy','gesture'),
(0,'राजा हँस पड़े। उस दिन सबने सीखा, ध्यान से सुनना भी एक कला है।',1,'happy','walk')]])
lib=es.load_library()
rate=lib.espeak_Initialize(2,0,os.fsencode(Path(es.get_data_path()).parent),1)
if rate<=0:raise RuntimeError('eSpeak initialization failed')
guard=threading.Lock()
def basic_voice(s,f,phones,cast_mode=False):
 chunks=[]
 @c.CFUNCTYPE(c.c_int,c.POINTER(c.c_short),c.c_int,c.c_void_p)
 def collect(buf,n,event):
  if buf and n:chunks.append(c.string_at(buf,n*2))
  if event and phones is not None:
   events=c.cast(event,c.POINTER(Event))
   for ev in events:
    if ev.kind==0:break
    if ev.kind==7:phones.append((ev.ms/1000+.13,ev.phone.decode('ascii','ignore')))
  return 0
 with guard:
  lib.espeak_SetSynthCallback(collect)
  base_voice='hi' if f.language=='Hindi' else 'en'
  ident=CAST[s.speaker]
  voice=base_voice+'+'+ident.variant if cast_mode else base_voice
  if lib.espeak_SetVoiceByName(voice.encode()):
   if lib.espeak_SetVoiceByName(base_voice.encode()):raise ValueError('Speech language unavailable')
  if cast_mode:
   from acting import faces
   lib.espeak_SetParameter(1,max(80,min(260,round(f.speed*ident.tempo/faces[s.mood][-1]))),0)
   lib.espeak_SetParameter(3,max(0,min(99,ident.pitch+f.pitch)),0)
  else:
   lib.espeak_SetParameter(1,f.speed+(s.speaker%3-1)*6,0)
   lib.espeak_SetParameter(3,[48,37,58,55,42,39,52,46,40,51,54,64][s.speaker%12]+f.pitch,0)
  data=s.text.encode()
  lib.espeak_Synth(data,len(data)+1,0,1,0,1,None,None)
 x=np.frombuffer(b''.join(chunks),dtype='<i2').astype(float)
 if not len(x) or not np.max(abs(x)):raise ValueError('Empty speech')
 return x/32768
def clean(x):
 # Suppress DC and extreme peaks. Measure speech energy without silent pauses.
 x=x.astype(float)
 x-=x.mean()
 rms=np.sqrt(np.mean(x*x))
 active=x[np.abs(x)>max(.00001,rms*.18)]
 if not len(active):raise ValueError('No audible speech')
 gain=min(8,.165/np.sqrt(np.mean(active**2)))
 y=.87*np.tanh(x*gain/.87)
 n=min(len(y)//2,rate//100)
 if n:
  ramp=np.linspace(0,1,n)
  y[:n]*=ramp;y[-n:]*=ramp[::-1]
 return y

def speech(s,f,phones=None):
 import sys
 base=Path(__file__).resolve().parent
 # Explicit per-scene selection wins over an optional default voice.
 pref=base/'default-voice.txt'
 if s.recording:
  path=base/'recordings'/(s.recording+'.wav')
  if not path.exists():raise ValueError('Imported recording is missing. Import the WAV again.')
  raw=subprocess.check_output([tool('ffmpeg'),'-v','error','-i',str(path),'-ar',str(rate),'-ac','1','-t','120','-f','s16le','-'])
  return clean(np.frombuffer(raw,dtype='<i2').astype(float)/32768)
 name=s.voice or (f.cast[s.speaker].voice if s.speaker in f.cast else '') or f.defaultVoice or (pref.read_text('utf-8-sig').strip() if pref.exists() else '')
 cast_neural=name=='cast-piper'
 if cast_neural:
  if f.language!='Hindi':raise ValueError('cast-piper is for Hindi. Select a licensed English Piper model or cast-local.')
  name=piper_model(s.speaker)
 if name in ('eSpeak','cast-local') and f.mode=='Ultra':raise ValueError('Ultra requires Piper or a neural voice or a recorded WAV')
 if name in ('edge-auto','edge-male','edge-female'):
  import tempfile,importlib.util
  if not importlib.util.find_spec('edge_tts'):raise ValueError('Edge TTS is optional. Run Install-Online-Voice.bat or select cast-local.')
  voice,speed,pitch=edge_settings(s.speaker,f.language,f.speed,f.pitch,name)

  with tempfile.TemporaryDirectory() as tmp:
   path = Path(tmp)/'edge.mp3'
   cmd = [
    sys.executable,'-X','utf8','-m','edge_tts',
    '--voice',voice,
    f'--rate={speed:+d}%',
    f'--pitch={pitch:+d}Hz',
    '--text',s.text,
    '--write-media',str(path)
   ]
   proc = subprocess.run(cmd,capture_output=True,timeout=120)
   if proc.returncode:
    raise ValueError('Edge TTS failed: '+proc.stderr.decode('utf8','replace')[-300:])

   raw = subprocess.check_output([
    tool('ffmpeg'),'-v','error','-i',str(path),
    '-ar',str(rate),'-ac','1','-f','s16le','-'
   ])
   x = clean(np.frombuffer(raw,dtype='<i2').astype(float)/32768)

 elif name in ('eSpeak','cast-local'):
  x=clean(basic_voice(s,f,phones,name=='cast-local'))
 elif name:
  import re,tempfile
  if not re.fullmatch('[A-Za-z0-9_.-]+',name):raise ValueError('Invalid voice filename')
  model=base/'voices'/(name+'.onnx')
  if not model.is_file() or not Path(str(model)+'.json').is_file():raise ValueError('Missing voice model '+model.name+'. Install licensed models or select cast-local.')
  with tempfile.TemporaryDirectory() as tmp:
   path=Path(tmp)/'line.wav'
   from acting import faces
   words=s.text
   if f.language=='Hindi' and (base/'pronunciation.json').exists():
    import json
    for key,value in json.loads((base/'pronunciation.json').read_text('utf8')).items():
     words=re.sub(r'(?<![\w\u0900-\u097F])'+re.escape(key)+r'(?![\w\u0900-\u097F])',lambda _:value,words)
   tempo=faces[s.mood][-1]*(1/CAST[s.speaker].tempo if cast_neural else (1.035 if not s.speaker else .97+.015*(s.speaker%5)))
   cmd=[sys.executable,'-X','utf8','-m','piper','-m',str(model),'-f',str(path),'--length-scale',str(tempo*150/f.speed)]
   proc=subprocess.run(cmd,input=words.encode('utf8'),timeout=180,capture_output=True)
   if proc.returncode:raise ValueError('Piper error: '+proc.stderr.decode('utf8','replace')[-150:])
   ratio=2**((f.pitch+(CAST[s.speaker].pitch-(55 if CAST[s.speaker].female else 44) if cast_neural else 0))/120)
   raw=subprocess.check_output([tool('ffmpeg'),'-v','error','-i',str(path),'-af',f'aresample={rate},asetrate={round(rate*ratio)},aresample={rate},atempo={1/ratio}', '-ar',str(rate),'-ac','1','-f','s16le','-'])
   x=clean(np.frombuffer(raw,dtype='<i2').astype(float)/32768)
 else:
  raise ValueError('Select a Piper voice, import WAV or explicitly choose eSpeak diagnostic.')
 return np.pad(x,(int(rate*.13),int(rate*.22)))

def audio(s,f,path):
 phones=[]
 x=speech(s,f,phones)
 mouth=track(x,rate,phones)
 t=np.arange(len(x))/rate
 env=np.maximum.reduceat(abs(x),np.arange(0,len(x),rate//20))
 if f.music:
  # Soft plucked notes with independent phases and smooth dialogue ducking.
  bed=np.zeros_like(x)
  notes=[196,246.94,293.66,369.99,329.63,293.66,246.94,220]
  for index,start in enumerate(range(0,len(x),round(.74*rate))):
   tail=bed[start:start+round(rate*1.65)]
   u=t[:len(tail)]
   phase=2*np.pi*notes[(index+s.place)%len(notes)]*u
   tail+=(np.sin(phase)+.20*np.sin(2*phase))*np.exp(-3*u)*(1-np.exp(-40*u))
  if s.soundtrack:
   wav=Path(__file__).parent/'recordings'/(s.soundtrack+'.wav')
   if not wav.exists():raise ValueError('Missing soundtrack WAV')
   raw=subprocess.check_output([tool('ffmpeg'),'-v','error','-i',str(wav),'-ar',str(rate),'-ac','1','-f','s16le','-'])
   bed=np.resize(clean(np.frombuffer(raw,dtype='<i2').astype(float)/32768),len(x))*3
  presence=np.clip(env/.045,0,1)
  for i in range(1,len(presence)):presence[i]=max(presence[i],presence[i-1]*.90)
  duck=np.interp(t,np.arange(len(env))*(rate//20)/rate,presence)
  x+=bed*(.028-.019*duck)*np.clip((t[-1]-t)/.24,0,1)
 if s.sound!='none':
  phase=2*np.pi*({'bell':740,'birds':1400,'steps':95}[s.sound])*t
  if s.sound=='birds':phase+=14*np.sin(48*t)
  x+=.029*np.sin(phase)*np.exp(-11*t)*(1-np.exp(-230*t))
 with wave.open(str(path),'wb') as w:
  w.setparams((1,2,rate,0,'NONE','NONE'));w.writeframes((x.clip(-1,1)*32000).astype('<i2').tobytes())
 return len(x)/rate,mouth
@lru_cache(32)
def font(n):return ImageFont.truetype(str(Path(__file__).with_name('hindi.ttf')),n)
@lru_cache(20)
def scenery(p,night):
 im=Image.new('RGB',(1060,540),'#23365d' if night else ['#f4ba83','#90dbe3','#ffd69b'][p%3])
 d=ImageDraw.Draw(im)
 d.ellipse((740,46,835,141),'#fff2bb')
 garden=p in (1,3,4,5,8,12,13,15,17,19,20,22,23,24)
 for j in range(12):
  x=j*98
  y=180+(j*71+p*47)%96
  if p in (12,13,23,24):continue
  if garden:
   d.rectangle((x,y,x+14,390),'#86523a')
   d.ellipse((x-62,y-90,x+68,y+65),['#42836c','#237264','#699450'][j%3])
  else:
   d.rectangle((x,y,x+90,390),'#ce7352')
   d.pieslice((x,y-65,x+90,y+65),180,360,'#aa4541')
   d.rectangle((x+36,y+15,x+54,y+71),'#88384c')
 d.rectangle((0,358,1060,540),'#56a6bd' if p==3 else '#9bb962' if garden else '#f3bd82')
 if not garden:
  for x in range(0,1100,265):
   d.rectangle((x,0,x+32,400),'#893544')
   for y in (50,330,380):d.rectangle((x-8,y,x+40,y+14),'#ffca64')
   d.arc((x+10,-50,x+284,280),180,360,'#9c3847',32)
  d.rounded_rectangle((100,413,960,510),44,'#ba4546','#ffe395',7)
 if night:im=Image.blend(im,Image.new('RGB',im.size,'#10234b'),.46)
 return im
@lru_cache(16)
def prop_image(key):
 with Image.open(Path(__file__).parent/'recordings'/(key+'.png')) as source:
  img=source.convert('RGBA')
 img.thumbnail((82,82),Image.Resampling.LANCZOS)
 return img

def frame(s,t,u,amp,f,cover=False):
 w=540 if f.square and not cover else 304 if f.vertical and not cover else 960
 off=int(70*u) if s.camera=='pan' or (s.camera=='auto' and not s.speaker) else 40
 im=scenery(s.place,s.night).crop((off,0,off+960,540))
 d=ImageDraw.Draw(im)
 from stage import landscape,actor
 landscape(im,d,s,t,u,f.style)
 other=s.listener if s.listener and s.listener!=s.speaker else (1 if s.speaker!=1 else 2)
 lead=s.speaker or (2 if other!=2 else 1)
 focus=704 if lead>other else 250
 reverse=960-focus
 for i,x in ([] if s.courtyardCat else [(other,reverse),(lead,focus)]):
  direction=1 if x>400 else -1
  active=i==s.speaker
  reacting=not active and s.camera=='reaction' and i==other
  move=s.motion if active or reacting and not s.speaker else 'stand'
  if move=='enter':x+=direction*int(380*max(0,1-t*1.6))
  if move=='exit':x+=direction*int(380*max(0,u*5-4))
  if move in ('walk','run'):x-=direction*int(180*u)
  if active:focus=x
  y=404
  if move=='sit':
   d.rounded_rectangle((x-75,164,x+75,407),25,'#8b363d','#ffcf66',9);y=367
  shade=ImageDraw.Draw(im,'RGBA')
  for n in range(4):
   shade.ellipse((x-74+n*10,392+n*2,x+74-n*10,418-n*2),(51,24,39,38))
  hand=actor(d,i,x,y,t,amp if active else 0,s.mood if active or reacting and not s.speaker else ('curious' if s.mood in ('think','confused','suspicious') else 'worried' if s.mood in ('angry','sad','fear') else 'amused' if s.mood in ('happy','laugh') else 'calm'),move,f.cast.get(i),u)
  if active and s.prop:
   item=prop_image(s.prop)
   im.paste(item,(hand[0]-item.width//2,hand[1]-item.height+7),item)
 for x in ((425,532) if 'घड़' in f.title else ()):
  d.ellipse((x-39,344,x+39,423),'#b25b32','#5e3142',4)
  d.rounded_rectangle((x-26,331,x+26,351),7,'#fed277','#5e3142',3)
  d.line((x-35,388,x+35,388),'#ffdb77',7)
 if s.weather!='clear':
  for m in range(80):
   a=(m*217+int(t*21))%960
   b=(m*89+int(t*340))%540 if s.weather=='rain' else (m*47)%137
   if s.weather=='rain':d.line((a,b,a-5,b+17),'#b4dcff',2)
   elif math.sin(m+t*3)>0:d.ellipse((a,b,a+3,b+3),'#fff7b8')
 if s.courtyardCat:
  from courtyard import reveal
  reveal(im,t,u)
  im=im.crop((315,185,699,401)).resize((960,540),Image.Resampling.LANCZOS)
 cam='still' if s.courtyardCat else s.camera
 if cam=='auto':cam='close' if s.mood in ('angry','surprise') else ('medium' if s.speaker else 'pan')
 if cam in ('close','reaction','medium','push','shoulder') and not cover:
  target=reverse if cam=='reaction' else focus
  r={'close':107,'reaction':116,'medium':165,'shoulder':146,'push':round(178-63*u*u*(3-2*u))}[cam]
  radius=round(r*16/9)
  bias=round(radius*(.28 if cam=='shoulder' else .15)) if w==960 else 0
  center=min(960-radius,max(radius,target+(bias if target<480 else -bias)))
  cy=185+(43 if (other if cam=='reaction' else lead) in (11,18) else 0)
  if s.motion=='sit' and cam!='reaction':cy-=29
  cy=max(r,cy)
  im=im.crop((center-radius,cy-r,center+radius,cy+r)).resize((960,540),Image.Resampling.LANCZOS)
  if cam=='shoulder' and w==960:
   from players import shoulder
   shoulder(im,other,1 if reverse>480 else -1,t,f.cast.get(other))
  focus=480
 if cam=='zoom':
  a=int(27*u);im=im.crop((a,a//2,960-a,540-a//2)).resize((960,540))
 if w!=960:
  center=max(w//2,min(960-w//2,focus))
  im=im.crop((center-w//2,0,center+w//2,540))
 d=ImageDraw.Draw(im)
 if cover or f.burn:
  text=f.title if cover else s.text
  n=49 if cover else f.size
  while True:
   face=font(n);lines=['']
   for word in text.split():
    q=(lines[-1]+' '+word).strip()
    if d.textlength(q,font=face)>w-40 and lines[-1]:lines.append(word)
    else:lines[-1]=q
   if len(lines)*n*1.4<190 or n<=12:break
   n-=2
  h=int(len(lines)*n*1.4)+18
  y=7 if f.top and not cover else 532-h
  d.rounded_rectangle((8,y,w-8,y+h),13,'#231932')
  for j,line in enumerate(lines):d.text((w//2,y+10+j*n*1.4),line,font=face,anchor='mt',fill='#ffdc75' if cover else 'white')
 if f.watermark and not cover:
  d.text((12,10 if not f.top else 494),f.watermark,font=font(18),fill='white',stroke_width=2,stroke_fill='#211839')
 return im
def stamp(t):
 ms=round(t*1000)
 return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
def render(f,folder,progress=print,tick=lambda *a:None):
 folder=folder.resolve()
 folder.mkdir(exist_ok=True,parents=True)
 progress(0,'Checking media tools')
 tool('ffmpeg')
 tool('ffprobe')
 story=folder/'story.json'
 changed=story.exists() and Film.model_validate_json(story.read_text('utf8'))!=f
 if changed:
  for marker in folder.glob('*.time'):
   if marker.stem.isdigit():marker.unlink()
 draft=folder/'story.tmp'
 draft.write_text(f.model_dump_json(indent=2),'utf8')
 draft.replace(story)
 clock=0;subs='';eng='';parts=[]
 h=f.height;size=f'{h}:{h}' if f.square else f'{h}:{h*16//9}' if f.vertical else f'{h*16//9}:{h}'
 for j,s in enumerate(f.scenes):
  clip=folder/f'{j}.mkv';meta=folder/f'{j}.time'
  # Render checkpoints belong to this job. A missing sidecar requires a new scene.
  from audit import valid_clip
  if not clip.exists() or not meta.exists() or not valid_clip(clip,meta.read_text()):
   if shutil.disk_usage(folder).free<250000000:raise ValueError('Free up disk space')
   progress(j,f.language+' voice')
   wav=folder/f'{j}.wav'
   dur,env=audio(s,f,wav)
   count=math.ceil(dur*f.fps);dur=count/f.fps
   step=4 if f.mode=='Draft' else 3 if f.mode=='Low' else 1
   tmp=folder/'part.mkv'
   cmd=[tool('ffmpeg'),'-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','540x540' if f.square else '304x540' if f.vertical else '960x540','-r',str(f.fps/step),'-i','-','-i',str(wav),'-vf',f'scale={size},setsar=1,fps={f.fps},trim=end_frame={count},format=yuv420p','-af',f'apad,atrim=duration={dur}','-c:v','h264_nvenc' if f.mode=='GPU' else 'libx264','-threads',str(f.threads),'-preset','fast' if f.mode=='GPU' else 'ultrafast' if f.mode=='Draft' else 'veryfast','-c:a','pcm_s16le',str(tmp)]
   if f.bitrate:cmd[-1:-1]=['-b:v',str(f.bitrate)+'k']
   progress(j,'Animation + captions')
   with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
    for k in range(count):
     if k%step==0:
      t=k/f.fps
      raw=frame(s,t,k/count,env[min(len(env)-1,int(t*rate/round(rate*.025)))],f).tobytes()
      proc.stdin.write(raw)
      if k%f.fps<step:tick(j,k,count,clock+t,raw)
    tick(j,count,count,clock+dur,None)
    proc.stdin.close()
    if proc.wait():raise ValueError('Encoding failed. Check FFmpeg or use Low mode.')
   if not valid_clip(tmp,dur):raise OSError('Invalid media in scene '+str(j+1))
   tmp.replace(clip);meta.write_text(str(dur));wav.unlink(missing_ok=True)
  dur=float(meta.read_text())
  cue=f'{j+1}\n{stamp(clock)} --> {stamp(clock+dur)}\n'
  subs+=cue+s.text+'\n\n';eng+=cue+s.english+'\n\n'
  parts.append(f"file '{clip.name}'");clock+=dur
 progress(len(parts),'Subtitles')
 (folder/'list.txt').write_text('\n'.join(parts))
 (folder/'hi.srt').write_text(subs,'utf8')
 (folder/'hi.vtt').write_text('WEBVTT\n\n'+'\n'.join(line.replace(',','.') if '-->' in line else line for line in subs.splitlines()),'utf8')
 if all(s.english for s in f.scenes):(folder/'en.srt').write_text(eng,'utf8')
 progress(len(parts),'Thumbnail')
 frame(f.scenes[0].model_copy(update={'speaker':2,'motion':'stand'}),1,0,0,f,True).resize((1280,720)).save(folder/'cover.jpg',quality=93)
 progress(len(parts),'Final mix')
 subprocess.run([tool('ffmpeg'),'-loglevel','error','-y','-f','concat','-safe','1','-i','list.txt','-c:v','copy',*(['-af','loudnorm=I=-16:TP=-2:LRA=9'] if f.mode in ('Ultra','Standard','GPU') else []),'-c:a','aac','-b:a','192k','-ar','44100','-movflags','+faststart','movie.mp4'],cwd=folder,check=True)
 return clock
