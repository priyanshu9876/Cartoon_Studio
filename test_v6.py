from showcase import *
from acting import faces,arm
from audit import valid_clip
from tempfile import TemporaryDirectory
from hashlib import sha256
assert len(faces)==25
assert len({sha256(frame(film.scenes[1].model_copy(update={'mood':m}),1,.5,0,film).tobytes()).hexdigest() for m in faces})==25
for side in (-1,1):
 for end in ((1,1),(0,0),(45,-20),(130,145)):
  joint,wrist=arm((0,0),end,side)
  assert abs(math.dist(joint,wrist)-45)<.001 and abs(math.hypot(*joint)-45)<.001
s=Scene(speaker=1,text='नमस्कार।',voice='eSpeak')
f=Film(title='Ultra',mode='Ultra',height=1080,fps=30,scenes=[s],burn=False)
try:speech(s,f)
except ValueError as e:assert 'Ultra' in str(e)
else:raise AssertionError('Diagnostic voice allowed')
s.voice='hi_IN-pratham-medium'
with TemporaryDirectory() as tmp:
 p=Path(tmp)
 d=render(f,p)
 assert valid_clip(p/'0.mkv',d)
 print(check(p,f,d))
 (p/'0.mkv').write_bytes(b'broken')
 d=render(f,p)
 assert valid_clip(p/'0.mkv',d)
 print('V6 passed')
