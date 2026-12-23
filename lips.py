"""Frame-sampled phone events, with acoustic classification for unaligned audio."""
import ctypes as c
import numpy as np

class Event(c.Structure):
    _fields_=[('kind',c.c_int),('uid',c.c_uint),('pos',c.c_int),
              ('length',c.c_int),('ms',c.c_int),('sample',c.c_int),
              ('data',c.c_void_p),('phone',c.c_char*8)]

def shape(phone):
    p=phone.strip(",:'~#0123456789")
    if not p or p.startswith('_') or p in ('p','b','m','ph','bh'):return 0
    if p[0] in "w":return -.25
    if p[0] in "O":return -.75
    if p[0] in "v":return .08
    if p[0] in "nl":return .32
    if p[0] in "eE":return .51
    if p[0] in "kg":return .58
    if p[0] in "@":return .78
    if p[0] in "A":return .9
    if p[0] in 'uUw' :return -0.5
    if p[0] in 'oOQ':return -1
    if p[0] in 'iIeEy':return .4
    if p[0] in 'fv':return .15
    if p[0] in 'sSzZtTdDnlrj':return .25
    if p[0] in 'aAV@{':return 1
    return .65

def track(samples,rate,phones):
    hop=round(rate*.025)
    blocks=np.pad(samples,(0,(-len(samples))%hop)).reshape(-1,hop)
    power=abs(np.fft.rfft(blocks*np.hanning(hop)))**2
    centroid=power@np.fft.rfftfreq(hop,1/rate)/(power.sum(1)+1e-10)
    energy=np.sqrt((blocks**2).mean(axis=1))
    level=np.convolve(np.pad(energy,1),[.2,.6,.2],mode='valid')
    # Use spectral brightness for articulation and local energy for jaw opening.
    shapes=np.select([centroid>5000,centroid>3700,centroid>2900,centroid>2400,
       centroid>1950,centroid>1560,centroid<410,centroid<560,centroid<730,centroid<900,
       level>.15,level>.115,level>.085,level>.055],
       [.08,.15,.25,.32,.4,.51,-.25,-.5,-.75,-1.,1.,.9,.78,.65],default=.58)
    if phones:
        starts,labels=zip(*phones)
        idx=np.searchsorted(starts,(np.arange(len(blocks))+.5)*hop/rate,side='right')
        shapes=np.array([0]+[shape(p) for p in labels])[idx]
    shapes[energy<.009]=0
    return shapes
