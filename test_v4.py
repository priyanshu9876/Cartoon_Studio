"""Run against an isolated test installation with run.py active."""
import requests,sys,io,wave,time,json,sqlite3
from pathlib import Path
from engine import *
from unittest.mock import patch
import app
base=sys.argv[1]
def post(path,data):
 return requests.post(base+path,json=data,headers={'Origin':base})
f=requests.get(base+'/system').json()['sample']
assert post('/validate',{**f,'scenes':[]}).status_code==422
assert post('/listen',f).status_code==422
assert post('/listen',{**f,'defaultVoice':'missing_model'}).status_code==422
f.update(defaultVoice='eSpeak',square=True,scenes=[dict(speaker=3,text='नमस्ते।')])
wav=post('/listen',f).content
assert wav[:4]==b'RIFF'
key=requests.post(base+'/recording',headers={'Origin':base},data=wav).json()
img=io.BytesIO()
Image.new('RGBA',(48,48),'orange').save(img,'PNG')
prop=requests.post(base+'/prop',headers={'Origin':base},data=img.getvalue()).json()
f['scenes'][0].update(recording=key,soundtrack=key,prop=prop)
assert post('/listen',f).content[:4]==b'RIFF'
assert post('/stage',f).content[:2]==b'\xff\xd8'
job=post('/render?test=true',f).json()
for _ in range(50):
 r=requests.get(base+'/media/'+job+'/quality.json')
 if r.ok:break
 time.sleep(.4)
assert r.ok and r.json()['resolution']=='720 × 720' and not r.json()['issues'],r.text
print('WAV/voice errors, preview and square export passed')
for i in range(25):
 s=Scene(speaker=1+i%21,place=i,text='test',motion=['jump','turn','walk','run','wave'][i%5])
 assert frame(s,.3,.1,.8,sample).tobytes()!=frame(s,.7,.3,0,sample).tobytes()
assert len(roles)==22 and len(places)==25
x=Film.model_validate(f)
from tempfile import TemporaryDirectory
with TemporaryDirectory() as tmp:
 dur,v=audio(x.scenes[0],x,Path(tmp)/'temp.wav')
 assert 0 in v and max(v)>0 and min(v)<0
print('25 settings, 21 visible cast slots and speech shape classes passed')
assert post('/lesson/30?voice=eSpeak',{}).ok
def reply(lines):
 return {'response':json.dumps(dict(title='कहानी',scenes=[dict(speaker=2,place=1,mood='happy',text=t) for t in lines]))}
with patch.object(app,'generate',side_effect=[{'response':'outline'},reply(['नमस्ते']*3),reply(['चिड़िया कहाँ गई?', 'वह पेड़ पर बैठी है।','चलो दाना डालें।'])]) as fake:
 result=app.compose(app.Prompt(minutes=.3,model='fixture'))
 assert fake.call_count==3 and len(result.scenes)==3
print('Offline lesson and mocked story rewrite passed')
