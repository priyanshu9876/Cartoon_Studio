"""Articulated local-space rig. Coordinates are relative to the ankle midpoint."""
from acting import arm,faces
from math import sin,cos,pi
from PIL import Image,ImageDraw,ImageColor

def tint(c,f):
 return tuple(min(255,round(z*f)) for z in ImageColor.getrgb(c))

def ease(v):
 v=max(0,min(1,v))
 return v*v*(3-2*v)

def actor(canvas,i,x,y,t,mouth,mood,move,profile,u,render_scale=1):
 from cast_profiles import CAST,colors
 slope0,asym,rise,eyes,smile,tilt,_=faces[mood]
 intensity=ease(u*6)*(.93+.07*sin(t*3+i))
 gold='#ffcd57';light='#fff0ae';ink='#331d29'
 ident=CAST[i]
 formal=i in (1,2,3,4,6,8,13,17,19,20)
 if not formal:gold='#d6b083';light='#ffe3b7'
 coat=profile.coat if profile else colors[i]
 deep=tint(coat,.61); shine=tint(coat,1.22)
 skin=ident.skin
 shadow=tint(skin,.81)
 child=ident.build=='child'
 lady=ident.female
 royal=ident.accessory=='royal'
 hair=profile.hair if profile else ident.hair
 dark='#ddd6c3' if hair=='silver' else '#281d2a'
 scale=.8 if child else 1
 face=1 if x<480 else -1
 phase=(u*6*pi if move=='walk' else u*10*pi if move=='run' else t*10)
 walking=move in ('walk','run') or (move=='enter' and t<.7) or (move=='exit' and u>.8)
 jump=76*sin(pi*min(1,u*1.6)) if move=='jump' else 0
 top=430
 im=Image.new('RGBA',(840,1470))
 d=ImageDraw.Draw(im)
 def point(a,b):return (round(420+3*a*face),round(3*(top+b-jump)))
 def oval(a,b,r,h,c,e=ink,w=1.4):
  xx,yy=point(a,b)
  d.ellipse((xx-r*3,yy-h*3,xx+r*3,yy+h*3),c,e,max(1,round(w*3)))
 def line(q,c=ink,w=1.5):
  d.line([point(*v) for v in q],c,max(1,round(w*3)),joint='curve')
 def poly(q,c,e=ink,w=1.45):
  d.polygon([point(*v) for v in q],c)
  if e:line(q+[q[0]],e,w)
 def bead(a,b,r=5):
  oval(a,b,r,r*1.2,gold,ink,1)
  oval(a,b,r*.63,r*.81,'#007871',None)
  oval(a-1,b-2,r*.24,r*.24,'#e8fff4',None)
 for k in (-1,1):
  stride=k*sin(phase) if walking else 0
  lift=max(0,k*cos(phase))*23 if walking else 0
  knee=(k*17+stride*10+lift*.65,-42-lift*.65)
  ankle=(k*17+stride*23,-7-lift)
  if move=='sit':knee=(k*28,-19);ankle=(k*25,29)
  a,b=ankle
  for c,w in [(ink,21),('#efe2bf',18),('#fff7dc',12)]:line([(k*15,-87),knee,ankle],c,w)
  poly([(a-12,b-4),(a+6,b-7),(a+17,b),(a+25,b-3),(a+20,b+5),(a-12,b+5)],'#63283a')
  line([(a-9,b-3),(a+4,b-5),(a+14,b+1)],gold,2)
 top+=2*sin(2.8*t+i)-(5*abs(cos(phase)) if walking else 0)
 beat=sin(pi*ease(u))**.65
 lean=(6 if move=='run' else 3)*sin(pi*u)
 waist={'child':28,'slender':30,'tall':34,'broad':44,'round':43}[ident.build]
 flare=waist+14+(6*sin(phase) if walking else 2*sin(3*t))
 hem=-20 if lady else -65
 poly([(-waist,-179),(-17,-190),(19,-190),(waist,-179),(waist-5,-116),(flare,hem),(4,hem+9),(-flare,hem),(-waist+5,-116)],coat)
 poly([(-waist,-175),(-waist+6,-116),(-flare+1,hem),(-22,hem+4),(-16,-114)],deep,None)
 for k in (-1,1):
  line([(k*12,-111),(k*28,hem+4)],deep,2)
  line([(k*15,-104),(k*31,hem-1)],shine,1)
 line([(-flare+1,hem-7),(4,hem+2),(flare-1,hem-7)],gold,4)
 # Role-specific textile patterns stay in the body coordinate system.
 for row,b in enumerate(range(-101,hem-12,12)):
  for a in range(-24,25,12):
   if ident.motif=='diamond':
    poly([(a,b-4),(a+3,b),(a,b+4),(a-3,b)],shine,None)
   elif ident.motif=='woven':
    line([(a-3,b-3),(a+3,b+3)],shine,1.2)
   elif ident.motif=='royal':
    oval(a,b,2.2,2.2,gold,None)
   elif ident.motif=='stripe':
    line([(a-4,b),(a+5,b)],shine,1.1)
 if ident.accessory=='guard':
  poly([(-waist,-177),(-waist+14,-187),(waist-7,-125),(waist-20,-113)],'#a67f4c')
  for a in range(-24,25,12):oval(a,-131,2.2,2.2,gold,None)
 if ident.accessory=='scarf':
  poly([(-21,-184),(21,-185),(28,-168),(10,-159),(-3,-169),(-19,-161),(-29,-168)],'#f4d8a3')
  poly([(-7,-166),(11,-165),(19,-126),(-3,-120)],'#f4d8a3')

 if formal:
  poly([(-34,-178),(-18,-187),(33,-119),(21,-107)],'#f6a437' if lady else '#752348')
  line([(-31,-178),(23,-110)],light,2)
  line([(-17,-184),(33,-120)],gold,3)
 else:
  # Practical tunic opening and role-specific work clothing.
  line([(0,-178),(0,-120)],deep,2.6)
  for y0 in (-158,-145,-133):oval(4,y0,2.1,2.1,light,deep,.6)
  if i in (7,12,16):
   poly([(-20,-115),(20,-115),(28,-66),(-28,-66)],'#e7cfac')
   line([(-15,-110),(-19,-70),(19,-70),(15,-110)],'#a58764',1.4)
  if i in (0,15,21):
   poly([(-waist,-177),(-waist+15,-182),(-17,-105),(-27,-80),(-waist-1,-119)],deep)
   line([(-waist+7,-174),(-23,-106),(-31,-86)],light,2)

 for k in (-1,1):
  line([(k*(waist-5),-119),(0,-114)],ink,13)
  line([(k*(waist-5),-119),(0,-114)],gold,10)
  line([(k*(waist-5),-121),(0,-116)],light,2)
 bead(0,-114,8)
 poly([(-13,-219),(15,-219),(15,-182),(0,-170),(-14,-182)],shadow)
 if formal:
  for n in range(17):
   a=n*pi/16
   oval(26*cos(a),-181+26*sin(a),2.8,2.8,light,'#8e4d2d',.75)
  bead(0,-151)

 for k in (-1,1):
  swing=-k*sin(phase)*28 if walking else 0

  a=k*(waist+23)+swing
  b=-85+4*sin(t*2+i)
  strength=ease(u*4)*ease((1-u)*3)*(.91+.09*sin(t*(3+i%3)+i))
  tx,ty=108,-149+6*sin(t*3.4)
  if move=='wave':tx,ty=75+15*sin(7*t),-192
  if move=='point':tx,ty=102,-152+8*sin(t*3)
  if move=='bow':tx,ty=k*7,-167
  if move=='gesture' and mood=='think':tx,ty=20,-175
  if move=='jump':tx,ty=k*86,-189
  if move in ('bow','jump') or k==1 and move in ('gesture','wave','point'):
   a+=(tx-a)*strength;b+=(ty-b)*strength

  shoulder=(k*(waist-5)+lean,-172)
  elbow,(a,b)=arm(shoulder,(a,b),k)
  for color,width in [(ink,26),(coat,23)]:
   line([shoulder,elbow,(a,b)],color,width)
   for j in (shoulder,elbow):oval(*j,width/2,width/2,color,None)
  line([(shoulder[0]-5,shoulder[1]),(elbow[0]-5,elbow[1])],shine,3)
  oval(a,b,11,10,gold)
  if k==1:hand=(a,b)
  angle=(-pi/2 if move in ('wave','bow') or mood=='think' else -.28) if move in ('gesture','wave','point','bow','jump') and (k==1 or move in ('bow','jump')) else pi/2
  if (k==1 and move in ('gesture','wave','point')) or move in ('bow','jump'):
   angle=pi/2+(angle-pi/2)*strength
  def finger(dx,dy):return (a+cos(angle)*dx-sin(angle)*dy,b+sin(angle)*dx+cos(angle)*dy)
  oval(*finger(9,0),9,9,skin)
  for j in range(4):
   q=[finger(10,j*4-6),finger(14 if move=='point' and j else 25-abs(j-1)*2,j*4.7-7)]
   line(q,ink,5);line(q,skin,3.6)
  line([finger(7,-4),finger(14,-12)],ink,6);line([finger(7,-4),finger(14,-12)],skin,4)
 # Independent head transform supplies listening tilt and speech emphasis.
 nod=sin(t*4+i)*1.6+beat*(11 if move=='bow' else 2)
 angle=.05*sin(2*t+i)+tilt*.01745*intensity
 shift=8 if move!='turn' else 9*cos(pi*u)
 drift=lean+beat*4
 def point(a,b):
  h=b+229
  return round(420+3*face*(drift+a*cos(angle)-h*sin(angle))),round(3*(top-jump-229+nod+h*cos(angle)+a*sin(angle)))
 if hair=='bun':
  oval(-38,-252,21,24,dark)
  for n in range(8):oval(-43+17*cos(n*.44),-253+19*sin(n*.44),3.8,4,light,'#a06732',.7)
 oval(-5,-239,42,48,dark)
 for k in (-1,1):
  oval(k*37,-224,8,13,skin)
  oval(k*37,-223,4,7,shadow,None)
  if lady or royal or ident.accessory=='studs':
   oval(k*37,-210,5,7,gold)
   bead(k*37,-200,4)
 jaw={'broad':29,'round':27,'tall':20,'slender':16,'child':23}[ident.build]
 poly([(-36,-253),(-19,-271),(17,-272),(37,-253),(39,-227),(34,-208),(jaw,-194),(7,-188),(-9,-189),(-jaw-3,-198),(-36,-219)],skin)
 poly([(-35,-246),(-27,-222),(-16,-201),(5,-189),(-9,-190),(-jaw-2,-199),(-35,-219)],shadow,None)
 blink=(t+.47*i)%(2.8+i*.045)
 openness=min(1,abs(blink-.1)*11)
 for k in (-1,1):
  a=shift+16*k
  h=(6.5+(eyes-6.5)*intensity)*openness
  if h>1:
   oval(a,-231,10.4,h,'#fffcf1',ink,1)
   gaze=shift*.34+sin(t*1.7+i)
   oval(a+gaze,-231,4.4,min(h,5.6),'#603428',ink,1)
   oval(a+gaze,-231,2.7,min(h,4),ink,None)
   oval(a+gaze-1,-233,1.4,1.4,'white',None)
  line([(a-11,-231),(a-6,-231-h*.85),(a,-231-h),(a+7,-231-h*.8),(a+11,-231)],ink,2)
  slope=(slope0+k*asym)*intensity
  h=-244-(rise+k*asym*.45)*intensity+sin(t*3+i)
  poly([(a-k*10,h),(a-k*9,h-4),(a+k*4,h+slope-5),(a+k*12,h+slope),(a+k*3,h+slope-1)],dark,None)
 line([(shift+1,-231),(shift+6,-219),(shift+2,-217),(shift-3,-218)],'#93432a',1.4)
 # Cheek and age details: static identity, separate animated mouth/brows.
 if ident.build in ('round','child'):
  for k in (-1,1):oval(shift+k*23,-216,5,2.7,tint(skin,.9),None)
 if ident.accessory=='spectacles':
  for k in (-1,1):oval(shift+16*k,-231,13,11,None,'#674a34',1.8)
  line([(shift-3,-231),(shift+3,-231)],'#674a34',1.6)
  for k in (-1,1):line([(shift+k*29,-231),(k*38,-234)],'#674a34',1.4)
 if i in (0,14,15,21):
  for k in (-1,1):
   line([(shift+k*21,-220),(shift+k*26,-218)],shadow,1.2)
   line([(shift+k*19,-217),(shift+k*23,-215)],shadow,.9)
 if ident.accessory=='beard':
  poly([(-31,-217),(-22,-210),(-15,-213),(-12,-204),(0,-195),(14,-205),(20,-212),(31,-216),(30,-192),(19,-181),(5,-171),(-12,-177),(-28,-191)],dark)
  for a in (-19,-10,0,12,22):line([(a,-195),(a*.5,-181)],tint(dark,1.1),1.2)

 if lady:oval(shift,-247,2.5,3.5,'#b1263e',None)
 if mouth:
  r,h=min({-.25:(4,3),-.75:(6,6),.08:(8,1),.32:(12,3),.51:(14,5),.58:(9,5),.78:(11,7),.9:(13,8),-.5:(5,4),-1:(7,8),.15:(9,2),.25:(11,2),.4:(13,4),.65:(10,6),1:(11,8)}.items(),key=lambda v:abs(v[0]-mouth))[1]
  oval(shift,-204,r,h,'#55182b')
  if mouth>0:oval(shift,-204-h*.43,r-2,1.5,'#fff7e1',None)
  if h>4:oval(shift,-204+h*.5,r-3,1.8,'#f27d80',None)
 else:
  curve=1+(smile-1)*intensity
  line([(shift-10,-204),(shift,-204+curve),(shift+9,-204)],'#802634',2)
 if ident.accessory in ('moustache','beard') or i in (1,4,8):
  for k in (-1,1):
   poly([(shift,-213),(shift+k*5,-216),(shift+k*18,-211),(shift+k*25,-215),(shift+k*21,-208),(shift+k*12,-207),(shift,-211)],dark,ink,1)
 if hair=='turban':
  oval(0,-269,47,27,coat)
  for n in range(4):
   line([(-44,-274+n*5),(-8,-260+n*3),(41,-275+n*4)],deep,3)
  if ident.motif=='stripe':
   for a in (-26,-12,2,16,30):line([(a,-282),(a+5,-267)],shine,1.4)

  line([(-42,-263),(-8,-252),(42,-271)],gold,5)
  line([(-41,-264),(-8,-253),(42,-272)],light,1)
 else:
  poly([(-38,-230),(-42,-260),(-29,-275),(-4,-284),(30,-277),(40,-254),(15,-262),(-1,-255),(-22,-254)],dark)
  line([(-32,-257),(-15,-265),(5,-268)],'#896052',2)
 if royal:
  poly([(-44,-267),(-46,-302),(-28,-284),(-18,-302),(0,-281),(19,-307),(29,-285),(46,-302),(44,-267),(0,-257)],gold)
  line([(-42,-274),(0,-265),(42,-274)],'#b26123',4)
  for a in (-29,-15,16,29):oval(a,-275,3,3,'#c23533')
 if royal or hair=='turban':bead(shift,-267 if royal else -257,9 if royal else 5)
 if ident.accessory=='guard':
  poly([(-40,-254),(-39,-280),(0,-298),(40,-280),(40,-254),(0,-269)],deep)
  line([(-37,-263),(0,-277),(37,-263)],gold,4)

 sprite=im.resize((round(280*scale*render_scale),round(490*scale*render_scale)),Image.Resampling.LANCZOS)
 # For RGBA export preserve original alpha instead of multiplying it twice.
 left,top_px=round(x-140*scale*render_scale),round(y-430*scale*render_scale)
 if canvas._image.mode=='RGBA':canvas._image.alpha_composite(sprite,(left,top_px))
 else:canvas._image.paste(sprite,(left,top_px),sprite)
 return round(x+hand[0]*scale*face),round(y+(hand[1]+top-430-jump)*scale)

