# builds the zone 3 walking route (every coin, both mushrooms routes, hut roof, ledges, stacks)
import json,math,sys
Z3=-161;ZO4=-96.5
zv=lambda v:Z3-v
L=[]
def go(x,v,**o): L.append([x,zv(v),o])
def goz(x,z,**o): L.append([x,z,o])
# arrival + path coins
go(0,7);go(.6,11.5);go(1.3,16)
# sea of grass
go(-14,14);go(-17.4,22.4);go(-22.2,22.2);go(-25,22,j=1);go(-33.4,26.4);go(-21.6,31)
# lagoon stones and islet
go(-16.2,37.2);go(-16.4,40.3,j=1);go(-18.9,43.1,j=1);go(-22.2,45.6,j=1);go(-25.4,46.6);go(-24.8,48.9);go(-25.4,46.6);go(-21.6,45.4);go(-18.9,43.1,j=1);go(-16.4,40.3,j=1);go(-16.2,37,j=1)
# east beach
go(8,33);go(19.6,29.4);go(22.2,20.4);go(18.4,10.4);go(22,7);go(25.2,4.4);go(21,8);go(21,18);go(24.4,27)
# lighthouse
go(28.9,29.2,j=1,jd=2.6);go(31.2,30.6,j=1);go(34.2,31,j=1);go(37.4,31.6,j=1);go(38.3,33.5,j=1,t=150);go(38.3,33.5,t=110,r=.5)
go(40.1,32.4,t=200,n='gallery',w='bounce')
LH=(42,31.2)
for a in [3.4,2.5,1.75,1,.25,-.5]:
    L.append([LH[0]+math.sin(a)*2.6, zv(LH[1])+math.cos(a)*2.6, {'n':'gal%.2f'%a}])
go(38.6,29.2,t=200,n='off gallery');go(36.8,31);go(34.2,31);go(31.2,30.6,j=1);go(28.9,29.2,j=1);go(25,29,j=1)
# back to the jetty and over the channel
go(10,38);go(0,41);go(0,45.8);go(.9,48.6,j=1);go(-.7,51.5,j=1);go(-.5,55,j=1)
go(8.2,60);go(-8,58.4);go(0,58.6)
# pillars (the old spiral)
for x,z,h in [[0,-126,1.2],[3.5,-129.5,2.4],[3.5,-134.5,3.6],[-.5,-136.8,4.8],[-4,-139.2,6]]: goz(x,z+ZO4,j=1)
goz(-4,ZO4-143,j=1)
# terrace, west: grove coins, then down the back way: ledges, hut roof, crates
go(-20,81);go(-36,88);go(-41.4,96.4);go(-34,84);go(-37.6,76.2);go(-40.2,71.8,j=1,n='ledge2');go(-41.2,71.6);go(-40.6,66.4,j=1,n='ledge1');go(-35.2,65.5,j=1,jd=4.7,n='roof');go(-33,65.5);go(-31,63.2);go(-30.9,61.9,n='crateB');go(-28.5,61.9,n='crateA');go(-26,60.5)
# north beach and the stacks
go(10,58);go(22.4,66.6);go(29.5,63.5);go(33.2,62.6,j=1,jd=2.8);go(35.9,63.1,j=1);go(37.6,63.6,j=1,t=150);go(37.6,63.6,t=110,r=.5);go(41.5,65.1,t=220,n='stackB',w='bounce');go(43.2,70.8,j=1,n='overlook')
# terrace east, the ring, the mushrooms, the gate
go(40.4,90.4);go(20,80);go(0,81);goz(0,ZO4-150.5);goz(6,ZO4-152);goz(3,ZO4-155)
goz(4.5,ZO4-158.6);goz(4.5,ZO4-161,j=1,t=260);goz(4.5,ZO4-161,t=120,r=.5);goz(0,ZO4-166);goz(-3,ZO4-163);goz(-4.5,ZO4-158.6);goz(-4.5,ZO4-156,j=1,t=260);goz(-4.5,ZO4-156,t=120,r=.5);goz(0,ZO4-170)
json.dump({'start':[0,0,zv(1)],'legs':L,'zmin':zv(112),'zmax':Z3},open('/home/claude/clover/work3/route3.json','w'))
json.dump(L,open('/home/claude/clover/work3/route3_legs.json','w'))
print(len(L),'legs')
