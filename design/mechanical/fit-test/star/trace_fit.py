import numpy as np
from scipy.optimize import least_squares
from scipy.ndimage import binary_opening,binary_erosion
d=np.load('d.npz');s=binary_opening(d['sol'],iterations=6)
e=s&~binary_erosion(s);yx=np.argwhere(e).astype(float);P=yx[:,::-1]
def sdf(q,r0,r1,h):
    a=np.arctan2(q[:,1],q[:,0]);a=(a+np.pi/6)%(np.pi/3)-np.pi/6
    r=np.hypot(q[:,0],q[:,1]);x=r*np.cos(a);y=np.abs(r*np.sin(a))
    b=(r0-r1)/h;c=np.sqrt(1-b*b);k=-b*0+x*(-0)  # uneven capsule along x
    k=x*c-y*b*1.0
    out=np.where(x*c-y*b*1<0, r-r0, 0)
    t=(x*c+ -y*b); 
    # line distance: normal n=(b,c)
    n=x*b+y*c-r0
    s0=x*c-y*b
    L=h*c
    return np.where(s0<0,r-r0,np.where(s0>L,np.hypot(x-h,y)-r1,n))
def f(p):
    A=np.array([[p[0],p[1]],[p[2],p[3]]]);q=(P-p[4:6])@A.T
    return sdf(q,p[6],p[7],16-p[7])   # tip at 16
k=32/665
a0=np.radians(5)
x0=[k*np.cos(.0),k*np.sin(-.0),0,k,362,370,4.3,2.5]
best=None
for th in np.radians([20,25,30,35,40]):
    x=list(x0);x[0]=k*np.cos(th);x[1]=k*np.sin(th);x[2]=-k*np.sin(th);x[3]=k*np.cos(th)
    r=least_squares(f,x,loss='soft_l1',f_scale=.1,x_scale=[.001]*4+[1,1,.1,.1])
    if best is None or r.cost<best.cost: best=r
p=best.x;res=f(p);A=np.array([[p[0],p[1]],[p[2],p[3]]])
print('rms',np.sqrt((res**2).mean()),'95%',np.percentile(abs(res),95),'r0 %.2f r1 %.2f'%(p[6],p[7]),'centre',p[4:6],'px/mm',1/np.linalg.svd(A)[1])
H=d['H'];q=(H[:,1:]-p[4:6])@A.T
rr=np.hypot(*q.T);ar=H[:,0]*abs(np.linalg.det(A))
print('hole radii',np.round(np.sort(rr),2));print('hole d',np.round(2*np.sqrt(np.sort(ar)/np.pi),2))
# scale check: vertical arm true length in px / px-per-mm
v=np.linalg.inv(A)
print('vertical arm px', [np.linalg.norm(v@np.array([32*np.cos(t),32*np.sin(t)])) for t in np.radians([0,60,120])])
hw=lambda x:p[6]+0 
b=(p[6]-p[7])/(16-p[7]);c=np.sqrt(1-b*b)
for x in(7,10,13.5):print(x,'width',2*(p[6]-x*b)/c)
