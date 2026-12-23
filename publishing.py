"""Optional desktop OAuth. No credentials or upload session URLs in SQLite."""
import json,time,datetime,threading,hashlib,os
from urllib.parse import urlparse
from pathlib import Path
from pydantic import BaseModel,Field
from fastapi import HTTPException
import keyring
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import AuthorizedSession,Request
scope=['https://www.googleapis.com/auth/youtube.upload','https://www.googleapis.com/auth/youtube.readonly']
service='CartoonStudioPro'
origin='https://www.googleapis.com'
lock=threading.Lock()
class Policy(BaseModel):
 channel:str=Field(min_length=1,max_length=100)
 kids:bool
 synthetic:bool
 limit:int=Field(ge=1,le=20)
 interval:int=Field(ge=10,le=1440)
 publicHour:int=Field(default=-1,ge=-1,le=23)
def identity(session):
 r=session.get(origin+'/youtube/v3/channels',params={'mine':'true','part':'snippet'},timeout=30)
 r.raise_for_status()
 items=r.json()['items']
 if len(items)!=1:raise ValueError('Select a single channel')
 return items[0]
def access(channel):
 creds=Credentials.from_authorized_user_info(json.loads(keyring.get_password(service,channel)))
 if not creds.valid:
  creds.refresh(Request())
  keyring.set_password(service,channel,creds.to_json())
 session=AuthorizedSession(creds)
 if identity(session)['id']!=channel:raise ValueError('Channel changed')
 return session
def upload(session,movie,meta,tag,guard,report):
 size=movie.stat().st_size
 endpoint=keyring.get_password(service,tag)
 probe=bool(endpoint)
 if not endpoint:
  r=session.post(origin+'/upload/youtube/v3/videos',params={'uploadType':'resumable','part':'snippet,status'},headers={'X-Upload-Content-Type':'video/mp4','X-Upload-Content-Length':str(size)},json=meta,timeout=45)
  r.raise_for_status()
  endpoint=r.headers['Location']
  keyring.set_password(service,tag,endpoint)
 if urlparse(endpoint).netloc!='www.googleapis.com' or not endpoint.startswith('https://'):raise ValueError('Invalid session')
 pos=0;fails=0
 with movie.open('rb') as stream:
  while True:
   if not guard():raise InterruptedError()
   stream.seek(pos)
   data=b'' if probe else stream.read(4194304)
   rng='*' if probe else f'{pos}-{pos+len(data)-1}'
   try:
    r=session.put(endpoint,data=data,headers={'Content-Range':f'bytes {rng}/{size}','Content-Type':'video/mp4'},allow_redirects=False,timeout=150)
    if r.status_code in (200,201):return r.json()
    if r.status_code==308:
     at=int(r.headers.get('Range','bytes=0--1').split('-')[-1])+1 if 'Range' in r.headers else 0
     if at>size or (at<=pos and not probe):raise ValueError('No progress')
     pos=at;probe=False;report(pos,size)
     if pos==size:raise ValueError('Verify final upload')
     continue
    if r.status_code<500 and r.status_code!=429:raise ValueError('Check upload status')
   except OSError:pass
   fails+=1
   if fails>4:raise ValueError('Retry limit')
   time.sleep(2**fails);probe=True
