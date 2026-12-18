import math
grip=(.29,.70); tip=(.07,.04)
for rot in [0,90,120,140,160,180,200,220,240,270]:
    th=math.radians(rot); dx=tip[0]-grip[0]; dy=tip[1]-grip[1]
    vx=dx*math.cos(th)-dy*math.sin(th); vy=dx*math.sin(th)+dy*math.cos(th)
    print(rot, round(math.degrees(math.atan2(vy,vx))), round(vx,2), round(vy,2))
