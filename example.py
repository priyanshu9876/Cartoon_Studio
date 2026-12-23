from engine import Film, Scene,render,Path
from quality import check
film=Film(title='बीज का जादू',defaultVoice='eSpeak',mode='Standard',music=False,style='Dawn',scenes=[
 Scene(place=19,speaker=2,listener=7,text='काका, इस छोटे से बीज में क्या छिपा है?',mood='think',camera='pan'),
 Scene(place=19,speaker=7,listener=2,text='एक पूरा बगीचा! बस इसे पानी और थोड़ा समय चाहिए।',mood='happy',camera='medium'),
 Scene(place=19,speaker=2,listener=7,text='तो आज ही लगाते हैं! पहला आम आपका।',mood='happy',motion='wave',camera='zoom')])
if __name__=='__main__':
 folder=Path('sample')
 duration=render(film,folder)
 print(check(folder,film,duration))
