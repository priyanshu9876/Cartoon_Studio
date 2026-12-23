"""Procedural scenery and articulated actors for the 960 by 540 production stage."""
from math import sin,cos,pi
from PIL import Image,ImageDraw

def landscape(im,d,s,t,u,style):
 from vistas import special,paint
 if s.place in special:return paint(im,s,t,u,style)
 p=s.place
 if p in (1,3,4,5,8,12,13,15,17,19,20,22,23,24):
  for n in range(4):
   x=(n*303+int(t*5)-int(u*16))%1180-100
   for dx,r in [(-45,18),(0,35),(39,24)]:
    d.ellipse((x+dx-r,60+n*12-r,x+dx+r,75+n*12),'#fef5db' if not s.night else '#465476')
  if p in (12,13,23,24):
   for n in range(7):
    x=n*180-30-int(u*25); y=115+((n*97)%120)
    d.polygon([(x-246,361),(x,y),(x+214,361)],'#cc914f' if p==23 else '#507b8b')
    if p!=23:
     d.polygon([(x,y),(x+214,361),(x+25,361)],'#365872')
     d.polygon([(x,y),(x-48,y+50),(x,y+34),(x+45,y+55)],'#e4f2ef')
  if p in (3,13,17,20,22,24):
   d.rectangle((0,282,960,375),'#2a8498')
   if p==13:
    d.rectangle((383,181,552,334),'#88d9dc')
    for n in range(24):
     y=184+(n*27+int(t*115))%120
     d.line((390+n*7,y,390+n*7,y+30),'#dcfafa',3)
   for n in range(55):
    x=(n*127+int(10*sin(t+n)))%960;y=290+n*47%81
    d.line((x,y,x+16+n%21,y),'#9be5de',2)
    if p==17 and n%4==0:d.ellipse((x,y-8,x+19,y),'#fc9aaf')
   if p==20:
    d.line((0,345,960,345),'#8c4d39',12)
    for x in range(0,960,60):d.rectangle((x,300,x+6,359),'#844232')
    d.line((0,305,960,305),'#ecb577',6)
  if p in (4,15,8,19):
   for x in (25,409,781):
    d.rectangle((x,265,x+153,360),'#f9ce88')
    d.polygon([(x-20,267),(x+77,195),(x+174,267)],'#b04c36')
    d.rectangle((x+53,298,x+97,359),'#663a39')
   if p==8:d.polygon([(462,358),(505,358),(830,540),(94,540)],'#dfa871')
   if p==15:
    for x in range(-900,960,82):d.line((480+x//3,358,480+x,540),'#bc983e',9)
  if p in (1,5,19,22):
   for n in range(95):
    x=(n*83+int(5*sin(t+n)))%960;y=112+n*73%178
    d.ellipse((x,y,x+12,y+7),'#ffbd42' if p==19 else '#81b75a')
  for n in range(3):
   x=int((t*45+140+n*55)%1040);y=72+n*19
   d.line((x-13,y+6*sin(t*7),x,y+5,x+13,y+6*sin(t*7)),'#374660',2)
 else:
  for x in range(-40,1060,265):
   for r,c in [(110,'#ffdc84'),(101,'#752843'),(92,'#e19b4a')]:
    d.arc((x+55-r//2,18,x+180+r//2,305),180,360,c,5)
   for j in range(8):
    a=x+19+j*29
    d.polygon([(a,11),(a+10,27),(a,43),(a-10,27)],'#ffe69a')
   if p in (2,16):
    for j in range(9):d.rectangle((x+j*29,195,x+j*29+29,231),'#fff4c9' if j%2 else '#277d84')
    d.rectangle((x,316,x+249,362),'#86402c')
    for j in range(15):d.ellipse((x+j*16,302,x+j*16+17,320),'#ffca42' if j%2 else '#ca4438')
   if p in (11,21,14):
    d.rectangle((x+30,139,x+218,327),'#275655','#ffcc6a',6)
    if p==14:d.text((x+58,207),'3 + 4 = 7',fill='white',font_size=24)
    else:
     for row in range(3):
      for j in range(11):
       a=x+40+j*15;b=191+row*58
       d.rectangle((a,b-32-j%4*4,a+12,b),['#e49744','#50aa95','#cf5343'][(j+row)%3])
      d.line((x+30,b,x+218,b),'#d28c53',5)
  for n in range(15):
   x=105+n*53
   d.polygon([(x,427),(x+16,445),(x,463),(x-16,445)],'#efae60')
 if p in (0,6,7,9,10,18):
  for x in range(12,1000,132):
   length=34+((x+13*p)%73)
   a=x+round(4*sin(t+x))
   d.line((x,0,a,length),'#6c3a44',3)
   d.polygon([(a,length-9),(a-13,length+8),(a,length+28),(a+13,length+8)],['#fac747','#75ceca','#fd9966'][p%3],'#703249')
 if p==9:
  d.rounded_rectangle((382,109,578,365),60,'#8c2737','#ffd76d',10)
  d.rounded_rectangle((366,308,594,378),12,'#ac424b','#ffe4a3',8)
 if p==18:
  for x in range(0,960,58):d.rectangle((x,63,x+32,111),'#99433c','#e5a060',3)
 if p==7:
  for n in range(14):
   x=40+68*n
   d.ellipse((x,338,x+20,361),'#f8cc64')
 if p==23:
  for x in (75,394,830):
   d.line((x,358,x,255),'#508554',14)
   d.line((x-27,282,x-27,305,x+30,305,x+30,271),'#629954',10)
 if p==24:
  for x in (103,467,791):
   d.polygon([(x,301),(x,245),(x+43,298)],'#ffe8c9')
   d.polygon([(x-19,303),(x+54,303),(x+39,316),(x,316)],'#86352b')
 if style!='Classic' or s.night:
  tint='#162556' if s.night else '#f65b35' if style=='Sunset' else '#f5cbd9'
  im.paste(Image.blend(im,Image.new('RGB',im.size,tint),.26 if s.night else .19))

from players import actor
