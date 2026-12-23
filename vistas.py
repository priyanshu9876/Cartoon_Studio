"""Painted layers, cached separately so the camera can move them at different speeds."""
from PIL import Image,ImageDraw
from functools import lru_cache
from math import sin,cos,pi
from random import Random
from types import SimpleNamespace

def gradient(a,b,height):
    im=Image.new('RGB',(1,2))
    im.putdata([a,b])
    return im.resize((1080,height),Image.Resampling.BILINEAR)

def jewel(d,x,y,r,c):
    d.polygon([(x-r,y),(x,y-r*1.6),(x+r,y),(x,y+r*1.6)],c,'#ffd889',2)

@lru_cache(6)
def layers(place,night,style):
    rng=Random(place)
    palace=place in (0,6,9,10,18)
    sky,base=(((23,33,76),(122,112,167)) if night else
              ((126,84,145),(255,174,93)) if style=='Sunset' else
              ((104,172,209),(255,222,172)) if style=='Dawn' else
              ((44,156,211),(228,246,227)))
    back=gradient(sky,base,340)
    d=ImageDraw.Draw(back)
    d.ellipse((740,71,813,144),'#fff4c7')
    for row,c in enumerate(['#83b5b4','#518e95','#367579']):
        pts=[(i,175+row*39+33*sin(i*.013+row+place)+11*sin(i*.036)+rng.randrange(8)) for i in range(-10,1110,12)]
        d.polygon([(0,340),*pts,(1080,340)],c)
    mid=Image.new('RGBA',(1080,540))
    d=ImageDraw.Draw(mid)
    for x in range(-100,1180,12):
        y=301+int(19*sin(x*.021))+rng.randrange(14)
        for dy,c in [(0,'#90ae56'),(11,'#41845c'),(24,'#226858')]:
            d.ellipse((x-23,y+dy-26,x+23,y+dy+28),c)
    if palace:
        for x in (132,362,726,944):
            d.rectangle((x-49,225,x+49,304),'#dc9669')
            d.pieslice((x-50,177,x+50,270),180,360,'#b75b40')
            d.line((x,156,x,181),'#d39748',4)
            jewel(d,x,168,5,'#d77d33')
            for a in range(x-36,x+38,24):
                d.rounded_rectangle((a-7,238,a+7,288),7,'#80434a')
        mid.paste(gradient((251,213,157),(175,87,66),199),(0,341))
        for x in range(-2400,3500,180):d.line((540+(x-540)*.46,342,x,540),'#d28e66',2)
        for y in (344,368,410,490):d.line((0,y,1080,y),'#ffdeb0',3)
        for x in range(0,1080,26):
            d.rounded_rectangle((x,286,x+12,343),6,'#efb983','#91423e',2)
        for y in (282,335):d.rectangle((0,y,1080,y+11),'#b5513f','#ffce78',3)
        for x in range(0,1300,270):
            for r,col in [(146,'#762537'),(139,'#f9b94d'),(135,'#b94238'),(128,'#ffdd8c')]:
                d.arc((x-r,-18,x+r,286),180,360,col,7)
            for a in range(0,181,12):
                angle=a*pi/180
                xx=x+128*cos(angle);yy=134-148*sin(angle)
                d.ellipse((xx-6,yy-6,xx+6,yy+6),'#ffda89','#ad5338')
            for side in (-1,1):
                cx=x+side*135
                for w,c in [(28,'#772c38'),(24,'#c05b3a'),(18,'#ffb65b'),(13,'#e98a45'),(5,'#ffcf7d')]:
                    d.rectangle((cx-w,0,cx+w,363),c)
                for y in (82,104,285,331,352):
                    d.rounded_rectangle((cx-33,y,cx+33,y+13),4,'#aa4936','#ffd67c',3)
                for y in range(137,280,33):jewel(d,cx,y,10,'#196864')
        if place in (0,9):
            for r,c in [(112,'#762d43'),(105,'#ffce63'),(97,'#a83445'),(91,'#711f38')]:
                d.rounded_rectangle((540-r,160-r,540+r,354),r,c)
            for a in range(0,360,15):jewel(d,540+61*cos(a*pi/180),159+61*sin(a*pi/180),6,'#e5974a')
            for r,c in [(40,'#d29143'),(32,'#f4bf60'),(24,'#a13943')]:
                d.ellipse((540-r,159-r,540+r,159+r),c)
            jewel(d,540,159,15,'#15878a')
            for y in (327,344,361):
                w=y-196
                d.rectangle((540-w,y,540+w,y+17),'#933147','#ffd777',3)
            for w,c in [(157,'#f9b955'),(142,'#ad3640'),(113,'#e07a47'),(105,'#922942')]:
                d.polygon([(540-w*.62,378),(540+w*.62,378),(540+w,540),(540-w,540)],c)
        if place==9:
            for k in (-1,1):
                for j in range(5):
                    a=540+k*(114+j*16)
                    d.line((a,0,a,270-j*14),'#a52243' if j%2 else '#d04542',16)
                    jewel(d,a,270-j*14,7,'#ffbf59')
        if place==18:
            for a in range(0,1080,42):
                d.rectangle((a,235,a+30,282),'#ac5239','#e89d67',3)
        if place==10:
            for a in range(0,1080,66):
                d.rectangle((a,61,a+5,282),'#a84f32')
        for x in range(0,1200,135):
            for r,c in [(77,'#f7b957'),(72,'#821336'),(63,'#ab2840'),(46,'#d24944')]:
                d.pieslice((x-r,-50,x+r,49),0,180,c)
            jewel(d,x+67,29,8,'#1a8987')
    else:
        if place in (3,13,17,22,24):
            mid.paste(gradient((72,162,177),(143,220,204),98),(0,259))
        if place==13:
            for x in range(375,711,35):
                if 480<x<605:continue
                y=rng.randint(138,229)
                d.rounded_rectangle((x-25,y,x+42,303),20,'#496b67','#698475',6)
            d.rectangle((481,158,608,312),'#a7eced')
        if place in (4,8,15,19):
            for x in (180,478,830):
                d.rectangle((x,232,x+144,346),'#ffd09b')
                d.polygon([(x-16,239),(x+70,174),(x+164,239)],'#a54330')
                for n in range(1,17):d.line((x+70,175,x-16+11*n,239),'#de7746',3)
                d.rounded_rectangle((x+54,267,x+90,347),13,'#593443')
                for dx in (13,107):d.rectangle((x+dx,267,x+dx+22,298),'#226268','#d88e48',3)
        mid.paste(gradient((161,184,95),(53,116,73),187),(0,353))
        d.polygon([(0,380),(1080,372),(1080,444),(0,467)],'#deaf76')
        for _ in range(320):
            x=rng.randrange(1080);y=rng.randrange(380,540)
            d.line((x,y,x+rng.randrange(3,21),y-1),'#efcb8c' if y<444 else '#94bb57',2)
        for x in (55,1010):
            d.polygon([(x-50,385),(x-22,130),(x+39,100),(x+31,323),(x+76,380)],'#674132')
            for n in range(70):
                a=x+rng.randrange(-165,165);b=rng.randrange(-24,133)
                d.ellipse((a-54,b-42,a+54,b+42),rng.choice(['#155f4b','#36814a','#659b48']))
                for j in range(6):
                    k=a+rng.randrange(-36,36)
                    d.ellipse((k,b,k+9,b+5),'#9fbf55')
    if place==8:
        d.polygon([(481,353),(554,353),(864,540),(132,540)],'#ddab70')
    if place==15:
        for a in range(0,1080,14):
            d.line((a,378,a+6,333+a%21),'#ce882b',3)
            d.ellipse((a,329+a%21,a+9,346+a%21),'#ffc346')
    if place==19:
        for n in range(45):
            a=rng.choice((110,965))+rng.randrange(-100,100)
            b=rng.randrange(44,155)
            d.ellipse((a,b,a+11,b+16),'#ffb332','#b56527')
    if place==17:
        for a in range(120,990,72):
            b=290+a%51
            d.ellipse((a,b,a+46,b+12),'#317e52')
            for j in range(3):d.ellipse((a+j*8,b-11,a+15+j*8,b+3),'#ff99ad')
    if place==22:
        for j in range(6):
            d.rectangle((316-j*17,235+j*16,743+j*17,251+j*16),'#d59763','#984f38')
    if place==24:
        d.polygon([(457,289),(594,289),(554,315),(488,315)],'#733942')
        d.polygon([(513,281),(513,164),(577,281)],'#ffe4a1')
    if night or style=='Sunset':
        shade=Image.new('RGBA',mid.size,'#122151' if night else '#ff6b39')
        mixed=Image.blend(mid,shade,.51 if night else .17)
        mixed.putalpha(mid.getchannel('A'))
        mid=mixed
    return back,mid