def install(app,db,root,event):
 db('create table if not exists accounts(id text primary key,name text)')
 db('create table if not exists policy(settings text,started real)')
 db('create table if not exists posts(id text primary key,channel text,digest text,state text,t real,detail text,unique(channel,digest))')
 def policy():return db('select * from policy')
 @app.get('/automation')
 def get():
  rows=policy()
  return dict(accounts=db('select * from accounts'),policy=json.loads(rows[0]['settings']) if rows else None,posts=db('select * from posts order by t desc limit 50'))
 @app.post('/connect')
 def connect():
  if not Path('desktop-client.json').exists():raise HTTPException(400,'Add desktop-client.json from Google Cloud Desktop OAuth first.')
  try:
   flow=InstalledAppFlow.from_client_secrets_file('desktop-client.json',scope)
   creds=flow.run_local_server(host='127.0.0.1',port=0,timeout_seconds=180,prompt='consent',access_type='offline')
   c=identity(AuthorizedSession(creds))
   if not creds.refresh_token:raise ValueError()
   keyring.set_password(service,c['id'],creds.to_json())
   db('insert or replace into accounts values(?,?)',c['id'],c['snippet']['title'])
  except Exception:raise HTTPException(400,'Check desktop OAuth, upload permissions and system keyring.')
 @app.post('/disconnect/{channel}')
 def disconnect(channel:str):
  if not db('select id from accounts where id=?',channel):raise HTTPException(404)
  db('delete from policy')
  keyring.delete_password(service,channel)
  db('delete from accounts where id=?',channel)
 @app.post('/enable')
 def enable(p:Policy):
  if not db('select id from accounts where id=?',p.channel):raise HTTPException(400,'Connect channel first')
  db('delete from policy')
  db('insert into policy values(?,?)',p.model_dump_json(),time.time())
 @app.post('/disable')
 def disable():db('delete from policy')
 def process(row):
  p=Policy.model_validate_json(row['settings'])
  now=time.time()
  posts=db('select * from posts where channel=? order by t desc',p.channel)
  if posts and (now-posts[0]['t']<p.interval*60 or sum(x['t']>now-86400 for x in posts)>=p.limit):return
  candidates=db("""select jobs.*,info from jobs join metrics using(id) where created>? and status='done' and archived=0 and published='' and id not in (select id from posts) order by created""",row['started'])
  for j in candidates:
   key=j['id'];info=json.loads(j['info']);qa=info.get('qa')
   if not qa or qa['issues'] or info.get('test'):continue
   if db('select id from posts where channel=? and digest=?',p.channel,qa['sha']):continue
   path=root/key;movie=path/'movie.mp4';f=json.loads(j['film'])
   def valid():return policy()==[row]
   def report(n,size):db('update posts set detail=? where id=?',f'{n}/{size} bytes',key)
   db('insert into posts values(?,?,?,?,?,?)',key,p.channel,qa['sha'],'sending',time.time(),'Verifying channel')
   try:
    with movie.open('rb') as fp:
     if hashlib.file_digest(fp,'sha256').hexdigest()!=qa['sha']:raise ValueError('Changed file')
    session=access(p.channel)
    status=dict(privacyStatus='private',selfDeclaredMadeForKids=p.kids,containsSyntheticMedia=p.synthetic)
    if p.publicHour>=0:
     tomorrow=datetime.date.today()+datetime.timedelta(days=1)
     status['publishAt']=datetime.datetime.combine(tomorrow,datetime.time(p.publicHour)).astimezone(datetime.timezone.utc).isoformat()
    snippet=dict(title=f['title'],description='\n'.join(s['text'] for s in f['scenes'][:2])+'\n\n#HindiKahani #Cartoon',tags=['Hindi cartoon',f['title']],categoryId='1',defaultLanguage='hi')
    tag='session-'+key
    result=upload(session,movie,dict(snippet=snippet,status=status),tag,valid,report)
    if result['snippet']['channelId']!=p.channel:raise ValueError('Check channel')
    vid=result['id']
    db('update metrics set published=? where id=?',vid,key)
    db("update posts set state='uploaded',detail=? where id=?",vid,key)
    keyring.delete_password(service,tag)
    r=session.post(origin+'/upload/youtube/v3/thumbnails/set',params={'videoId':vid,'uploadType':'media'},data=(path/'cover.jpg').read_bytes(),headers={'Content-Type':'image/jpeg'},timeout=60)
    r.raise_for_status()
    event(key,'YouTube received '+vid)
   except Exception as error:
    db("update posts set state='review',detail=? where id=?",type(error).__name__+' · Check YouTube before retry',key)
    event(key,'Check YouTube Studio and channel permissions')
   return
 def loop():
  db("update posts set state='review' where state='sending'")
  while True:
   time.sleep(8)
   try:
    rows=policy()
    if rows:process(rows[0])
   except Exception:event('system','Publisher check failed')
 return loop
