"""Generate original transparent PNG characters and picker portraits from the live rig."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from players import actor
from cast_profiles import CAST, roles

BASE=Path(__file__).resolve().parent

def build():
    public=BASE/'frontend'/'public'
    for folder in (public/'library',public/'cast-images'):
        folder.mkdir(parents=True,exist_ok=True)
    for i,ident in enumerate(CAST):
        # Render from the existing animated rig at a larger scale for export.
        source=Image.new('RGBA',(720,810))
        actor(ImageDraw.Draw(source),i,360,740,.45,0,'happy','stand',None,.35,render_scale=2)
        box=source.getbbox()
        if not box:raise RuntimeError(f'Empty actor {i}')
        art=source.crop(box)
        padded=Image.new('RGBA',(art.width+48,art.height+48))
        padded.alpha_composite(art,(24,24))
        padded.save(public/'cast-images'/f'actor{i}.png',optimize=True)
        thumb=Image.new('RGBA',(216,278),['#fcdfbd','#d5e8dc','#e9dff2'][i%3])
        pic=padded.copy();pic.thumbnail((212,270),Image.Resampling.LANCZOS)
        thumb.alpha_composite(pic,((216-pic.width)//2,(278-pic.height)//2))
        thumb.convert('RGB').save(public/'library'/f'actor{i}.webp',quality=92)
    # Offline contact sheet, all generated characters including narrator.
    sheet=Image.new('RGB',(1320,1250),'#f7f0e5');d=ImageDraw.Draw(sheet)
    font=ImageFont.truetype(str(BASE/'hindi.ttf'),20)
    for i,ident in enumerate(CAST):
        x=20+(i%6)*216;y=22+(i//6)*306
        with Image.open(public/'library'/f'actor{i}.webp') as img:
            sheet.paste(img.resize((198,255),Image.Resampling.LANCZOS),(x,y))
        d.text((x+99,y+258),roles[i],font=font,fill='#261f2a',anchor='mt')
    sheet.save(BASE/'Cast-Preview.jpg',quality=92)

if __name__=='__main__':build()
