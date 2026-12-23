"""Run in an isolated test copy with no running studio."""
import subprocess,time,sys,sqlite3,socket,requests,os
from pathlib import Path
db=sqlite3.connect('projects/studio.db')
def start():
 global server,base
 server=subprocess.Popen([sys.executable,'run.py'])
 for n in range(90):
  time.sleep(.15)
  if server.poll()!=None:raise RuntimeError('start failed')
  try:
   base=Path('studio.url.txt').read_text()
   if base.endswith(':8080'):continue
   if requests.get(base+'/system',timeout=3).ok:return
  except (OSError,requests.RequestException):pass
 raise TimeoutError()
def send(path,body):
 r=requests.post(base+path,headers={'Origin':base},json=body)
 r.raise_for_status()
 return r.json()
with socket.socket() as occupied:
 occupied.bind(('127.0.0.1',8080))
 try:
  start()
  film=requests.get(base+'/system').json()['sample']
  film.update(defaultVoice='eSpeak',mode='Standard')
  job=send('/render?test=true',film)
  first=Path('projects')/job/'0.mkv'
  for n in range(180):
   if first.with_suffix('.time').exists():break
   time.sleep(.2)
  stamp=first.stat().st_mtime_ns
  server.kill()
  server.wait()
  assert db.execute('select status from jobs where id=?',(job,)).fetchone()[0]=='running'
  start()
  for n in range(180):
   if db.execute('select status from jobs where id=?',(job,)).fetchone()[0]=='done':break
   time.sleep(.5)
  assert first.stat().st_mtime_ns==stamp
  assert requests.get(base+'/media/'+job+'/quality.json').ok
  print('Recovery and port conflict passed',base)
  send('/schedule/7/'+str(int(time.time()+3600)),dict(model='fixture',defaultVoice='eSpeak'))
  key=db.execute('select id from plans order by next desc limit 1').fetchone()[0]
  send('/action/'+key+'/toggle',{})
  assert db.execute('select paused from plans where id=?',(key,)).fetchone()[0]
  send('/action/'+key+'/cancel',{})
  print('Schedule creation, pause and removal passed')
 finally:
  if server.poll()==None:server.terminate();server.wait()
