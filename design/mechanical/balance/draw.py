import sys; sys.path.insert(0,'/home/user/rusty/design/mechanical/balance')
import numpy as np,struct,os
from PIL import Image,ImageDraw,ImageFont
from balance import *
def tri(f):
    b=open('/tmp/cg/'+f,'rb').read();n=struct.unpack('<I',b[80:84])[0]
    return np.frombuffer(b[84:],dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('a','<u2')]),count=n)['v']
W,H=2400,1290; S=4.6; im=Image.new('RGB',(W,H),'#fbfaf7'); d=ImageDraw.Draw(im)
F=lambda s,b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
INK='#25292e'; RED='#c8322b'; BLUE='#1f5fa8'; GREY='#6b7077'
def txt(x,y,s,f,c=INK,a='mm'): d.text((x,y),s,font=f,fill=c,anchor=a)
def arrow(x0,y0,x1,y1,c,w=6):
    d.line([x0,y0,x1,y1],fill=c,width=w); n=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/n,(y1-y0)/n
    d.polygon([(x1+ux*14,y1+uy*14),(x1-ux*14-uy*14,y1-uy*14+ux*14),(x1-ux*14+uy*14,y1-uy*14-ux*14)],fill=c)
G0=960
for k,(ax,title) in enumerate(((AXLE_NOW,'As drawn now'),(AXLE_NEW,'Drive wheels 20 mm further forward'))):
    ox=620+k*1190; X=lambda y:ox+y*S; Z=lambda z:G0-z*S
    m,cx,cy,ch=cg(ax); L=limits(ax,cy,ch)
    mask=Image.new('L',(W,H),0); md=ImageDraw.Draw(mask)
    for f in ('h_shell.stl','h_horn_r.stl','h_tail.stl','h_face.stl','h_chassis.stl'):
        for t in tri(f): md.polygon([(X(p[1]),Z(p[2]-LOWER)) for p in t],fill=255)
    im.paste(Image.new('RGB',(W,H),'#ead9d4'),(0,0),mask); d=ImageDraw.Draw(im)
    d.rounded_rectangle([X(-26),Z(179-LOWER),X(30),Z(138-LOWER)],12,fill='#d9d9d9')
    d.line([ox-560,G0,ox+560,G0],fill=INK,width=5)
    def wheel(y,r,col):
        d.ellipse([X(y-r),Z(2*r),X(y+r),Z(0)],fill=col,outline=INK,width=5)
        d.ellipse([X(y)-9,Z(r)-9,X(y)+9,Z(r)+9],fill='white')
    wheel(ax,36,'#8d949c'); wheel(CASTER_Y+TRAIL,16,'#b4b9be')
    d.line([X(cy),Z(ch),X(cy),G0],fill=RED,width=5)
    R=26; d.ellipse([X(cy)-R,Z(ch)-R,X(cy)+R,Z(ch)+R],fill='white',outline=RED,width=5)
    d.pieslice([X(cy)-R,Z(ch)-R,X(cy)+R,Z(ch)+R],0,90,fill=RED); d.pieslice([X(cy)-R,Z(ch)-R,X(cy)+R,Z(ch)+R],180,270,fill=RED)
    txt(X(cy)+42,Z(ch),'balance point',F(30,True),RED,'lm'); txt(X(cy)+42,Z(ch)+38,f'{ch:.0f} mm high',F(28),RED,'lm')
    yb=G0+42; 
    for q in (ax,cy): d.line([X(q),G0+8,X(q),yb+18],fill=INK,width=3)
    d.line([X(ax),yb,X(cy),yb],fill=RED,width=7)
    txt((X(ax)+X(cy))/2,yb+44,f'{cy-ax:.0f} mm',F(38,True),RED)
    load=(cy-ax)/(CASTER_Y+TRAIL-ax)
    txt(X(ax)-190,yb+44,f'{1-load:.0%} of the weight',F(26),GREY); txt(X(78)+30,yb+44,f'{load:.0%} on the caster',F(26),GREY)
    txt(ox,60,title,F(42,True))
    arrow(X(-60),130,X(-98),130,GREY,5); txt(X(-55),130,'front',F(30),GREY,'lm')
    txt(ox,1105,f"Lifts its caster when it brakes harder than {L['fwd']:.2f} g",F(34,True))
    txt(ox,1155,f"On a 5 % downhill: {limits(ax,cy,ch,.05)['fwd']:.2f} g",F(30))
d.line([1215,50,1215,1190],fill='#d5d3cc',width=3)
txt(W/2,1240,'Estimate from the model. Most weights are from datasheets or guessed, so weigh the finished robot to confirm.',F(27),GREY)
o='/mnt/project-files/chassis/balance/'; os.makedirs(o,exist_ok=True)
im.save(o+'rusty-balance.png'); im.save('/home/user/rusty/design/mechanical/balance/balance.png')