special={0,3,4,6,8,9,10,12,13,15,17,18,19,22,24}
def paint(im,s,t,u,style):
    back,mid=layers(s.place,s.night,style)
    pan=(u-.5) if s.camera=='pan' else 0
    im.paste(back,(-60-int(pan*22),0))
    d=ImageDraw.Draw(im)
    for n in range(6):
        x=(n*199+int(t*7))%1210-110
        y=62+n%3*39
        for dx,r in [(-43,16),(0,30),(27,20),(50,12)]:
            d.ellipse((x+dx-r,y-r,x+dx+r,y+10),'#fff2d9' if not s.night else '#494c73')
    x=-60-int(pan*86)
    im.paste(mid,(x,0),mid)
    if s.place in (3,13,17,22,24):
        for n in range(68):
            a=(79*n+int(13*sin(t*2+n)))%960;b=272+n*23%78
            d.line((a,b,a+14+n%25,b),'#c9efdf',2)
        if s.place==13:
            for n in range(30):
                a=486+x+n*4;b=161+(n*61+int(t*142))%118
                d.line((a,b,a,b+30),'#fffef4',2)
                d.ellipse((a,298+sin(t*6+n)*5,a+12,318),'#e6ffff')
    if s.place not in (0,6,9,10,18):
        for k in range(3):
            a=(t*56+265+k*57)%960;b=85+k*14
            d.line((a-14,b+7*cos(t*6+k),a,b+6,a+14,b+7*cos(t*6+k)),'#354453',2)
        for j in range(92):
            a=(j*79+int(4*sin(t*2+j))-int(pan*139))%1010-25;b=475+(j*17)%66
            d.line((a,b+26,a+9*sin(t*2+j),b-15),'#529343',5)
            if j%4==0:d.ellipse((a-5,b-16,a+5,b-6),'#ffbd53')
    else:
        for a in (124+x,955+x):
            d.line((a,0,a,81),'#d29538',3)
            jewel(d,a,92,15,'#ffdf82' if sin(t*4)>0 else '#ffc75e')
