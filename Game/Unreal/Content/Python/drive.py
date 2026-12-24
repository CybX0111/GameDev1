from math import sin,dist,hypot
from bisect import bisect_right
HALF=4.2 # drivable distance from the centre line to each edge, metres
TIERS=((2.3,3,1.5),(1.35,2,1.),(.6,1,.55)) # drift charge, spark level, boost seconds
class Records:
 def __init__(self,file):
  self.file=file;self.best=float('inf')
  if file and file.exists():
   try:self.best=float(file.read_text())
   except (ValueError,OSError):pass
 def finish(self,t):
  if t>=self.best:return False,self.best
  self.best=t
  if self.file:self.file.write_text(str(t))
  return True,t
class Race:
 def __init__(self,path,pick):
  n=len(path);path=[[sum(w*path[(i+k)%n][c] for k,w in ((-2,.0625),(-1,.25),(0,.375),(1,.25),(2,.0625))) for c in range(3)] for i in range(n)] # iron out wobble in the route points
  self.p=list(path)+[path[0]]; self.d=[0.]
  for a,b in zip(self.p,self.p[1:]):self.d.append(self.d[-1]+dist(a,b))
  self.L=self.d[-1];self.pick=pick;self.done=False;self.t=-3.;self.charge=1.;self.place=1;self.times={};self.order=[];self.cue=None;self.slide=0.;self.drift=0.
  self.level=0;self.mini=0.;self.lean=0.
  self.launch=False;self.held=False
  self.cars=[[-4.7-5.8*(i//3),(i%3-1)*HALF*.723,0.] for i in range(6)] # two rows of three, one per painted box
  self.cars[pick],self.cars[4]=self.cars[4],self.cars[pick] # player starts back middle, with the whole line-up in view
  self.place=4
 def at(self,s,x=0):
  s%=self.L;i=bisect_right(self.d,s)-1;f=(s-self.d[i])/(self.d[i+1]-self.d[i]);n=len(self.p)-1
  # Curve through the route points. Straight pieces between them kick the kart sideways at every point.
  u,v,w=[.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f*f*f) for a,b,c,d in zip(self.p[(i-1)%n],self.p[i],self.p[i+1],self.p[(i+2)%n])]
  if x:
   l,m,_=self.at(s-2);h,n,_=self.at(s+2);g=x/max(.01,hypot(h-l,n-m));u-=(n-m)*g;v+=(h-l)*g
  return u,v,w
 def tick(self,dt,gas,brake,turn,boost,drifting=False):
  if self.done:return
  self.t+=dt
  if self.t < -1e-8:
   self.held=boost
   return
  self.t=max(0.,self.t)
  solo=getattr(self,"solo",False)
  for i,c in enumerate(self.cars):
   if solo and i!=self.pick:continue
   if i in self.times:
    from math import exp
    c[2]+=(13.-c[2])*(1-exp(-dt*1.65));c[0]+=dt*c[2]
    c[1]+=((3.65 if i%2 else -3.65)-c[1])*(1-exp(-dt*1.4))
    if i==self.pick:
     self.heading=getattr(self,'heading',0)*exp(-dt*7);self.slip=0.;self.yawrate=0.;self.hop=0.;self.puff=0.
    continue
   s,x,v=c
   if i==self.pick:
    tap=boost and not self.held
    if tap and gas and not brake and self.charge==1:
     if self.t<=.18 and gas>=.98:
      self.launch=True;self.burst=1.2;v+=6.
     elif self.t>.35:self.burst=3.
    self.held=boost
    use=self.boosting=getattr(self,'burst',0)>1e-8 and gas and not brake
    if use:
     self.burst=max(0,self.burst-dt);self.charge=0.
    else:
     self.burst=0.;self.charge=min(1,self.charge+dt/6)
     if self.charge>.999999:self.charge=1.
    self.mini=0. if brake else max(0.,self.mini-dt)
    target=(0 if v>0 else -10*float(brake)) if brake else 0 if not gas else 38 if use else 36 if self.mini else 29*float(gas)
    turn=max(-1,min(1,turn))
    if drifting and not getattr(self,'driftHeld',False) and v>7 and getattr(self,'air',0)<=0:self.air=.22
    self.driftHeld=drifting;self.air=max(0.,getattr(self,'air',0)-dt);phase=self.air/.22;self.hop=120*phase*(1-phase)
    dr=drifting and v>7 and not brake and self.air<=0
    # Keep full pace while sliding; the stick controls the arc.
    if not drifting or brake or v<=7:self.skidSide=0
    elif not getattr(self,'skidSide',0) and abs(turn)>.18:self.skidSide=1 if turn>0 else -1
    skidding=dr and getattr(self,'skidSide',0)!=0
    if skidding:
     self.drift=min(2.8,self.drift+dt*(.8+.5*max(0,turn*self.skidSide)))
     self.level=next((n for need,n,_ in TIERS if self.drift>=need),0)
    elif self.drift:
     if not drifting and self.level and not brake and v>7:
      self.puff=.34;self.mini=max(self.mini,next(t for _,n,t in TIERS if n==self.level))
     self.drift=0.;self.level=0
    self.puff=max(0.,getattr(self,'puff',0)-dt) if not brake else 0.
    from math import exp,cos
    steer=turn*(.55+.45*abs(turn))
    if skidding:
     into=turn*self.skidSide;steer=self.skidSide*(.42+(.5 if into>0 else .34)*into) # stick tightens or widens the slide, never flips it
    self.lean+=((.16*self.skidSide if skidding else 0.)-self.lean)*(1-exp(-dt*9))
    from math import atan2,pi
    def tangent(at):
     ax,ay,_=self.at(at-1);bx,by,_=self.at(at+1);return atan2(by-ay,bx-ax)
    road=tangent(s);self.bearing=getattr(self,'bearing',road)
    rate=steer*max(-1,min(1,v/4))*(2.5 if skidding else 1.76)*min(1,26/max(1,v))
    self.yawrate=getattr(self,'yawrate',0)+(rate-getattr(self,'yawrate',0))*(1-exp(-dt*17))
    self.bearing+=self.yawrate*dt
    self.heading=(self.bearing-road+pi)%(2*pi)-pi
    self.slip=getattr(self,'slip',0)+(self.yawrate*(.31 if skidding else .028)-getattr(self,'slip',0))*(1-exp(-dt*(8 if skidding else 10)))
    travel=self.heading-self.slip
    self.slide=sin(travel)*v
    x+=self.slide*dt
    self.wall=abs(x)>=HALF and x*self.slide>0
    if self.wall:
     # Redirect outward motion along the rail, without a rebound or drag.
     x=HALF if x>0 else -HALF
     travel=0. if cos(travel)>=0 else pi
     self.slide=self.slip=self.yawrate=0.
     self.bearing=road+travel

   else:
    target=25+i*.55+1.8*sin(self.t*.6+i)
    aim=3.4*sin(i*4+s*.017)
    for j,(q,y,_) in enumerate(self.cars):
     if i!=j and 0<q-s<12 and abs(x-y)<2.6:aim=y+3 if y<0 else y-3
    x+=max(-4*dt,min(4*dt,aim-x))
   if i==self.pick:
    accel=23 if use or self.mini else 16*float(gas);decel=6+24*float(brake)
    if v<=0 and brake:decel=10*float(brake)
    if v<0:accel=6+24*float(gas)
    v+=max(-decel*dt,min(accel*dt,target-v));q=s+v*dt*cos(travel)
    next_road=tangent(q)
    if self.wall:self.bearing=next_road+travel
    self.heading=(self.bearing-next_road+pi)%(2*pi)-pi
   else:
    v+=max(-10*dt,min(16*dt,target-v));q=s+v*dt
   for j,(a,b,_) in enumerate(self.cars):
    if not solo and j not in self.times and i!=j and 0<a-s<5 and abs(x-b)<2.3:q=min(q,max(s,a-3.6))
   c[:]=q,max(-HALF,min(HALF,x)),v
   if q>=3*self.L:
    self.times[i]=self.t-dt*(q-3*self.L)/max(.00001,q-s);c[2]=max(10.,v)
  self.order=sorted(self.times,key=self.times.get)
  p=self.cars[self.pick][0];self.place=1+self.order.index(self.pick) if self.pick in self.times else 1+sum(a[0]>p for a in self.cars)
  self.cue='Winner' if self.order else 'Final' if p>=2*self.L else 'Cruise'
  if solo:self.place=1
  self.done=len(self.order)==(1 if solo else len(self.cars)) and self.t-max(self.times.values())>=2.5
  if not solo and self.order and self.t-min(self.times.values())>=15:
   self.order+=sorted((i for i in range(len(self.cars)) if i not in self.times),key=lambda i:-self.cars[i][0]);self.place=1+self.order.index(self.pick);self.done=True
