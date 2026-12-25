"""Everything that moves or makes noise around the race: trains, boats, dolphins, the rink party, the sleigh, engines and songs.
Pieces come from the small level /Game/Spirit/Wide/Movers, streamed in when play starts, so the saved map is never touched."""
import unreal as u,json,math,random
from pathlib import Path
V=u.Vector;R=u.Rotator;G=u.GameplayStatics;ROOT='/Game/Spirit/Wide/';BPM=128
KIND=dict(Santa='ATV',Captain='ATV',Pip='Bike',Cedar='Bike',Frost='Kart',Crumb='Kart')
registry=u.AssetRegistryHelpers.get_asset_registry()
# The usual "does this asset exist" call always says no while the game is playing, so ask the registry.
def exists(p):return registry.get_asset_by_object_path(p+'.'+p.split('/')[-1]).is_valid()
def folder(p):return {str(a.asset_name):str(a.package_name) for a in registry.get_assets_by_path(p)}
def sea(x,y,t):
 """Height of the water in metres at a map position (Unreal axes). Matches the first waves in M_Water."""
 return sum(math.sin(x*a+y*b+t*w)*h for a,b,h,w in ((.115,.043,.17,.9),(-.071,.152,.12,1.15),(.21,-.17,.07,1.6)))
class Movers:
 def __init__(self,world):
  self.w=world;self.t=0.;self.items=[];self.puffs=[];self.fly=None;self.sleigh=None;self.beams=[]
  data=json.loads((Path(__file__).resolve().parent/'movers.json').read_text());self.loop=[(x,-y) for x,y in data['loop']];d=[0.]
  for a,b in zip(self.loop,self.loop[1:]+self.loop[:1]):d.append(d[-1]+math.dist(a,b))
  self.d=d;self.data=data['items'];self.stage=None;self.trail=[];self.gifts=[];self.shards=[];self.next=0;self.tries=0;self.panel=None;self.names=[];self.level=None
  if exists(ROOT+'Movers'):self.level=u.LevelStreamingDynamic.load_level_instance(world,ROOT+'Movers',V(),R())
  else:u.log_warning('Holiday world: the Movers level is missing, run MapImport.py')
 def bind(self):
  """Pick up the pieces once their level has streamed in."""
  got={str(t)[3:]:a for a in G.get_all_actors_with_tag(self.w,'Holiday') for t in a.tags if str(t).startswith('HW_')}
  if not got:return False
  self.panel=got.pop('SpeedPanel',None);self.names=[got.pop('Name%d'%k) for k in range(3) if 'Name%d'%k in got]
  for i in self.data:
   if i['name'] in got:x,y,z=i['pivot'];self.items.append((i['kind'],got[i['name']],i,(x,-y,z)))
  parent=u.load_asset(ROOT+'Materials/M_Smoke')
  for t,lead in (('express','Express0'),('steam','Steam0')):
   pool=[]
   while 'Puff_%s%d'%(t,len(pool)) in got:
    a=got['Puff_%s%d'%(t,len(pool))];c=a.static_mesh_component;pool.append([a,c.create_dynamic_material_instance(0,parent) if parent else None,9.,V(),V()])
   self.puffs.append(dict(train=t,lead=got[lead],pool=pool,wait=0.,turn=0))
  self.gifts=[got['Gift%d'%k] for k in range(3) if 'Gift%d'%k in got];self.shards=[[got['Shard%02d'%k],9.,V(),V(),V(),1.] for k in range(36) if 'Shard%02d'%k in got];self.beams=[got['Beam%d'%k] for k in range(4)];self.trail=[got['Trail%d'%k] for k in range(14)];self.sleigh=got['Sleigh'];self.sleigh.set_actor_hidden_in_game(True)
  dj=[p for k,a,i,p in self.items if k=='beat'];self.stage=(sum(p[0] for p in dj)/len(dj),sum(p[1] for p in dj)/len(dj),1.) if dj else None
  u.log('Holiday world: %d moving pieces ready, stage %s'%(len(self.items),self.stage));return True
 def rail(self,s):
  s%=self.d[-1];lo,hi=0,len(self.loop)
  while hi-lo>1:
   m=(lo+hi)//2
   if self.d[m]<=s:lo=m
   else:hi=m
  a=self.loop[lo];b=self.loop[(lo+1)%len(self.loop)];f=(s-self.d[lo])/max(.001,self.d[lo+1]-self.d[lo]);return a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f
 def launch(self,s):
  """Santa's sleigh sweeps over the track ahead of the player."""
  if self.sleigh and not self.fly:self.fly=[s,0.];self.sleigh.set_actor_hidden_in_game(False);return True
 def tick(self,dt,eye,race):
  if not self.items:
   self.tries+=1
   if self.tries%5 or not self.bind():return
  t=self.t=self.t+dt;beat=t*BPM/60;ex,ey=eye.x/100,eye.y/100
  for kind,a,i,(x,y,z) in self.items:
   if kind=='express':
    cx,cy=i['centre'];g=i['phase']+t*8.5/i['radius'];p=(cx+i['radius']*math.cos(g),-(cy+i['radius']*math.sin(g)));a.set_actor_location_and_rotation(V(p[0]*100,p[1]*100,z*100+1.2*math.sin(t*17+i['phase']*3)),R(yaw=-math.degrees(g)-90),False,True)
   elif kind=='steam':
    s=t*9.5-i['offset']+self.d[-1];p,f,b=self.rail(s),self.rail(s+3.4),self.rail(s-3.4);a.set_actor_location_and_rotation(V(p[0]*100,p[1]*100,z*100+1.5*math.sin(t*15+i['offset'])),R(yaw=math.degrees(math.atan2(f[1]-b[1],f[0]-b[0]))),False,True)
   elif kind=='boat':
    h=sea(x,y,t);a.set_actor_location_and_rotation(V(x*100,y*100,z*100+h*100),R(roll=(sea(x+2,y,t)-sea(x-2,y,t))*15,pitch=(sea(x,y+4,t)-sea(x,y-4,t))*9,yaw=1.5*math.sin(t*.3+x)),False,True)
   elif kind=='dolphin':
    q=((t+i['phase']*2.1)%6.3)/2.1
    if q<1:h=-3.4+10.5*q*(1-q)*1.35;a.set_actor_location_and_rotation(V((x-6+13*q)*100,y*100,z*100+h*100),R(pitch=48*(1-2*q)-20),False,True)
    else:a.set_actor_location(V(x*100,y*100,-3000),False,True)
   elif (x-ex)**2+(y-ey)**2<48000:
    if kind=='beat':k=(i['beat']*7)%13;a.set_actor_scale3d(V(1,1,.35+1.5*abs(math.sin(math.pi*beat*(1 if k%3 else .5)+k))**2))
    elif kind=='dance':
     b=beat+i['beat']*.25*(i['style']=='Hound');hop=abs(math.sin(math.pi*b));sw=math.sin(math.pi*b)
     if i['style']=='Bear':a.set_actor_location_and_rotation(V(x*100,y*100,z*100+hop*9),R(roll=sw*11,yaw=sw*10),False,True)
     elif i['style']=='Snowman':a.set_actor_location_and_rotation(V(x*100,y*100+sw*16,z*100+hop*20),R(yaw=sw*24),False,True);a.set_actor_scale3d(V(1+.05*(1-hop),1+.05*(1-hop),.93+.1*hop))
     else:a.set_actor_location_and_rotation(V(x*100,y*100,z*100+hop*26),R(yaw=360*max(0,(b/4)%1-.75)*4),False,True)
  for s in self.puffs:self.smoke(s,dt)
  dt=min(dt,.05) # a stutter must not skip the pieces flying apart
  for q in self.shards:
   if q[1]>1.25:continue
   q[1]+=dt;a,age,p,v,spin,size=q
   if q[1]>1.25:a.set_actor_location(V(0,0,-9000),False,True);continue
   v.z-=1050*dt;p=q[2]=p+v*dt
   if p.z<12:p.z=12;v.z=abs(v.z)*.45;v.x*=.8;v.y*=.8
   k=size*min(1,(1.25-age)*2.4);a.set_actor_location_and_rotation(p,R(roll=spin.x*age,pitch=spin.y*age,yaw=spin.z*age),False,True);a.set_actor_scale3d(V(k,k,k))
  if self.stage:
   x,y,z=self.stage;near=(x-ex)**2+(y-ey)**2<60000
   for k,a in enumerate(self.beams):
    if not near:a.set_actor_hidden_in_game(True);continue
    a.set_actor_hidden_in_game(False);yaw=k*90+t*46*(1 if k%2 else -1);tip=26+15*math.sin(beat*math.pi/4+k);r=R(pitch=0,yaw=yaw,roll=0);c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw));L=17.;st,ct=math.sin(math.radians(tip)),math.cos(math.radians(tip))
    a.set_actor_location_and_rotation(V((x-2+c*st*L)*100,(y+s*st*L)*100,(z+5.2+ct*L)*100),R(pitch=-tip,yaw=yaw),False,True);a.set_actor_scale3d(V(.07,.07,L*2))
  if self.fly:
   self.fly[1]+=dt;q=self.fly[1]/8.
   if q>=1:
    self.fly=None;self.sleigh.set_actor_hidden_in_game(True)
    for a in self.trail:a.set_actor_location(V(0,0,-9000),False,True)
   else:
    s=race.cars[race.pick][0]-28+q*150+170*max(0,q-.6)**1.5;at=lambda s:race.at(s,5*math.sin(s*.02));p,f,b=at(s),at(s+9),at(s-9);h=8.6+6*max(0,1-q/.22)+.8*math.sin(t*2.6)+70*max(0,q-.6)**2
    a=math.degrees(math.atan2(b[1]-f[1],f[0]-b[0]));self.sleigh.set_actor_location_and_rotation(V(p[0]*100,-p[1]*100,h*100),R(yaw=a,pitch=4+3*math.cos(t*2.6),roll=5*math.sin(t*1.7)),False,True);self.sleigh.set_actor_scale3d(V(1.25,1.25,1.25))
    for k,m in enumerate(self.trail):
     g=k+1;c=at(s-4-g*2.7);w=.15+.17*abs(math.sin(t*9+k*1.9))*(1-k/16);m.set_actor_location(V(c[0]*100+60*math.sin(k*2.1+t*3),-c[1]*100+60*math.cos(k*1.7+t*2),(h+.8-g*.22)*100),False,True);m.set_actor_scale3d(V(w,w,w))
 def smoke(self,s,dt):
  """Chuffs from the funnel. Each puff stays where it was let out, swells, drifts up and fades."""
  big=s['train']=='steam';life=3.4 if big else 2.4;s['wait']-=dt
  if s['wait']<=0 and s['pool']:
   s['wait']=life/len(s['pool']);lead=s['lead'];f=lead.get_actor_forward_vector();n,h=(3.4,7.0) if big else (2.7,3.9);q=s['pool'][s['turn']%len(s['pool'])];s['turn']+=1
   q[2]=0.;q[3]=lead.get_actor_location()+f*(n*100)+V(random.uniform(-15,15),random.uniform(-15,15),h*100);q[4]=f*(330 if big else 260)+V(random.uniform(-45,45),random.uniform(-45,45),random.uniform(330,430))
  for q in s['pool']:
   if q[2]>life:continue
   q[2]+=dt;a,m,age,p,v=q;t=age/life
   if t>=1:a.set_actor_location(V(0,0,-9000),False,True);q[2]=9.;continue
   k=1-1.1*dt;q[4]=v=V(v.x*k,v.y*k,v.z*(1-.55*dt));q[3]=p=p+v*dt;w=(.75+2.9*t**.7)*(1. if big else .62);a.set_actor_location(p,False,True);a.set_actor_scale3d(V(w,w,w*.88))
   if m:m.set_scalar_parameter_value('Fade',.92*min(1,t*14)*(1-t)**1.2)
 def burst(self,p,push):
  """A present breaks into spinning pieces that fly along with whoever hit it."""
  for i in range(min(18,len(self.shards))):
   q=self.shards[(self.next+i)%len(self.shards)];g=random.uniform(0,math.tau);h=random.uniform(-.35,1.);o=V(math.cos(g)*math.sqrt(1-h*h),math.sin(g)*math.sqrt(1-h*h),h);q[1:]=[0.,p+o*random.uniform(20,65),push+o*random.uniform(260,640)+V(0,0,240),V(*(random.uniform(-720,720) for _ in range(3))),random.uniform(.38,.85)]
  self.next+=18
