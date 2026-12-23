from math import hypot,sqrt
# brow slope, asymmetry, lift, eye height, smile, tilt, speech duration multiplier
faces={
'calm':(0,0,0,6.5,1,0,1),'happy':(1,0,2,5,4,-3,.96),
'sad':(5,0,-1,5,-4,5,1.12),'surprise':(0,0,4,9,0,-5,.94),
'angry':(-6,0,-2,5,-4,3,.95),'think':(0,5,1,5,0,8,1.1),
'fear':(4,1,4,9,-3,-7,1.03),'confused':(2,5,1,7,-2,7,1.05),
'suspicious':(-2,4,-1,4,-1,-4,1.08),'excited':(1,2,4,8,5,-4,.91),
'curious':(0,3,3,8,2,6,1.04),'embarrassed':(3,-2,0,5,2,9,1.08),
'confident':(-2,2,1,6,3,-5,.98),'disappointed':(4,0,-2,4,-3,4,1.12),
'laugh':(2,0,3,3,6,-8,.93),'proud':(-1,-2,2,5,4,-6,1),
'worried':(4,-1,1,7,-2,2,1.06),'relieved':(2,0,1,4,3,3,1.08),
'stern':(-4,0,0,6,-2,0,1.04),'amused':(0,-4,1,5,4,-3,.97),
'shocked':(1,0,5,10,-2,-9,1.07),'doubtful':(1,-5,0,5,-2,5,1.06),
'determined':(-3,0,-1,6,1,4,.96),'sleepy':(1,0,-3,3,0,10,1.14),
'grateful':(3,0,2,6,4,5,1.04)}
def arm(origin,target,side):
 x,y=origin
 dx,dy=target[0]-x,target[1]-y
 length=hypot(dx,dy)
 if length<.001:dx,dy,length=0,1,1
 dx/=length;dy/=length
 r=max(19,min(89,length))
 height=sqrt(45**2-(r/2)**2)
 return (x+dx*r/2-side*dy*height,y+dy*r/2+side*dx*height),(x+dx*r,y+dy*r)
