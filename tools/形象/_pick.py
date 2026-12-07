from datetime import date
import random
d=date(2026,12,7); seed=d.year*1000+d.timetuple().tm_yday
r=random.Random(seed).next(16)
rr=random.Random(seed-1).next(16)
sp=r
if sp==rr: sp=(sp+1)%16
print("seed",seed,"pick",r,"prev",rr,"final",sp)
