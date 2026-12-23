"""Original insert animation, painted in the scene coordinate system."""
from math import sin,cos
from PIL import ImageDraw
def reveal(im,t,u):
 d=ImageDraw.Draw(im,'RGBA')
 ink='#382033';fur='#d77838';cream='#ffe5bc'
 def oval(x,y,a,b,c,line=ink):
  d.ellipse((x-a,y-b,x+a,y+b),c,line,3)
 def poly(p,c):
  d.polygon(p,c);d.line(p+[p[0]],ink,3,joint='curve')
 pull=sin(6*t)**2
 x=470;y=365
 oval(x,y+9,106,15,(38,18,33,95),None)
 d.line([(x-40-j*3,y-19-j*j*.09+12*sin(t*4+j*.15)) for j in range(32)],ink,21)
 d.line([(x-40-j*3,y-19-j*j*.09+12*sin(t*4+j*.15)) for j in range(32)],fur,15)
 oval(x-17,y-45,47,57,fur)
 oval(x-8,y-38,29,40,cream,None)
 oval(x-42,y-24,32,30,fur)
 oval(x-29,y,21,9,cream);oval(x+11,y,14,10,cream)
 a=x+7;b=y-111+5*pull
 for k in (-1,1):
  poly([(a+k*39,b),(a+k*40,b-47),(a+k*10,b-23)],fur)
  poly([(a+k*32,b-11),(a+k*36,b-37),(a+k*18,b-16)],'#ec9773')
 oval(a,b,43,34,fur)
 for k in (-1,1):
  oval(a+6+k*18,b-3,10,10,'#c1df94')
  oval(a+10+k*18,b-5,4,7,ink,None)
  oval(a+8+k*18,b-8,2,2,'white',None)
  oval(a+9+k*9,b+13,13,10,cream,None)
  for j in range(3):d.line((a+8+k*13,b+12+j*3,a+8+k*49,b+5+j*10),ink,2)
 poly([(a+3,b+8),(a+14,b+8),(a+9,b+13)],ink)
 h=245+26*pull
 d.line((541,0,541,h+26),'#eab355',6)
 for j in range(0,212,9):d.line((538,j+h%9,544,j+4+h%9),ink,2)
 oval(541,h+26,9,14,'#bf3243')
 d.line((482,316,541,h),ink,25);d.line((482,316,541,h),fur,19)
 oval(541,h,14,13,cream)
 oval(625,390,72,10,(38,18,33,95),None)
 poly([(566,356),(588,390),(657,390),(679,356)],'#249394')
 oval(622,356,56,10,'#fffcec')
 d.line((583,375,662,375),'#ffda80',5)
