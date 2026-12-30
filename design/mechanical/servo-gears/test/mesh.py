import numpy as np, math
from gears import gear
def dense(P,k=6):
    P=np.array(P);Q=np.roll(P,-1,0);return np.concatenate([P+(Q-P)*i/k for i in range(k)])
def inside(pts,P):
    P=np.array(P);Q=np.roll(P,-1,0);x,y=pts[:,0:1],pts[:,1:2]
    c=((P[:,1]>y)!=(Q[:,1]>y))&(x<(Q[:,0]-P[:,0])*(y-P[:,1])/(Q[:,1]-P[:,1]+1e-15)+P[:,0]); return c.sum(1)%2==1
rot=lambda P,a:np.array(P)@np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
def clash(a,b,D,t,off,thin=.05):
    A=rot(gear(a,thin),t); B=rot(gear(b,thin),math.pi+math.pi/b-t*a/b+off)+[D,0]
    for X,Y in((dense(A),B),(dense(B),A)):
        q=X[(abs(X[:,0]-a/2)<4)&(abs(X[:,1])<8)]
        if inside(q,Y).any(): return True
    return False
for a,b in((45,15),(40,20),(48,12)):
    for D in(30.0,30.2,30.4):
        plays=[]
        for t in np.linspace(0,2*math.pi/a,9):
            ok=[o for o in np.linspace(-.08,.08,65) if not clash(a,b,D,t,o)]
            plays.append((max(ok)-min(ok))*b/2 if ok else -1)
        print(a,b,D,'play at the pitch circle, mm: %.2f to %.2f'%(min(plays),max(plays)))
    ra,rb=(a/2+1),(b/2+1);ba,bb=a/2*math.cos(math.radians(25)),b/2*math.cos(math.radians(25))
    print(' contact ratio %.2f'%((math.sqrt(ra**2-ba**2)+math.sqrt(rb**2-bb**2)-30*math.sin(math.radians(25)))/(math.pi*math.cos(math.radians(25)))))
