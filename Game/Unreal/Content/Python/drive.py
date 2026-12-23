from math import sin,dist,hypot
from bisect import bisect_right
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
  self.p=list(path)+[path[0]]; self.d=[0.]
  for a,b in zip(self.p,self.p[1:]):self.d.append(self.d[-1]+dist(a,b))
  self.L=self.d[-1];self.pick=pick;self.done=False;self.t=-3.;self.charge=1.;self.place=1;self.times={};self.order=[];self.cue=None;self.slide=0.;self.drift=0.
  self.cars=[[-4-5*(i//2),(-1 if i%2 else 1)*2.,0.] for i in range(6)]
 def at(self,s,x=0):
  s%=self.L;i=bisect_right(self.d,s)-1;f=(s-self.d[i])/(self.d[i+1]-self.d[i]);a,b=self.p[i:i+2];u,v,w=[j+(k-j)*f for j,k in zip(a,b)]
  if x:
   l,m,_=self.at(s-2);h,n,_=self.at(s+2);g=x/max(.01,hypot(h-l,n-m));u-=(n-m)*g;v+=(h-l)*g
  return u,v,w
 def tick(self,dt,gas,brake,turn,boost,drifting=False):
  if self.done:return
  self.t+=dt
  if self.t<0:return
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
    if boost and not getattr(self,'held',False) and gas and not brake and self.charge==1:self.burst=3.
    self.held=boost
    use=self.boosting=getattr(self,'burst',0)>1e-8 and gas and not brake
    if use:
     self.burst=max(0,self.burst-dt);self.charge=0.
    else:
     self.burst=0.;self.charge=min(1,self.charge+dt/6)
     if self.charge>.999999:self.charge=1.
    target=0 if brake or not gas else 38 if use else 29*float(gas)
    turn=max(-1,min(1,turn))
    if drifting and not getattr(self,'driftHeld',False) and v>7 and getattr(self,'air',0)<=0:self.air=.22
    self.driftHeld=drifting;self.air=max(0.,getattr(self,'air',0)-dt);phase=self.air/.22;self.hop=120*phase*(1-phase)
    dr=drifting and v>7 and not brake and self.air<=0
    if dr:target*=1-.105*abs(turn)**1.5
    if not drifting or brake or v<=7:self.skidSide=0
    elif not getattr(self,'skidSide',0) and abs(turn)>.18:self.skidSide=1 if turn>0 else -1
    skidding=dr and getattr(self,'skidSide',0)!=0
    if skidding:self.drift=min(2.8,self.drift+dt)
    elif self.drift:
     if not drifting and self.drift>=1.99 and not brake and v>7 and not use:
      self.puff=.34;v+=2.65
     self.drift=0.
    self.puff=max(0.,getattr(self,'puff',0)-dt) if not brake else 0.
    if self.puff and not drifting:
     p=min(1,self.puff/.34);self.hop=max(self.hop,68*p*(1-p))
    from math import exp,cos
    steer=turn*(.55+.45*abs(turn))
    if skidding:steer=.17*self.skidSide+.81*steer
    from math import atan2,pi
    def tangent(at):
     ax,ay,_=self.at(at-1);bx,by,_=self.at(at+1);return atan2(by-ay,bx-ax)
    road=tangent(s);self.bearing=getattr(self,'bearing',road)
    rate=steer*min(1,v/4)*(2.28 if dr else 1.76)*min(1,26/max(1,v))
    self.yawrate=getattr(self,'yawrate',0)+(rate-getattr(self,'yawrate',0))*(1-exp(-dt*17))
    self.bearing+=self.yawrate*dt
    self.heading=(self.bearing-road+pi)%(2*pi)-pi
    self.slip=getattr(self,'slip',0)+(self.yawrate*(.31 if dr else .028)-getattr(self,'slip',0))*(1-exp(-dt*(8 if dr else 23)))
    travel=self.heading-self.slip
    self.slide=sin(travel)*v
    x+=self.slide*dt
    if abs(x)>4.2:
     edge=1 if x>0 else -1;x=edge*4.18
     if edge*self.slide>0:
      v*=max(.34,1-abs(sin(travel))*.84);self.bearing=road+(.0 if cos(travel)>=0 else pi)-edge*.095*(1 if cos(travel)>=0 else -1);self.slip=0;self.yawrate=0

   else:
    target=25+i*.55+1.8*sin(self.t*.6+i)
    aim=3.4*sin(i*4+s*.017)
    for j,(q,y,_) in enumerate(self.cars):
     if i!=j and 0<q-s<12 and abs(x-y)<2.6:aim=y+3 if y<0 else y-3
    x+=max(-4*dt,min(4*dt,aim-x))
   if i==self.pick:
    accel=23 if use else 16*float(gas);decel=6+24*float(brake)
    v+=max(-decel*dt,min(accel*dt,target-v));q=s+v*dt*cos(travel)
    self.heading=(self.bearing-tangent(q)+pi)%(2*pi)-pi
   else:
    v+=max(-10*dt,min(12*dt,target-v));q=s+v*dt
   for j,(a,b,_) in enumerate(self.cars):
    if not solo and j not in self.times and i!=j and 0<a-s<5 and abs(x-b)<2.3:q=min(q,max(s,a-3.6))
   c[:]=q,max(-4.2,min(4.2,x)),v
   if q>=3*self.L:
    self.times[i]=self.t-dt*(q-3*self.L)/max(.00001,q-s);c[2]=max(10.,v)
  self.order=sorted(self.times,key=self.times.get)
  p=self.cars[self.pick][0];self.place=1+self.order.index(self.pick) if self.pick in self.times else 1+sum(a[0]>p for a in self.cars)
  self.cue='Winner' if self.order else 'Final' if p>=2*self.L else 'Cruise'
  if solo:self.place=1
  self.done=len(self.order)==(1 if solo else len(self.cars)) and self.t-max(self.times.values())>=2.5
  if not solo and self.order and self.t-min(self.times.values())>=15:
   self.order+=sorted((i for i in range(len(self.cars)) if i not in self.times),key=lambda i:-self.cars[i][0]);self.place=1+self.order.index(self.pick);self.done=True
