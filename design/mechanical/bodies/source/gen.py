"""Shape of Rusty's body shell. Run build.sh, which calls this and parts.py for one variant."""
import re, sys
from pathlib import Path
import numpy as np
from scipy.interpolate import PchipInterpolator as PC
HERE=Path(__file__).parent
CONTACTS='contacts' in sys.argv[3:]  # draft contacts for the charging station, not decided yet
VARIANT,P=sys.argv[1],sys.argv[2].rstrip('/')+'/'  # horned or hornless, and the folder to write
N=8/3; T=2.0
Z=[28,34,60,88,110,130,148]
A=PC(Z,[87,88.5,91,90,76.5,61,45]); F=PC(Z,[101,102,104.5,104.5,91,77,60]); B=PC(Z,[100,101.5,106,107,97,82,63])
def curve(z,inner=False,n=40):
    a,f,b=A(z),F(z),B(z)
    if inner:
        a-=T*np.hypot(1,A.derivative()(z)); f-=T*np.hypot(1,F.derivative()(z)); b-=T*np.hypot(1,B.derivative()(z))
    t=np.linspace(0,2*np.pi,4001)+np.pi/2
    c,s=np.cos(t),np.sin(t)
    x=a*np.sign(c)*abs(c)**(2/N); yn=np.sign(s)*abs(s)**(2/N); y=np.where(yn>0,yn*b,yn*f)
    L=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
    q=np.linspace(0,L[-1],n+1)
    return np.c_[np.interp(q,L,x),np.interp(q,L,y)]
def surf(x,y,o=0):
    f=lambda z:(abs(x)/A(z))**N+((y/B(z)) if y>0 else -y/F(z))**N-1
    lo,hi=88,148
    for _ in range(60):
        m=(lo+hi)/2
        if f(m)<0: lo=m
        else: hi=m
    z=lo;e=1e-3
    g=lambda x,y,z:(abs(x)/A(z))**N+((y/B(z)) if y>0 else -y/F(z))**N
    n=np.array([g(x+e,y,z)-g(x-e,y,z),g(x,y+e,z)-g(x,y-e,z),g(x,y,z+e)-g(x,y,z-e)]);n/=np.linalg.norm(n)
    return np.array([x,y,z]),n
def lst(zs,inner):
    out=[]
    for z in zs:
        c=curve(z if inner is False else min(max(z,28.01),147.9),inner)
        c[-1]=c[0]
        out.append('  ['+', '.join(f'[{x:.2f} mm, {y:.2f} mm, {z:.2f} mm]' for x,y in c)+']')
    return '[\n'+',\n'.join(out)+'\n]'
v=lambda p:'['+', '.join(f'{q:.3f} mm' for q in p)+']'
d=lambda p:'['+', '.join(f'{q:.5f}' for q in p)+']'
def side(y,z):
    "Point and outward normal on the right side of the body"
    n=lambda x:np.array([N/A(z)*(x/A(z))**(N-1),
        np.sign(y)*N*abs(y)**(N-1)/(B(z) if y>0 else F(z))**N,
        (g(x,y,z+.01)-g(x,y,z-.01))/.02])
    g=lambda x,y,z:(abs(x)/A(z))**N+abs(y/(B(z) if y>0 else F(z)))**N
    x=A(z)*(1-abs(y/(B(z) if y>0 else F(z)))**N)**(1/N); q=n(x)
    return np.array([x,y,z]),q/np.linalg.norm(q)
def back(x,z):
    "Point and outward normal on the rear of the body"
    y=B(z)*(1-abs(x/A(z))**N)**(1/N)
    g=lambda x,y,z:(abs(x)/A(z))**N+(y/B(z))**N
    e=.01; q=np.array([g(x+e,y,z)-g(x-e,y,z),g(x,y+e,z)-g(x,y-e,z),g(x,y,z+e)-g(x,y,z-e)])
    return np.array([x,y,z]),q/np.linalg.norm(q)
# Ear pod: a line along the side of the body, rising to the rear
def pod_z(y): return 113+0.10*(y+30)
POD_MIC,POD_FRONT,POD_REAR=-30,-51.5,20
def pod_dir(y):
    a,n=side(y,pod_z(y)); b,_=side(y+.5,pod_z(y+.5)); t=b-a; t-=n*np.dot(t,n)
    return t/np.linalg.norm(t)
WING_Z,WING_SCREW=133,20
if __name__=='__main__':
    zo=[28,40,52,64,76,88,98,108,118,128,138,148]
    zi=[20,28.05,40,52,64,76,88,98,108,118,128,138,145.2]
    H,hn=surf(63,-36); S,sn=surf(50,74); M,un=surf(51,48); TL,tn=surf(0.001,92)
    print('module',M,un,'horn',H,hn,'switch',S,sn,'tail',TL,tn)
    np.save(P+'../pts.npy',np.array([H,hn,S,sn,TL,tn,M,un]))
    s=open(HERE/'shell.tpl').read()
    keep=lambda m: m.group(2) if m.group(1)==VARIANT or (CONTACTS and m.group(1)=='contacts') else ''
    s=re.sub(r'  // <(\w+)>\n(.*?)  // </\1>\n',keep,s,flags=re.S)
    m,mn=side(POD_MIC,pod_z(POD_MIC)); f,fn=side(POD_FRONT,pod_z(POD_FRONT)); r,rn=side(POD_REAR,pod_z(POD_REAR)); w,wn=back(WING_SCREW,WING_Z)
    for k,x in dict(MP=v(m),MN=d(mn),MX=d(pod_dir(POD_MIC)),FP=v(f),FN=d(fn),RP=v(r),RN=d(rn),WP=v(w),WN=d(wn)).items(): s=s.replace('@'+k+'@',x)
    for k,x in dict(UP=v(M*[-1,1,1]),UN=d(un*[-1,1,1]),OUTER=lst(zo,False),INNER=lst(zi,True),HP=v(H),HN=d(hn),SP=v(S),SN=d(sn),SPL=v(S*[-1,1,1]),SNL=d(sn*[-1,1,1]),HPL=v(H*[-1,1,1]),HNL=d(hn*[-1,1,1]),TP=v(TL),TN=d(tn)).items(): s=s.replace('@'+k+'@',x)
    open(P+'shell.part.txt','w').write(s)