def shoulder(im,i,side,t,profile):
 from cast_profiles import CAST,colors
 from PIL import ImageFilter
 coat=profile.coat if profile else colors[i]
 fg=Image.new('RGBA',(360,540))
 d=ImageDraw.Draw(fg)
 y=round(4*sin(2*t+i))
 d.ellipse((-165,308+y,294,842),tint(coat,.65),'#351c2f',6)
 d.arc((-151,324+y,273,794),270,352,'#d79543',12)
 d.polygon([(0,240),(113,237),(149,339),(62,388),(0,358)],'#9f5736')
 d.ellipse((-81,18+y,185,305+y),'#392331','#281726',5)
 d.ellipse((128,181+y,180,250+y),'#bd7848','#351c2f',4)
 d.ellipse((142,238+y,171,277+y),'#d69545','#543337',4)
 if (profile.hair if profile else CAST[i].hair)=='turban':
  d.ellipse((-108,-18+y,209,158+y),tint(coat,.76),'#281726',6)
  d.line([(0,138+y),(94,124+y),(201,69+y)],'#dea441',13)
  if i==1:d.polygon([(0,0),(181,0),(175,73),(0,101)],'#d49836','#653324',5)
 else:d.ellipse((-25,-13,117,111),'#342331')
 fg=fg.filter(ImageFilter.GaussianBlur(4))
 if side>0:fg=fg.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
 im.paste(fg,(600 if side>0 else 0,0),fg)
