import unreal as u, json,math,traceback
from pathlib import Path
from drive import Race,Records
base=Path(__file__).resolve().parent;path=json.loads((base/'route.json').read_text());names='Santa Pip Frost Crumb Cedar Captain'.split();G=u.GameplayStatics
V=u.Vector;R=u.Rotator
records=Records(base/'best.txt')
def pose(r,s,x):
 a,b,z=r.at(s,x);l,m,_=r.at(s-1);h,n,_=r.at(s+1);return V(a*100,-b*100,z*100+5),R(yaw=math.degrees(math.atan2(m-n,h-l)))
def key(n):
 k=u.Key();k.import_text(n);return k
track=None
def music(cue):
 global track
 if cue and not cue.startswith('Motor'):cue=None
 if cue==track:return
 try:
  import winsound as snd
  if cue:snd.PlaySound(str(base/(cue+'.wav')),snd.SND_FILENAME|snd.SND_ASYNC|snd.SND_NODEFAULT|snd.SND_LOOP)
  else:snd.PlaySound(None,0)
 except Exception as exc:u.log_warning(str(exc))
 track=cue
SOLO=True
def grid():
 r=Race(path,names.index('Cedar') if SOLO else 0);r.solo=SOLO
 if SOLO:r.cars[r.pick]=[-4.,0.,0.];r.t=0.
 return r
