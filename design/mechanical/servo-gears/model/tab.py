import json
mot=lambda r,l:[{"motor":"drive_r","speed":r,"most":"0.9 N·m"},{"motor":"drive_l","speed":l,"most":"0.9 N·m"}]
tire={"cylinder":["2 * 36.5 mm","27 mm"],"at":["23 mm",0,0],"turn":[0,"90 deg",0]}
t={"title":"Try it","about":"Drive Rusty with its horns, or look through the body at the 3:1 gears","show":"world","format":"4.163","physics":8,"result":"simulated",
"place":"living_room",
"design":{"finish":{"eyes":"glow","lidar":"gloss"},"standIns":{"tire_r":[tire],"tire_l":[dict(tire,at=["-23 mm",0,0])],"rim_r":[],"rim_l":[]}},
"joints":{"drive_r":{"sound":"motor"},"drive_l":{"sound":"motor"},"swivel":{"friction":"0.001 N·m"},"roll":{"friction":"0.0003 N·m"}},
"let":{"full":"53 rpm","ratio":"3","half_track":"68.5 mm","r":"36.5 mm"},
"grips":{"design":{"kind":"edge","at":[0,"60 mm","151 mm"],"from":[0,1,0.4],"thumb":[0,0,1]}},
"scenes":[
 {"title":"Drive and stop","duration":"6 s","expect":["design stays upright","travel of design over 1 m"],"inputs":["deck.zmax > 0 mm"],
  "design":{"at":[0,"700 mm",0]},
  "camera":{"from":["62 deg","9 deg"],"at":["design",0,0,"90 mm"],"span":"560 mm"},
  "electronics":{"loop":{"gas":"gas + clamp(go - gas, -dt / 0.5 s, dt / 0.5 s)"},"outputs":mot("-full * gas","full * gas")},
  "readouts":[{"name":"Speed","speed":"design"},{"name":"Distance","travel":"design"}],
  "steps":[{"t":"0.6 s","for":"0.05 s","set":"go","to":1,"button":"Drive"},{"t":"3.4 s","for":"0.05 s","set":"go","to":0,"button":"Stop"}]},
 {"title":"See the gears","duration":"12 s","expect":["speed of design under 0.05 m/s"],"inputs":["deck.zmax > 0 mm"],
  "place":"workbench","design":{"fixed":True,"at":[0,0,"15 mm"]},
  "props":{"stand":{"shapes":[{"box":["50 mm","36 mm","56 mm"]}],"material":"pine","at":[0,"-2 mm","28 mm"],"fixed":True}},
  "camera":{"from":["58 deg","12 deg"],"at":["20 mm","-10 mm","90 mm"],"span":"300 mm"},
  "sliders":[{"name":"Servo speed","id":"servo","range":["0 rpm","53 rpm"],"value":"12 rpm","step":"1 rpm","shownAs":"spin (rpm)"}],
  "electronics":{"loop":{"run":"smooth(on, 0.3 s)"},"outputs":mot("-servo * run","servo * run")},
  "readouts":[{"name":"Wheel","text":"{servo * ratio as spin (rpm)}"},{"name":"Would drive at","text":"{servo * ratio * r / 1 rad as speed (m/s)}"}],
  "steps":[{"t":"1.2 s","for":"1 s","change":"shell","opacity":0.08,"button":"See through the body"},*[{"t":"1.2 s","for":"1 s","change":n,"opacity":0.15} for n in("horn_r","horn_l","tail","stop_switch","tray","speaker")],{"t":"1.2 s","for":"1 s","change":"tire_r","opacity":0.12},{"t":"1.2 s","for":"1 s","change":"rim_r","opacity":0.18},
   {"t":"2.4 s","for":"0.05 s","set":"on","to":1,"button":"Turn the servos"},
   {"t":"10.5 s","for":"0.05 s","set":"on","to":0,"button":"Stop the servos"}]},
 {"title":"Turn around","duration":"6 s","expect":["design stays upright","travel of design under 0.15 m"],"inputs":["deck.zmax > 0 mm"],
  "camera":{"from":["25 deg","22 deg"],"at":[0,0,"85 mm"],"span":"480 mm"},
  "let":{"round":"360 deg * half_track / r / ratio"},
  "steps":[{"t":"0.6 s","for":"3 s","drive":"drive_r","to":"-round","most":"0.9 N·m","button":"Turn around"},{"t":"0.6 s","for":"3 s","drive":"drive_l","to":"-round","most":"0.9 N·m"}]}]}
json.dump(t,open('project/try_it.tab.txt','w'),indent=1,ensure_ascii=False)
