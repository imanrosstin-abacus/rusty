"""Involute gear outlines, millimetres. Module 1, 25 degrees, so that even 12 teeth are not undercut."""
import math
PA=math.radians(25)
inv=lambda a: math.tan(a)-a
def gear(z,thin=0.05,m=1.0,add=1.0,ded=1.25,n=7,phase=0.0):
    """thin: taken off each flank, for play. phase in teeth."""
    rp,rb,ra,rf=m*z/2,m*z/2*math.cos(PA),m*(z/2+add),m*(z/2-ded)
    half=math.pi/(2*z)-thin/rp+inv(PA)          # half tooth angle at the base circle
    P=[]
    r0=max(rb,rf)
    for i in range(z):
        c=2*math.pi*(i+phase)/z; L=[]
        for k in range(n+1):
            r=r0+(ra-r0)*k/n; L.append((r,half-inv(math.acos(min(1,rb/r)))))
        side=([(rf,half)] if rf<rb-1e-6 else [])+L
        P+=[(r*math.cos(c-a),r*math.sin(c-a)) for r,a in side]
        P+=[(r*math.cos(c+a),r*math.sin(c+a)) for r,a in reversed(side)]
    return P
