import sys,time,requests
base=sys.argv[1]
def post(path,data={}):
 r=requests.post(base+path,json=data,headers={'Origin':base})
 assert r.ok,r.text
 return r.json()
f=requests.get(base+'/system').json()['sample']
f['defaultVoice']='eSpeak'
key=post('/render?test=true',f)
def do(act):post('/action/'+key+'/'+act)
time.sleep(1.4);do('pause');time.sleep(2)
import sqlite3
c=sqlite3.connect('projects/studio.db')
def status():return c.execute('select status from jobs where id=?',(key,)).fetchone()[0]
assert status()=='paused',status()
do('resume');time.sleep(1.5);do('stop');time.sleep(2)
assert status()=='cancelled',status()
do('retry')
for i in range(90):
 time.sleep(1)
 if status()=='done':break
assert status()=='done',status()
do('archive');do('archive')
r=requests.get(base+'/media/'+key+'/quality.json');print(r.json())
assert r.ok
assert requests.get(base+'/media/'+key+'/audio.m4a').ok
assert requests.post(base+'/backup',headers={'Origin':base}).content[:6]==b'SQLite'
print('Queue tests passed')
