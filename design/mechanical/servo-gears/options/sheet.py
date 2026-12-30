from PIL import Image,ImageDraw,ImageFont
import sys
W,H=2400,1900; o=Image.new('RGB',(W,H),'#fafbfb'); d=ImageDraw.Draw(o)
F=lambda s,b=False: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
T=[('now','1. Straight teeth (test print)','Strength: the starting point\nRework: none'),
('wide','2. Wider, 14 mm','Strength: 1.75 times\nRework: wheels 6 mm further out'),
('large','3. Bigger teeth','Strength: about 1.5 times\nRework: axle 6 mm further away'),
('herring','4. Herringbone, 12 mm wide','Strength: 1.5 times or more, and smoother\nRework: wheels 4 mm further out'),
('ring','5. Ring gear','More teeth share the load, dirt stays out\nRework: new mount and axle'),
('pins','6. Steel pins','Small gear hardly wears\nRework: new gear pair, bought pins')]
for i,(n,t,s) in enumerate(T):
    x,y=i%3*800,90+i//3*890
    im=Image.open(f'/home/user/gearopts/{n}.png').convert('RGB').resize((760,570),Image.LANCZOS); o.paste(im,(x+20,y+90))
    d.text((x+400,y+40),t,font=F(36,True),fill='#25292e',anchor='mm')
    d.multiline_text((x+400,y+735),s,font=F(28),fill='#4a5058',anchor='mm',align='center',spacing=12)
    if n=='herring': d.rounded_rectangle([x+14,y-6,x+786,y+800],24,outline='#1f7a4d',width=7); d.text((x+400,y+840),'my pick, if we want more than straight teeth',font=F(28,True),fill='#1f7a4d',anchor='mm')
d.text((W/2,45),'Six ways to pass the servo\'s force to the wheel, all about 3 : 1',font=F(40,True),fill='#25292e',anchor='mm')
d.text((W/2,1872),'Red: on the servo. Blue: on the wheel. Sketches, not print files. Strength is calculated or estimated, not tested.',font=F(26),fill='#6b7077',anchor='mm')
for p in sys.argv[1:]: o.save(p)
