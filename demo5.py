from engine import *
from quality import check
shots=[
 (0,'बगीचे में आम गिनते हुए राजा अचानक चौंक उठे।','pan','stand','calm'),
 (1,'तारा, ये आम किसने चुराए?','shoulder','point','angry'),
 (2,'महाराज, पहले बताइए, कल आपने कितने आम गिने थे?','push','gesture','happy'),
 (1,'दस! आज तो सिर्फ़ आठ हैं।','close','gesture','surprise'),
 (2,'महाराज, नाश्ते में आपने कितने आम खाए थे?','shoulder','point','happy'),
 (0,'राजा कुछ देर सोचते रहे।','reaction','gesture','think'),
 (1,'दो! अरे, तो चोर मैं ही निकला!','medium','gesture','surprise'),
 (2,'तो सज़ा में कल आप सबको आम खिलाइए!','push','bow','happy')]
film=Film(title='आम का चोर',defaultVoice='eSpeak',mode='Standard',music=False,scenes=[
 Scene(speaker=i,text=line,place=19,listener=2 if i==1 else 1,camera=cam,motion=move,mood=mood) for i,line,cam,move,mood in shots])
if __name__=='__main__':
 folder=Path('demo')
 print(check(folder,film,render(film,folder)))
