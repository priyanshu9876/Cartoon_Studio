from festival import story
from engine import frame,speech,rate,track
from lips import shape
import numpy as np
from hashlib import sha256
from unittest.mock import patch
import stage

images=set()
for i in range(25):
 s=story.scenes[1].model_copy(update={'place':i,'camera':'pan'})
 images.add(sha256(frame(s,0,0,0,story).tobytes()).digest())
 assert frame(s,1,.5,0,story)!=frame(s,0,0,0,story)
 assert frame(s,0,0,0,story)!=frame(s.model_copy(update={'night':True}),0,0,0,story)
print(len(images),'unique settings')
assert len(images)==25
states=set()
for s in story.scenes:
 phones=[]
 x=speech(s,story,phones)
 v=track(x,rate,phones)
 assert phones and not v[:4].any() and not v[-6:].any()
 assert not track(np.zeros(rate),rate,[]).any()
 states.update(v)
 with patch('stage.actor',wraps=stage.actor) as spy:
  frame(s,.4,.1,.65,story)
  for call in spy.call_args_list:assert call.args[5]==(.65 if call.args[1]==s.speaker else 0)
print(len(states),'states',states)
assert len(states)>=8
assert all(shape(p)==0 for p in ('p','m','b','_'))
