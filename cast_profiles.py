"""V0.2 original cast bible. Numeric IDs are stable across all existing films.
No recorded celebrity voice or third-party character design is included.
"""
from dataclasses import dataclass

roles=['कथावाचक','राजा उदय','चतुर तारा','रानी','मंत्री','पहरेदार','व्यापारी','किसान','विद्वान','ग्रामवासी','सेवक','बालक','कुम्हार','मीरा','दादी','गुरु','माली','गायिका','नन्ही','दूत','बुनकर','वैद्य']
colors=['#895091','#cf4337','#197c86','#ae3970','#385999','#658345','#903839','#ce7626','#745897','#147558','#99624b','#d58e22','#bf563f','#8952b2','#298183','#be7223','#62804b','#dc4769','#218da1','#5b58aa','#bc6f34','#387466']

@dataclass(frozen=True)
class Identity:
    english: str
    hair: str
    female: bool
    build: str
    motif: str
    accessory: str
    skin: str
    tempo: float  # multiplier of baseline speaking speed
    pitch: int    # eSpeak pitch control / relative neural timbre
    variant: str
    piper: str
    delivery: str

# Independent design choices; role is used, not name guessing. Child roles use
# a gentle higher pitch preset, rather than recordings of children.
CAST=(
 Identity('Narrator','silver',False,'tall','woven','beard','#d79a69',.84,34,'m3','rohan','Measured, warm'),
 Identity('King Uday','turban',False,'broad','royal','royal','#d99b6e',.90,39,'m2','pratham','Steady, commanding'),
 Identity('Tara','bun',True,'slender','diamond','studs','#eab381',1.09,59,'f2','priyamvada','Bright, witty'),
 Identity('Queen','bun',True,'slender','royal','royal','#b97853',.94,54,'f3','priyamvada','Poised, clear'),
 Identity('Minister','turban',False,'tall','woven','spectacles','#e6ae76',.93,43,'m1','rohan','Thoughtful, deliberate'),
 Identity('Guard','short',False,'broad','stripe','guard','#b47750',1.02,36,'m4','pratham','Firm, direct'),
 Identity('Merchant','turban',False,'round','diamond','moustache','#db9666',1.07,47,'m2','pratham','Lively, persuasive'),
 Identity('Farmer','turban',False,'tall','stripe','scarf','#a96e48',.92,42,'m3','rohan','Gentle, unhurried'),
 Identity('Scholar','turban',False,'slender','woven','spectacles','#e2ad85',.88,44,'m1','rohan','Precise, curious'),
 Identity('Villager','short',False,'round','stripe','scarf','#bb7e55',1.02,50,'m2','pratham','Friendly, casual'),
 Identity('Attendant','short',False,'slender','plain','studs','#dca16f',1.12,51,'m1','pratham','Quick, helpful'),
 Identity('Boy','short',False,'child','diamond','none','#e9b480',1.13,65,'m1','pratham','Energetic, playful'),
 Identity('Potter','short',False,'broad','woven','moustache','#b9764f',.94,40,'m3','rohan','Grounded, warm'),
 Identity('Meera','bun',True,'slender','stripe','studs','#dca16f',1.06,60,'f1','priyamvada','Curious, animated'),
 Identity('Grandmother','silver',True,'round','woven','spectacles','#c99068',.81,45,'f4','priyamvada','Soft, patient'),
 Identity('Teacher','silver',False,'tall','plain','beard','#deb18a',.85,33,'m3','rohan','Calm, reflective'),
 Identity('Gardener','short',False,'round','stripe','scarf','#a86b46',1.03,49,'m2','pratham','Upbeat, easygoing'),
 Identity('Singer','bun',True,'tall','diamond','studs','#e4ac82',1.02,62,'f2','priyamvada','Expressive, musical'),
 Identity('Little girl','bun',True,'child','diamond','studs','#b97a52',1.13,69,'f1','priyamvada','Cheerful, quick'),
 Identity('Messenger','turban',False,'slender','stripe','scarf','#d79e73',1.14,48,'m1','pratham','Urgent, energetic'),
 Identity('Weaver','bun',True,'round','woven','studs','#a96d4d',.93,52,'f3','priyamvada','Kind, practical'),
 Identity('Healer','silver',False,'slender','diamond','beard','#e4b68b',.85,37,'m4','rohan','Quiet, reassuring'),
)
assert len(CAST)==len(roles)==len(colors)

def edge_settings(speaker, language, speed, pitch, mode='edge-auto'):
    ident=CAST[speaker]
    female=ident.female if mode=='edge-auto' else mode=='edge-female'
    voice=('hi-IN-SwaraNeural' if female else 'hi-IN-MadhurNeural') if language=='Hindi' else ('en-US-JennyNeural' if female else 'en-US-GuyNeural')
    tempo=ident.tempo if mode=='edge-auto' else 1
    offset=(ident.pitch-(55 if female else 44)) if mode=='edge-auto' else 0
    return voice,max(-50,min(50,round((speed*tempo/150-1)*100))),max(-50,min(50,round(pitch+offset)))

def piper_model(speaker):
    return 'hi_IN-'+CAST[speaker].piper+'-medium'

def catalog():
    return [dict(id=i,name=roles[i],english=p.english,coat=colors[i],hair=p.hair,delivery=p.delivery,tempo=p.tempo,pitch=p.pitch,piper=piper_model(i),image=f'/library/actor{i}.webp',png=f'/cast-images/actor{i}.png') for i,p in enumerate(CAST)]
