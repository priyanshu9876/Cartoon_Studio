"""Rebuild original thumbnails used by the React picker."""
from engine import roles,places,Scene,scenery
from PIL import Image,ImageDraw
from stage import actor,landscape
from pathlib import Path
out=Path('frontend/public/library')
out.mkdir(parents=True,exist_ok=True)
from cast_gallery import build as build_cast
build_cast()
for i in range(len(places)):
 image=scenery(i,False).crop((40,0,1000,540))
 landscape(image,ImageDraw.Draw(image),Scene(speaker=0,text='Scene',place=i),0,.2,'Classic')
 image.resize((248,140),Image.Resampling.LANCZOS).save(out/f'place{i}.webp',quality=89)
