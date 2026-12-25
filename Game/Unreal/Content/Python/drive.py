from math import sin,dist,hypot
import random
from bisect import bisect_right
HALF=4.2 # drivable distance from the centre line to each edge, metres
TIERS=((2.3,3,1.5),(1.35,2,1.),(.6,1,.55)) # drift charge, spark level, boost seconds
# Rivals: most they ease off (m/s), how hard they chase for each metre, how far ahead they like to be (m), and their top pace (m/s).
CHASE=(3.,.09,65.,31.8)
# Slipstream, the same for all six: nearest and farthest gap (m), how well lined up (m), seconds to build, seconds to fade, extra speed (m/s).
WIND=(3.4,17.,1.5,1.1,.9,3.2)
# Santa, Pip, Frost, Crumb, Cedar, Captain: how heavy each one is and how far it reaches to each side, metres.
WEIGHT=(1.1,.92,1.,1.,.92,1.1);REACH=(1.25,.75,1.15,1.15,.75,1.25);LONG=3.3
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
  rest=[i for i in range(6) if i!=pick];spots=[self.cars[i] for i in rest];random.shuffle(spots) # rivals swap boxes every race, so nobody always starts in front
  for i,c in zip(rest,spots):self.cars[i]=c
  self.place=4
  # Crashes: sideways shove (m/s), wobble (degrees and its speed), bounce height (cm and its speed), and what just happened.
  self.knock=[0.]*6;self.wob=[0.]*6;self.wobv=[0.]*6;self.rise=[0.]*6;self.risev=[0.]*6;self.side=[0.]*6;self.hits=[];self.rest={}
  self.wind=[0.]*6;self.form=random.sample(range(6),6) # wind picked up behind others; whose turn it is to feel quick
  self.flying=set() # racers sailing over everyone on a hook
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
  solo=getattr(self,"solo",False);was=[c[1] for c in self.cars];self.draft(dt,solo)
  for i in self.form: # a different order every race, so the first in the list never has an edge
   c=self.cars[i]
   if solo and i!=self.pick:continue
   if i in self.times:
    from math import exp
    c[2]+=(13.-c[2])*(1-exp(-dt*1.65));c[0]+=dt*c[2]
    c[1]+=((3.65 if i%2 else -3.65)-c[1])*(1-exp(-dt*1.4))
    if i==self.pick:
     self.boosting=self.launch=False;self.mini=0. # over the line: everything off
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
     self.burst=0.;self.launch=False;self.charge=min(1,self.charge+dt/6)
     if self.charge>.999999:self.charge=1.
    self.mini=0. if brake else max(0.,self.mini-dt)
    target=(0 if v>0 else -10*float(brake)) if brake else 0 if not gas else 38 if use else 36 if self.mini else 29*float(gas)
    if gas and not brake:target+=WIND[5]*self.wind[i]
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
    x+=(self.slide+self.knock[i])*dt
    self.wall=abs(x)>=HALF and x*self.slide>0
    if self.wall:
     # Redirect outward motion along the rail, without a rebound or drag.
     x=HALF if x>0 else -HALF
     travel=0. if cos(travel)>=0 else pi
     self.slide=self.slip=self.yawrate=0.
     self.bearing=road+travel

   else:
    # Everyone has the same pace. Each gets quicker and slower spells in turn, so the lead keeps changing hands.
    turnup=sin(self.t*.22+self.form[i]*1.0472);target=26.4+1.2*turnup
    # Keep it a race: chase the player and try to get past, but ease off when far in front. Flat-out driving still beats them.
    if self.t>4:
     ease,pull,want,top=CHASE;target+=max(-ease,min(top+turnup-target,(min(self.cars[self.pick][0],3*self.L)+want-s)*pull))
    target+=WIND[5]*self.wind[i]
    aim=3.4*sin(self.form[i]*4+s*.017)
    ahead=[(q-s,y) for j,(q,y,_) in enumerate(self.cars) if i!=j and 0<q-s<WIND[1] and abs(x-y)<2.6]
    if ahead:
     gap,y=min(ahead);aim=y if gap>=12 else y+3 if y<0 else y-3 # tuck in behind the nearest one, then swing out and pass
    x+=max(-4*dt,min(4*dt,aim-x))*(1 if abs(self.knock[i])<1 else .25)+self.knock[i]*dt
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
   c[:]=q,max(-HALF,min(HALF,x)),v
   if q>=3*self.L:
    self.times[i]=self.t-dt*(q-3*self.L)/max(.00001,q-s);c[2]=max(10.,v)
  self.side=[(c[1]-w)/dt for c,w in zip(self.cars,was)]
  self.collide(dt,solo)
  self.order=sorted(self.times,key=self.times.get)
  p=self.cars[self.pick][0];self.place=1+self.order.index(self.pick) if self.pick in self.times else 1+sum(a[0]>p for a in self.cars)
  self.cue='Winner' if self.order else 'Final' if p>=2*self.L else 'Cruise'
  if solo:self.place=1
  self.done=len(self.order)==(1 if solo else len(self.cars)) and self.t-max(self.times.values())>=2.5
  if not solo and self.order and self.t-min(self.times.values())>=15:
   self.order+=sorted((i for i in range(len(self.cars)) if i not in self.times),key=lambda i:-self.cars[i][0]);self.place=1+self.order.index(self.pick);self.done=True
 def draft(self,dt,solo):
  """Sit straight behind anyone and they take the wind for you: it builds up, then lingers just long enough to swing past."""
  from math import cos
  near,far,line,build,fade,_=WIND
  for i,(s,x,v) in enumerate(self.cars):
   tucked=not solo and self.t>1 and v>14 and i not in self.times and i not in self.flying and (i!=self.pick or cos(getattr(self,'heading',0))>.9) and any(j!=i and j not in self.times and j not in self.flying and near<(c[0]-s+self.L/2)%self.L-self.L/2<far and abs(c[1]-x)<line and c[2]>12 for j,c in enumerate(self.cars))
   self.wind[i]=min(1.,self.wind[i]+dt/build) if tucked else max(0.,self.wind[i]-dt/fade)
 def collide(self,dt,solo):
  """Racers are solid: they shunt from behind, shoulder each other sideways, wobble and hop. Heavier ones win the push."""
  from math import exp
  for i in range(len(self.cars)):
   self.knock[i]*=exp(-dt*4.2)
   self.wobv[i]+=(-130*self.wob[i]-9*self.wobv[i])*dt;self.wob[i]+=self.wobv[i]*dt
   if self.rise[i]>0 or self.risev[i]>0:
    self.risev[i]-=1500*dt;self.rise[i]+=self.risev[i]*dt
    if self.rise[i]<=0:self.rise[i]=0.;self.risev[i]=-.3*self.risev[i] if self.risev[i]<-110 else 0.
  if solo:return
  n=len(self.cars)
  for q,i in enumerate(self.form):
   for j in self.form[q+1:]:
    if i in self.times or j in self.times or i in self.flying or j in self.flying:continue
    a,b=self.cars[i],self.cars[j];ds=(b[0]-a[0]+self.L/2)%self.L-self.L/2;dx=b[1]-a[1];wide=REACH[i]+REACH[j];deep=LONG-abs(ds);over=wide-abs(dx)
    if deep<=0 or over<=0:continue
    mi,mj=WEIGHT[i],WEIGHT[j];share=mj/(mi+mj)
    if over/wide<deep/LONG: # side by side
     way=1 if dx>=0 else -1
     a[1]=max(-HALF,min(HALF,a[1]-way*over*share));b[1]=max(-HALF,min(HALF,b[1]+way*over*(1-share)))
     left=wide-abs(b[1]-a[1]) # one is against the rail: the other gives way
     if left>1e-6:
      if abs(a[1])>=HALF:b[1]=a[1]+way*wide
      else:a[1]=b[1]-way*wide
     close=(self.side[i]-self.side[j])*way
     if close<=0:continue
     push=1.45*close*mi*mj/(mi+mj);self.knock[i]-=way*push/mi;self.knock[j]+=way*push/mj;power=close;turn=(way,way)
    else: # nose to tail
     back,front=(i,j) if ds>=0 else (j,i);A,B=self.cars[back],self.cars[front];mb,mf=WEIGHT[back],WEIGHT[front]
     A[0]-=deep*mf/(mb+mf);B[0]+=deep*mb/(mb+mf);close=A[2]-B[2]
     if close<=0:continue
     push=1.3*close*mb*mf/(mb+mf);A[2]-=push/mb;B[2]+=push/mf
     off=max(-1,min(1,(B[1]-A[1])/wide));self.knock[front]+=off*close*.45*mb/(mb+mf);self.knock[back]-=off*close*.3*mf/(mb+mf);power=close
     turn=((-off,-off*.5) if back==j else (-off*.5,-off)) if abs(off)>.08 else (.25,-.25)
    if power<1.2 or self.t<self.rest.get((i,j),-1):continue
    self.rest[i,j]=self.t+.4;hit=min(1.,power/14)
    for k,w,m in ((i,turn[0],mi),(j,turn[1],mj)):self.wobv[k]+=w*(90+330*hit)/m;self.risev[k]=max(self.risev[k],(70+190*hit)/m**.5);self.rise[k]=max(self.rise[k],.01)
    self.hits.append((i,j,hit,(a[0]+ds/2)%self.L,(a[1]+b[1])/2))
  for k in range(n):self.knock[k]=max(-9.,min(9.,self.knock[k]))