class Sound:
 """Engines, drift, trains, the rink and the playlist, all through Unreal so they mix together."""
 LEVEL=dict(ATV=.50,Bike=.44,Kart=.42)
 def __init__(self,world):
  self.w=world;self.last={};self.on={};self.muted=False;self.song=None;self.duck=0.;self.choo=4.;self.pitch=1.
  self.clips=folder(ROOT+'Sound')
  self.songs=sorted(folder(ROOT+'Songs').values())
  self.cache={};self.queue=[];self.ready=bool(self.clips)
  u.log('Holiday sound: %d clips, %d songs'%(len(self.clips),len(self.songs)))
 def clip(self,n):
  if n not in self.cache:self.cache[n]=u.load_asset(self.clips[n]) if n in self.clips else None
  return self.cache[n]
 def play(self,n,volume=.7,pitch=1.):
  s=self.clip(n)
  if s:G.play_sound2d(self.w,s,volume,pitch)
 def hold(self,slot,n,volume,pitch=1.):
  """Keep a loop running at this volume; nothing audible means it is stopped."""
  c=self.on.get(slot)
  if c and (c[0]!=n or volume<=.004):c[1].stop();self.on.pop(slot);c=None
  if volume<=.004 or not self.clip(n):return
  if not c:
   a=G.spawn_sound2d(self.w,self.clip(n),1.,1.,0.,None,False,False)
   if not a:return
   c=self.on[slot]=(n,a)
  c[1].set_volume_multiplier(volume);c[1].set_pitch_multiplier(max(.3,min(3.,pitch)))
 def line_up(self):
  """Pick and load the first song early; it then fades in."""
  if self.songs and not self.queue:self.queue=self.songs[:];random.shuffle(self.queue)
  if self.queue:self.soon=u.load_asset(self.queue[0]);self.last['music']=0.
 def next_song(self):
  if self.song:self.song.stop();self.song=None
  if not self.songs:return
  if not self.queue:
   self.queue=self.songs[:];random.shuffle(self.queue)
   if len(self.queue)>1 and self.queue[0]==getattr(self,'playing',None):self.queue.append(self.queue.pop(0))
  self.playing=self.queue.pop(0);s=u.load_asset(self.playing)
  if s:self.song=G.spawn_sound2d(self.w,s,1.,1.,0.,None,False,False);self.started=0.;self.length=s.get_editor_property('duration') if hasattr(s,'duration') else 0
 def tick(self,dt,session,movers,events,gas):
  r=session.r;race=not session.menu and not r.done;s,x,v=r.cars[r.pick];v=abs(v);L=self.last;kind=KIND[session.names[r.pick]];loud=0. if self.muted else 1.
  # Songs, one after another, shuffled; quieter while racing so the engines read.
  self.started=getattr(self,'started',0.)+dt
  if self.songs and (not self.song or (self.started>2 and not self.song.is_playing())):self.next_song()
  self.duck=max(0.,self.duck-dt)
  if self.song:
   want=loud*(.78 if session.menu or r.done else .54)*(.6 if self.duck>0 else 1);L['music']=L.get('music',want)+(want-L.get('music',want))*min(1,dt*4);self.song.set_volume_multiplier(max(.001,L['music']))
  # Engine: revs climb through each gear and drop on the change.
  g=getattr(session,'gear',0);frac=max(0,min(1,(v-g*7+2)/9));want=.72+.42*frac+.07*g+.10*gas+(.10 if getattr(r,'boosting',False) or r.mini>0 else 0)
  if race and (r.t<0 or v<1):want=.68+.55*gas
  self.pitch+=(want-self.pitch)*(1-math.exp(-dt*(11 if want<self.pitch else 7)));self.hold('engine','Engine'+kind,self.LEVEL[kind]*(.55+.45*max(gas,min(1,v/30))) if race and r.pick not in r.times else 0,self.pitch*(1.06 if kind=='Kart' else 1.))
  skid=min(1,getattr(r,'drift',0)*4) if race and r.level+getattr(r,'drift',0)>0 else 0;self.hold('drift','DriftLoop',.30*skid,.92+.08*r.level)
  # World sounds fade with distance from the camera.
  eye=session.cam.get_actor_location();near=lambda p,reach:max(0.,1-math.dist((eye.x,eye.y),(p.x,p.y))/(reach*100))**1.6;trains=[a for k,a,i,p in movers.items if i['name'] in ('Express0','Steam0')] if movers else [];close=max([near(a.get_actor_location(),130) for a in trains],default=0.);self.hold('chuff','Chuff',.55*close,1.12)
  self.choo-=dt
  if close>.12 and self.choo<=0 and not session.menu:self.play('ChooChoo',.25+.6*close);self.choo=17.;self.duck=2.6
  if movers and movers.stage:self.hold('rave','RaveLoop',.55*near(V(movers.stage[0]*100,movers.stage[1]*100,0),85))
  # One-off sounds.
  for e in events:self.play(*dict(pickup=('Pickup',.8),win=('Spark2',.7),block=('Bump',.6),crash=('Bump',1.),spin=('Spin',.8),boost=('Boost',.75),hook=('Boost',.45)).get(e,('Beep',0.)))
  now=dict(level=r.level,mini=r.mini>0,nos=getattr(r,'boosting',False),wall=getattr(r,'wall',False),count=math.ceil(-r.t) if r.t<0 else 0,done=r.pick in r.times)
  if race or now['done']:
   if now['level']>L.get('level',0):self.play('Spark%d'%now['level'],.55)
   if (now['mini'] and not L.get('mini')) or (now['nos'] and not L.get('nos')):self.play('Boost',.7)
   if now['wall'] and not L.get('wall') and v>9 and session.clock-L.get('bump',-9)>.7:self.play('Bump',.6);L['bump']=session.clock
   if now['count']!=L.get('count',0) and L.get('race') is r:self.play('Go' if now['count']==0 else 'Beep',.75)
   if now['done'] and not L.get('done') and L.get('race') is r:self.play('Finish',.8);self.duck=2.5
  L.update(now);L['race']=r
 def stop(self):
  for _,a in self.on.values():a.stop()
  if self.song:self.song.stop()
  self.on={};self.song=None
