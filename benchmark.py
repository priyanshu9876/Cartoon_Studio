from engine import *
import sys,time,psutil
def lesson(seconds,voice=''):
 sample=Film(title='Timing',scenes=[Scene(speaker=0,text='Timing')],defaultVoice=voice)
 lines=[Scene(speaker=2,text='आज हम मेले में घूमते हुए गिनती की पहेलियाँ हल करेंगे। तैयार हो?',place=2)]
 total=len(speech(lines[0],sample))/rate
 for i in range(1,130):
  obj=['आम','दीये','फूल','अमरूद','सिक्के','लड्डू','सेब','खिलौने','पतंग','पौधे','मोती','टोकरे'][i%12]
  a,b=3+i%13,2+i%7
  q,r=[(f'{a} बच्चे हैं। हर बच्चे को {b} {obj} देने हैं। कुल कितने चाहिए?',f'{a} को {b} से गुणा करने पर {a*b} आता है। हमें {a*b} {obj} चाहिए।'),(f'दुकान पर {a+b} {obj} थे। हमने {b} खरीद लिए। अब कितने बचे?',f'पहले {a+b} थे। उनमें से {b} घटाओ तो {a} {obj} बचे।'),(f'हमारे पास {a*b} {obj} हैं। इन्हें {b} समूहों में बराबर बाँटें तो हर समूह को कितने मिलेंगे?',f'बराबर बाँटने के लिए भाग लगाओ। हर समूह के हिस्से में {a} {obj} आएँगे।'),(f'पहले टोकरे में {a} और दूसरे में {b} {obj} हैं। दोनों में मिलाकर कितने हैं?',f'यहाँ हमें जोड़ना होगा। {a} और {b} मिलाकर {a+b} {obj} हुए।')][i%4]
  for text,person_id in [(q,[1,6,7,4][i%4]),(r,2)]:
   line=Scene(speaker=person_id,text=text,place=i%6,camera=['zoom','pan','still'][i%3],mood='happy' if person_id==2 else 'surprise',sound='none')
   lines.append(line);total+=len(speech(line,sample))/rate
  if total>=seconds-7:break
 lines.append(Scene(speaker=2,text='शाबाश! अगली बार बाज़ार में खुद हिसाब लगाकर देखना।',mood='happy'))
 f=Film(title='मेले में गणित की पहेलियाँ',scenes=lines,defaultVoice=voice,mode='Draft',target=seconds)
 best=(float('inf'),150)
 for _ in range(6):
  d=sum(math.ceil(len(speech(s,f))/rate*f.fps)/f.fps for s in lines)
  best=min(best,(abs(d-seconds),f.speed))
  if abs(d-seconds)<.4:break
  f.speed=max(100,min(220,round(f.speed*d/seconds)))
 f.speed=best[1]
 return f
if __name__=='__main__':
 for n in map(int,sys.argv[1:]):
  start=time.monotonic();folder=Path('tests-out')/str(n)
  proc=psutil.Process();peak=[0];cpu=[]
  def measure(*args):
   peak[0]=max(peak[0],sum(p.memory_info().rss for p in [proc]+proc.children() if p.is_running()))
   cpu.append(psutil.cpu_percent())
  f=lesson(n,'eSpeak')
  d=render(f,folder,tick=measure)
  print(n,d,time.monotonic()-start,peak[0]/1048576,sum(cpu)/len(cpu),(folder/'movie.mp4').stat().st_size,flush=True)