class Session:
 def __init__(self,w,pc):
  self.pc=pc;self.w=w;self.r=grid();self.menu=not SOLO;self.prev=set();self.cache={}
  actors=G.get_all_actors_of_class(w,u.Actor);self.obj={str(t):a for a in actors for t in a.tags};self.cam=self.obj['Chase'];pc.set_view_target_with_blend(self.cam);pawn=G.get_player_pawn(w,0)
  if pawn:pawn.disable_input(pc);pawn.set_actor_hidden_in_game(True)
 def frame(self,dt):
  pc=self.pc
  def down(n):
   if n not in self.cache:self.cache[n]=key(n)
   return pc.is_input_key_down(self.cache[n])
  self.clock=getattr(self,'clock',0)+dt
  axis=pc.get_input_analog_key_state(key('Gamepad_LeftX'))
  rt=pc.get_input_analog_key_state(key('Gamepad_RightTriggerAxis'))
  buttons={n for n in ['Left','Right','Gamepad_DPad_Left','Gamepad_DPad_Right','Enter','Gamepad_FaceButton_Bottom','R','Gamepad_Special_Right','Gamepad_FaceButton_Right','BackSpace','Gamepad_FaceButton_Top','Y'] if down(n)}
  if axis>.63:buttons.add('Right')
  if axis<-.63:buttons.add('Left')
  if rt>.26 or down('W') or down('Gamepad_RightTrigger'):buttons.add('Enter')
  tap=buttons-self.prev;self.prev=buttons
  SOLO=getattr(self.r,'solo',False)
  def reset(pick,alone):
   race=Race(path,pick);race.solo=alone
   if alone:race.cars[pick]=[-4.,0.,0.];race.t=0.
   self.r=race;self.look=0.
   if hasattr(self,'camYaw'):del self.camYaw
  if tap&{'BackSpace','Gamepad_FaceButton_Right'}:
   self.menu=True;reset(self.r.pick,SOLO);tap=set()
  elif tap&{'R','Gamepad_Special_Right'} or (self.r.done and tap&{'Gamepad_FaceButton_Bottom'}):
   self.menu=False;reset(self.r.pick,SOLO);tap=set()
  if self.menu:
   inc=int(bool(tap&{'Right','Gamepad_DPad_Right'}))-int(bool(tap&{'Left','Gamepad_DPad_Left'}))
   if tap&{'Y','Gamepad_FaceButton_Top'}:SOLO=not SOLO;reset(self.r.pick,SOLO)
   if inc:reset((self.r.pick+inc)%6,SOLO)
   if tap&{'Enter','Gamepad_FaceButton_Bottom'}:self.menu=False
  r=self.r
  if not self.menu and not r.done:
   axis=pc.get_input_analog_key_state(key('Gamepad_LeftX'));turn=(axis if abs(axis)>.14 else 0)+int(down('D'))-int(down('A'))
   r.tick(min(.08,dt),1. if down('W') else rt if rt>.06 else float(down('Gamepad_RightTrigger')),1. if down('S') else max(0.,(pc.get_input_analog_key_state(key('Gamepad_LeftTriggerAxis'))-.06)/.94),-turn,down('SpaceBar') or down('Gamepad_FaceButton_Bottom'),down('LeftShift') or down('Gamepad_FaceButton_Left'))
   if r.pick in r.times and not hasattr(r,'saved'):
    r.saved=True;records.finish(r.times[r.pick])
  speed=r.cars[r.pick][2]
  gear=getattr(self,'gear',0)
  if speed>gear*7+5 or speed<gear*7-4:gear=min(5,int((speed+3)/7))
  self.gear=gear
  music(None if self.menu or speed<.5 or r.done else 'MotorAir' if getattr(r,'puff',0)>0 else 'Motor'+str(gear))
  for i,(s,x,v) in enumerate(r.cars):
   if SOLO and i!=r.pick:continue
   loc,ang=pose(r,s,x)
   if i==r.pick:
    yaw=math.degrees(getattr(r,'heading',0));ang=R(yaw=ang.yaw-yaw,roll=getattr(r,'yawrate',0)*2.1);loc=loc+V(0,0,getattr(r,'hop',0))
   self.obj[names[i]].set_actor_location_and_rotation(loc,ang,False,True)
  s,x,v=r.cars[r.pick];p,y=pose(r,s,x);a=math.radians(y.yaw);f=V(math.cos(a),math.sin(a),0);side=V(-math.sin(a),math.cos(a),0);eye=p-f*(610+v*1.6)+V(0,0,405);rot=R(yaw=y.yaw,pitch=-13)
  if not self.menu:
   rx=pc.get_input_analog_key_state(key('Gamepad_RightX'))
   look=math.copysign(max(0,min(1,(abs(rx)-.14)/.86)),rx)*90
   self.look=getattr(self,'look',0)+(look-getattr(self,'look',0))*(1-math.exp(-6.5*dt))
   if abs(self.look)<.15 and not look:self.look=0
   heading=y.yaw-math.degrees(getattr(r,'heading',0)-getattr(r,'slip',0)*.64)
   last=getattr(self,'camYaw',heading);self.camYaw=last+((heading-last+180)%360-180)*(1-math.exp(-10*dt))
   az=self.camYaw+self.look;f=V(math.cos(math.radians(az)),math.sin(math.radians(az)),0);eye=p-f*(610+v*1.6)+V(0,0,405);rot=R(yaw=az,pitch=-13)
  if self.menu:
   eye=p+f*585+side*310+V(0,0,288);rot=R(yaw=y.yaw-152.2,pitch=-12);f=V(math.cos(math.radians(rot.yaw)),math.sin(math.radians(rot.yaw)),0)
   for i,n in enumerate(names):self.obj[n].set_actor_hidden_in_game(i!=r.pick)
  else:
   for i,n in enumerate(names):self.obj[n].set_actor_hidden_in_game(SOLO and i!=r.pick)
  if 'Podium0' in self.obj:
   for j in range(3):self.obj['Podium'+str(j)].set_actor_hidden_in_game(SOLO or not r.done)
   if r.done and not SOLO:
    p,y=pose(r,r.d[890],0);f=V(math.cos(math.radians(y.yaw)),math.sin(math.radians(y.yaw)),0);side=V(-f.y,f.x,0);p=p+V(0,0,1100);eye=p-f*1510+V(0,0,610);rot=R(yaw=y.yaw,pitch=-11)
    for j,idx in enumerate(r.order):
     a=self.obj[names[idx]];a.set_actor_hidden_in_game(False);h=[255,165,95][j] if j<3 else 0;loc=p+side*[0,-430,430,-820,820,0][j]+f*([0,0,0,100,100,-590][j]);angle=y.yaw+180
     if j<3:
      stand=self.obj['Podium'+str(j)];stand.set_actor_scale3d(V(4,4,h/100));stand.set_actor_location_and_rotation(loc+V(0,0,h/2),R(yaw=y.yaw),False,True)
     else:angle=y.yaw+[ -76,76,0][j-3];h=abs(math.sin(self.clock*5+j))*32
     a.set_actor_location_and_rotation(loc+V(0,0,h),R(yaw=angle),False,True)
  if 'Flurry0' in self.obj:
   across=V(-f.y,f.x,0)
   for j in range(48):
    pos=eye+f*(370+(j*547)%1900)+across*((j*719)%2200-1100+60*math.sin(self.clock+j))+V(0,0,(j*373-self.clock*(110+j))%1270-680)
    self.obj['Flurry'+str(j)].set_actor_location(pos,False,True)
  self.cam.set_actor_location_and_rotation(eye,rot,False,True)
  top=f'{names[r.pick]}    LAP {max(1,min(3,1+int(s/r.L)))}/3    P{r.place}    {max(0,r.t):.1f}s';bottom='NOS   '+('BOOST' if getattr(r,'boosting',False) else f'{r.charge:.0%}')
  if self.menu:top='WINTER CIRCUIT     /     <  '+names[r.pick].upper()+'  >';bottom=('SOLO' if SOLO else '6 RACERS')+'    Y MODE    A START'
  elif SOLO and r.done:top=names[r.pick].upper()+f'    1ST    {r.times[r.pick]:.1f}s';bottom='A   RESTART      B   CHARACTERS'
  elif SOLO and s<=-4:bottom='RT DRIVE    X DRIFT    A BOOST'
  elif r.done:top='    '.join(str(i+1)+' '+names[n] for i,n in enumerate(r.order[:3]));bottom=f'P{r.place}    A RESTART    B CHARACTERS'
  elif r.order:
   idx=r.pick if r.pick in r.times else r.order[-1];rank=r.order.index(idx)+1
   top=names[idx].upper()+'    /    '+str(rank)+{1:'ST',2:'ND',3:'RD'}.get(rank,'TH')+' PLACE'
   bottom=f'{r.times[idx]:.1f}s    /    {len(r.order)} OF {1 if SOLO else len(names)} FINISHED' 
  elif r.drift:bottom='DRIFT   '+f'{r.drift:.0%}'
  elif r.t<0:bottom=str(math.ceil(-r.t))
  notice=bool(r.order) and (r.pick in r.times or r.t-max(r.times.values())<1.75)
  for j,msg in enumerate([top,bottom]):
   b=self.obj['Board'+str(j)];b.set_actor_hidden_in_game(not self.menu and not r.done and not notice)
   if not self.menu and not r.done and not notice:continue
   b.set_actor_location_and_rotation(eye+f*150+V(0,0,12 if j==0 else -78),R(yaw=rot.yaw+180,pitch=-rot.pitch),False,True);b.get_component_by_class(u.TextRenderComponent).set_text(msg)
session=None
def tick(dt):
 global session
 try:
  w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
  if not w or G.get_current_level_name(w) not in ('Festival','NeonMile','AuroraRun'):music(None);session=None;return
  pc=G.get_player_controller(w,0)
  if not pc:return
  if not session or session.w!=w:session=Session(w,pc)
  session.frame(dt)
 except Exception:
  music(None);u.log_error(traceback.format_exc());u.unregister_slate_post_tick_callback(handle)
if '-run=pythonscript' not in u.SystemLibrary.get_command_line().lower():handle=u.register_slate_post_tick_callback(tick)