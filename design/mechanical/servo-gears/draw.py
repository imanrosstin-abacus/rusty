"""Draws layout.png: the idea for printed 3:1 gears on the servos."""
import math, sys
from PIL import Image, ImageDraw, ImageFont
W,H=2400,1250; im=Image.new('RGB',(W,H),'#fbfaf7'); d=ImageDraw.Draw(im)
F=lambda s,b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
INK='#25292e';RED='#c8322b';BLUE='#1f5fa8';GREY='#6b7077'
def txt(x,y,s,f,c=INK,a='mm'): d.text((x,y),s,font=f,fill=c,anchor=a,align='center')
def gear(cx,cy,n,S,fill):
    p=[]
    for i in range(n):
        for q,r in((-.27,n/2-1.25),(-.13,n/2+1),(.13,n/2+1),(.27,n/2-1.25)):
            t=2*math.pi*(i+q)/n; p.append((cx+r*S*math.cos(t),cy+r*S*math.sin(t)))
    d.polygon(p,fill=fill,outline=INK)
# left: from the side, front to the left
S=10; g=1020; X=lambda y:620+y*S; Z=lambda z:g-z*S
txt(620,60,'From the side',F(42,True))
d.line([90,g,1180,g],fill=INK,width=5)
wx,wz,sx,sz=-14,36,16,36
d.ellipse([X(wx-36),Z(72),X(wx+36),Z(0)],fill='#d5d9dd',outline=INK,width=5)
d.rounded_rectangle([X(sx-10),Z(sz+10.3),X(sx+30),Z(sz-10.3)],10,fill='#efe6c9',outline=INK,width=3)
gear(X(sx),Z(sz),45,S,'#e9a9a2'); gear(X(wx),Z(wz),15,S,'#a9c4e6')
hx=[(X(wx)+6.9*S*math.cos(math.radians(30+60*i)),Z(wz)+6.9*S*math.sin(math.radians(30+60*i))) for i in range(6)]
d.polygon(hx,fill='#7da6d8',outline=INK)
for x,z,r in((wx,wz,2),(sx,sz,1.5)): d.ellipse([X(x-r),Z(z+r),X(x+r),Z(z-r)],fill=INK)
txt(X(wx)-110,Z(80),'wheel, 72 mm',F(30),GREY)
txt(X(sx)+110,Z(70),'big gear on the servo\n45 teeth',F(30,True),RED)
txt(X(wx)-90,Z(wz)+165,'small gear and\nwheel hex in one\n15 teeth',F(28,True),BLUE)
d.line([110,150,240,150],fill=GREY,width=5); d.polygon([(90,150),(120,136),(120,164)],fill=GREY); txt(260,150,'front',F(30),GREY,'lm')
txt(620,1090,'Center to center 30 mm. The gears can be swapped\nfor 2:1 (40 and 20 teeth) or 4:1 (48 and 12).',F(30))
# right: cut through the axle
d.line([1230,50,1230,1190],fill='#d5d3cc',width=3)
txt(1810,60,'Cut through one wheel axle',F(42,True))
cy=560; T=17; x0=1380
def box(a,b,r,c,lab=None,ly=None,lc=INK):
    d.rectangle([x0+a*T,cy-r*T,x0+b*T,cy+r*T],fill=c,outline=INK,width=3)
    if lab: 
        xm=x0+(a+b)/2*T; up=ly<cy; d.line([xm,cy-r*T if up else cy+r*T,xm,ly+(48 if up else -48)],fill=GREY,width=3); txt(xm,ly,lab,F(28),lc)
box(38,55,11,'#d9d9d9','printed bearing block,\npart of the deck',900)
box(39,44,6.5,'#8d949c'); box(49,54,6.5,'#8d949c')
box(0,14,18,'#d5d9dd','wheel',210); box(14,17,18,'#d5d9dd')
box(14,20,6,'#7da6d8'); box(20,30,8.5,'#a9c4e6','hex and small gear,\none printed part',900,BLUE); box(30,39,4,'#a9c4e6')
box(-3,0,3.5,INK); box(0,60,2,'#55606b'); box(55,59,3.5,INK)
txt(x0+46.5*T,330,'two ball bearings\n4 x 13 x 5 mm',F(28)); d.line([x0+41.5*T,cy-6.5*T,x0+45*T,375],fill=GREY,width=3); d.line([x0+51.5*T,cy-6.5*T,x0+48*T,375],fill=GREY,width=3)
txt(x0+28*T,400,'M4 screw and lock nut',F(28)); d.line([x0+34.5*T,cy-2*T,x0+31*T,430],fill=GREY,width=3)
txt(1810,1090,'The screw clamps wheel, hex and gear together,\nso they turn as one.',F(30))
txt(W/2,1210,'An idea, not a print file. Sizes change once the real wheels are measured.',F(27),GREY)
for o in sys.argv[1:]: im.save(o)
