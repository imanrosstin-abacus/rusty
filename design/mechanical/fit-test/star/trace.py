import numpy as np
from PIL import Image,ImageOps
im=ImageOps.exif_transpose(Image.open('photo.jpeg')).convert('RGB')
x0,y0=480,590
c=np.asarray(im.crop((x0,y0,1200,1310))).astype(float)
k=1.288
g=c.max(axis=2)   # red jaws have a high max
m=g<95
# flood from hub ring
from collections import deque
s=(int(740*k-y0-0)-0,int((700)*k-x0)) # y,x near hub
s=(int(690*k)-y0,int(610*k)-x0)
print('seed',g[s])
def flood(m,s):
    r=np.zeros_like(m);q=deque([s]);r[s]=1
    while q:
        y,x=q.popleft()
        for a,b in((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
            if 0<=a<m.shape[0] and 0<=b<m.shape[1] and m[a,b] and not r[a,b]: r[a,b]=1;q.append((a,b))
    return r.astype(bool)
r=flood(m,s)
bg=flood(~r,(0,0)); sol=~bg
Image.fromarray((np.where(sol[...,None],[255,160,0],c)*0.5+c*0.5).astype('uint8')).save('mask.png')
# holes: components in sol & ~r
h=sol&~r;H=[]
left=h.copy()
while left.any():
    p=tuple(np.argwhere(left)[0]);b=flood(left,p);left&=~b
    if b.sum()>60: yx=np.argwhere(b).mean(0);H.append((b.sum(),yx[1],yx[0]))
print(len(H),sorted((round(a),round(x),round(y)) for a,x,y in H))
np.savez('d.npz',sol=sol,H=np.array(H),g=g)
