from engine import *
from quality import check
shots=[
(0,'महल में आधी रात को घंटी बजी। राजा की नींद खुल गई।','pan','stand','calm'),
(1,'तारा! दरवाज़े पर तो कोई भी नहीं है।','medium','gesture','confused'),
(2,'महाराज, क्या रोज़ इसी समय घंटी बजती है?','shoulder','point','curious'),
(1,'हाँ। ठीक उसी वक़्त जब रसोई से दूध आता है।','push','gesture','think'),
(2,'अच्छा! आज दूध का कटोरा आँगन में रखवा दीजिए।','close','wave','excited'),
(0,'अगली रात, दोनों आँगन में छिपकर देखने लगे।','pan','stand','calm'),
(1,'वहाँ देखो! वो रस्सी कौन खींच रहा है?','push','point','shocked'),
(2,'आपकी बिल्ली! दरवाज़ा खुलवाना सीख गई है।','medium','gesture','amused'),
(1,'तो क्या कल से इसे पहरेदार बना दें?','shoulder','gesture','happy'),
(2,'ज़रूर! मगर दूध की रखवाली किसी और को दीजिएगा।','close','bow','laugh')]
film=Film(title='घंटी का रहस्य',mode='Standard',music=True,burn=False,scenes=[
Scene(courtyardCat=j==7,speaker=i,text=line,place=6 if j==0 else 9 if j<5 else 7,night=True,listener=2 if i==1 else 1,camera=cam,motion=move,mood=mood,sound='bell' if j==0 else 'none',voice='hi_IN-'+['pratham','rohan','priyamvada'][i]+'-medium') for j,(i,line,cam,move,mood) in enumerate(shots)])
if __name__=='__main__':
 import time,psutil
 folder=Path('showcase')
 start=time.monotonic()
 proc=psutil.Process()
 samples=[]
 def monitor():
  while True:
   total=0
   for child in [proc]+proc.children(recursive=True):
    try:total+=child.memory_info().rss
    except psutil.Error:pass
   samples.append(total)
   time.sleep(.2)
 threading.Thread(target=monitor,daemon=True).start()
 d=render(film,folder,progress=lambda *args:print(*args,flush=True))
 print(d,time.monotonic()-start,max(samples)/1048576)
 print(check(folder,film,d))
