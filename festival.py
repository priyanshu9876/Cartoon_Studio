from engine import *
from quality import check
story=Film(title='नदी की आवाज़',mode='Standard',defaultVoice='eSpeak',music=False,scenes=[
 Scene(speaker=0,text='सुबह महल में एक अनोखी पहेली गूँजी।',place=6,camera='pan'),
 Scene(speaker=1,listener=2,text='तारा, कौन बिना मुँह के गाता है?',place=0,camera='medium',mood='think'),
 Scene(speaker=2,listener=1,text='महाराज, आँखें बंद कीजिए।',place=0,camera='close',mood='happy'),
 Scene(speaker=2,listener=1,text='सुनिए, पहाड़ी से पानी कैसे गुनगुना रहा है!',place=13,camera='pan',motion='wave',mood='happy'),
 Scene(speaker=1,listener=2,text='अरे वाह! ये तो झरना है।',place=13,camera='close',mood='surprise'),
 Scene(speaker=2,listener=1,text='और नदी उसका गीत पूरे गाँव तक ले जाती है।',place=3,camera='zoom',mood='happy')])
if __name__=='__main__':
 folder=Path('festival')
 print(check(folder,story,render(story,folder)))
