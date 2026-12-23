"""Choose the nearest conversational partner within each location."""
def direct(scenes,offset=0):
 for j,s in enumerate(scenes):
  neighbors=[]
  for step in (-1,1):
   k=j+step
   while 0<=k<len(scenes) and scenes[k].place==s.place:
    role=scenes[k].speaker
    if role and role!=s.speaker:
     neighbors.append((abs(j-k),role))
     break
    k+=step
  if neighbors:s.listener=min(neighbors,key=lambda pair:pair[0])[1]
  if s.listener==s.speaker:s.listener=0
  prev=scenes[j-1] if j else None
  question='?' in s.text or 'क्या' in s.text
  if s.speaker and s.mood=='calm':
   for clues,mood in [(('डर','खतरा','बचाओ'),'fear'),(('शक','चोर','झूठ'),'suspicious'),(('शुक्रिया','धन्यवाद'),'grateful'),(('अरे','अचानक','ओह'),'surprise'),(('सोच','विचार'),'think'),(('हाहा','हा हा'),'laugh'),(('क्यों','कैसे','क्या','?'),'curious')]:
    if any(cue in s.text for cue in clues):
     s.mood=mood
     break
  motion='gesture'
  if not s.speaker:
   camera='reaction' if prev and prev.speaker and prev.place==s.place else 'pan'
   motion='gesture' if s.mood=='think' else 'stand'
  elif s.motion in ('walk','enter','exit','run','jump','sit'):
   camera='still'
   motion=s.motion
  else:
   if s.mood in ('surprise','angry','shocked','fear'):camera='close'
   elif question and s.listener:camera='shoulder'
   else:camera=['medium','push','zoom','shoulder' if s.listener else 'medium'][(offset+j)%4]
   if prev and camera==prev.camera:camera='push' if camera!='push' else 'medium'
   if any(w in s.text.lower() for w in ('नमस्ते','प्रणाम','thank you')):motion='bow'
   elif question and s.mood!='think':motion='point'
   elif s.mood=='sad':motion='stand'
   elif s.mood=='happy' and j%3==0:motion='wave'
  if prev and s.speaker and motion==prev.motion and motion in ('gesture','point'):
   motion='stand' if motion=='gesture' else 'gesture'
  s.camera=camera
  s.motion=motion
 return scenes
