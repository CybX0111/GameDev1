import unreal as u, json,math,traceback
from pathlib import Path
import drive
import holiday_world
import intro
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
SOLO=False # start with all six racers; Y on the menu switches to solo
def grid():
 r=Race(path,names.index('Cedar'));r.solo=SOLO
 if SOLO:r.cars[r.pick]=[-4.,0.,0.];r.t=0.
 return r
SPARK=['Ice','Amber','Rose']
def surface(n):return u.load_asset('/Game/Spirit/Materials/M_W_'+n)
WIDE='/Game/Spirit/Wide/'
def upgrade(actors):
 """Swap in the widened track, open arcade, fluffy Santa and polished wheels. The saved map stays as it was."""
 track=0;grid=[]
 for a in actors:
  if any(str(t).startswith('Grid_') for t in a.tags):grid.append(a)
  c=a.get_component_by_class(u.StaticMeshComponent);mesh=c.static_mesh if c else None
  if not mesh or not mesh.get_path_name().startswith('/Game/Spirit/'):continue
  # Newest first: the laid-out map and mitten karts, then the first widened set.
  name=mesh.get_name();new=next((q for q in (WIDE+f+name for f in ('Map/','Karts/','Meshes/')) if holiday_world.exists(q)),None)
  if new:
   c.set_mobility(u.ComponentMobility.MOVABLE);fresh=u.load_asset(new)
   if c.set_static_mesh(fresh):
    track+=name in ('world','Noel','Lagoon','Neon')
    for i in range(c.get_num_materials()):c.set_material(i,fresh.get_material(i))
   else:u.log_warning('Could not swap '+name)
  elif name in names:
   for i in range(c.get_num_materials()):
    m=c.get_material(i);shiny=WIDE+'Materials/'+m.get_name() if m else ''
    if m and holiday_world.exists(shiny):c.set_material(i,u.load_asset(shiny))
 if track>=4:
  drive.HALF=5.7
  if grid:
   mid=V()
   for a in grid:mid=mid+a.get_actor_location()*(1/len(grid))
   for a in grid:
    q=a.get_actor_location();k=a.get_actor_scale3d();a.set_actor_location(V(mid.x+(q.x-mid.x)*1.25,mid.y+(q.y-mid.y)*1.25,q.z),False,True);a.set_actor_scale3d(V(k.x*1.25,k.y*1.25,k.z))
 else:drive.HALF=4.2;u.log_warning('Wide track not fully loaded: %d of 4 meshes'%track)
 u.log('Track upgrade: %d of 4 meshes, road half width %.1f m'%(track,drive.HALF))
import random
class Presents:
 labels=('FROST','SNOW','HOOK','NORTH STAR')
 def __init__(self,r):
  self.r=r;self.item=self.ammo=0;self.got=self.spent=-9.;self.shots=[];self.block=False
  self.boxes=[[r.L*(.065+i/3),(-1,0,1)[i]*1.35,0] for i in range(3)]
  self.spin={};self.pull={};self.grace={};self.nos={};self.sound=[]
 def gap(self,a,b):return (a-b+self.r.L/2)%self.r.L-self.r.L/2
 def step(self,dt,fire,hold):
  r=self.r;me=r.pick;s,x,v=r.cars[me];now=r.t
  if now<0 or me in r.times:return
  active=[i for i in r.form if i not in r.times and (not r.solo or i==me)]
  for b in self.boxes:
   if now<b[2]:continue
   for i in sorted(active,key=lambda i:(i!=me,-r.cars[i][0])):
    a,y,_=r.cars[i]
    if abs(self.gap(a,b[0]))>1.55 or abs(y-b[1])>2.3:continue
    if i==me:
     # One at a time: a present still breaks if you are holding one, but you keep the one you have.
     if self.ammo:self.sound.append('block')
     else:self.item=random.randrange(4);self.ammo=1;self.got=now;self.sound+=['pickup','win']
    else:self.throw(i,random.randrange(4))
    b[2]=now+4;break
  self.block=hold and self.item==0 and self.ammo>0
  if fire and self.ammo and not self.block and self.throw(me,self.item):self.ammo-=1;self.got=-9.;self.spent=now
  for i,end in list(self.nos.items()):
   if now>=end or i not in active:del self.nos[i];continue
   c=r.cars[i]
   if c[2]>=0:c[2]=min(43,c[2]+dt*45)
  for shot in self.shots[:]:
   k,owner,a,y,life,target=shot;life-=dt
   if k==0:a+=min(45*dt,max(0,(6.4-life)*45)) if life>6 else 0
   if k==1:a+=55*dt
   if k==2 and target is None:a+=40*dt
   elif k==2:
    if target not in active:self.shots.remove(shot);continue
    z,w,_=r.cars[target];a+=max(-54*dt,min(54*dt,z-a));y+=max(-14*dt,min(14*dt,w-y))
   shot[2:5]=a,y,life;spent=life<=0
   for i in sorted(active,key=lambda i:abs(self.gap(r.cars[i][0],a))):
    if i==owner or now<self.grace.get(i,0) or k==2 and target!=i:continue
    z,w,_=r.cars[i];d=abs(self.gap(z,a));l=abs(y-w)
    if d>1.9 or l>(3.2 if k==0 else 1.55):continue
    spent=True
    if i==me and self.block and k in (1,2):
     self.ammo-=1;self.spent=now;self.block=self.ammo>0;self.sound.append('block');break
    self.grace[i]=now+1.35
    if k==2:self.pull[i]=(owner,now+.72)
    else:
     self.spin[i]=now+.78;r.cars[i][2]*=.48;self.sound.append('spin')
     if k!=1:r.cars[i][1]=max(-drive.HALF,min(drive.HALF,w+(3 if w>=y else -3)))
    break
   if spent:self.shots.remove(shot)
  for i,(owner,end) in list(self.pull.items()):
   if i not in active:del self.pull[i];continue
   a,y,_=r.cars[owner];c=r.cars[i];c[0]+=(a-4.6-c[0])*min(1,dt/max(dt,end-now));c[1]+=(y-c[1])*min(1,dt*6)
   if now>=end:del self.pull[i]
  r.flying=set(self.pull)
 def label(self,now):
  """Top left: a surprise when a present opens, what is left until it is used up, then nothing. Also says if it is news."""
  name=self.labels[self.item]
  if self.block:return 'FROST GUARD',False
  if self.ammo:return (f'YOU GOT  {name}!',True) if 0<=now-self.got<1.6 else (name,False)
  return (f'{name}!',False) if 0<=now-self.spent<.9 else ('',False)
 def throw(self,owner,k):
  r=self.r;a,y,_=r.cars[owner];target=None
  if k==3:
   self.nos[owner]=max(r.t,self.nos.get(owner,0))+2.2;self.sound.append("boost");return True
  if k==2:
   targets=[(z-a,i) for i,(z,_,_) in enumerate(r.cars) if i!=owner and i not in r.times and 0<z-a<65 and not r.solo]
   if not targets:
    self.shots.append([2,owner,a+1.5,y,1.5,None]);return True # nobody ahead: it flies off, but it is used up
   target=min(targets)[1];self.sound.append('hook')
  self.shots.append([k,owner,a+1.5,y,(6.4,2.,4.,1.45)[k],target]);return True

# The names players see. The short names in the code stay, because the map and sounds use them.
SHOWN=dict(Santa='Santa',Pip='Elf',Frost='Frosty',Crumb='Gingy',Cedar='Rudolph',Captain='Nutcracker')
TALL=dict(Santa=365,Pip=365,Frost=360,Crumb=325,Cedar=390,Captain=360) # how high each name floats, cm
class HolidayDisplay:
 # Reuse the level's movable snow meshes; never create persistent level actors.
 def __init__(self,session):
  self.obj=session.obj;self.used=0;self.state={};self.mat={};self.shapes={}
  self.lit={};self.board=None # The speed panel arrives with the Movers level; until then its text shares the lap panel.
 def part(self,p,rot,size,color,form='Sphere'):
  if self.used>=36:return
  a=self.obj['Flurry'+str(self.used)];self.used+=1
  if form not in self.shapes:self.shapes[form]=u.load_asset('/Engine/BasicShapes/'+form)
  if color not in self.mat:self.mat[color]=surface(color)
  if self.state.get(a)!=(form,color):
   c=a.static_mesh_component;c.set_static_mesh(self.shapes[form]);c.set_material(0,self.mat[color]);a.set_actor_enable_collision(False);self.state[a]=(form,color)
  a.set_actor_hidden_in_game(False);a.set_actor_scale3d(V(*size));a.set_actor_location_and_rotation(p,rot,False,True)
 def presents(self,session,visible):
  """Blue presents with a red bow: they hover up and down, shatter when someone hits them, then pop back."""
  live=session.movers.gifts if session.movers else []
  if not live:return
  game=session.gifts;r=game.r;now=r.t;me=r.cars[r.pick][0]
  if getattr(self,'race',None) is not r:self.race=r;self.cools=[b[2] for b in game.boxes]
  for j,(b,a) in enumerate(zip(game.boxes,live)):
   s,x,cool=b;near=-15<game.gap(s,me)<160
   p,ang=pose(r,s,x);p=p+V(0,0,132+26*math.sin(session.clock*2.6+j*2))
   if cool!=self.cools[j]:
    self.cools[j]=cool
    if near and visible:
     i=min((i for i in range(len(r.cars)) if not r.solo or i==r.pick),key=lambda i:abs(game.gap(r.cars[i][0],s)));yaw=math.radians(ang.yaw);v=r.cars[i][2]*82;session.movers.burst(p,V(math.cos(yaw)*v,math.sin(yaw)*v,0))
   show=visible and near and now>=cool;a.set_actor_hidden_in_game(not show)
   if show:k=min(1,(now-cool)/.3) if cool else 1.;k*=1+.35*math.sin(math.pi*k)*(k<1);a.set_actor_location_and_rotation(p,R(yaw=session.clock*48+j*40),False,True);a.set_actor_scale3d(V(k,k,k))
 def draw(self,session,eye,rot,pad):
  game=session.gifts;r=game.r;self.used=0;now=r.t;cam=session.cam
  visible=not session.menu and not r.done and r.pick not in r.times
  self.presents(session,visible)
  if not self.board and session.movers:self.board=session.movers.panel
  if self.board:self.board.set_actor_hidden_in_game(not visible)
  if visible:
   s,x,v=r.cars[r.pick];clock=session.clock
   live=session.movers.gifts if session.movers else []
   for j,(a,y,cool) in enumerate(game.boxes):
    if live:break
    if now<cool or not -10<game.gap(a,s)<150:continue
    p,ang=pose(r,a,y);phase=clock*2+j;turn=R(yaw=phase*42);p+=V(28*math.cos(phase),28*math.sin(phase),116+22*math.sin(phase*1.6))
    wrap,ribbon=[('Fir','Champagne'),('Ice','Rose'),('Garnet','Stars'),('Amethyst','Turquoise')][j]
    w,h=[(1.4,1.4),(1.8,1.1),(1.18,1.72)][j]
    for size,color in [((w,w,h),wrap),((w+.07,.21,h+.07),ribbon),((.21,w+.07,h+.07),ribbon)]:self.part(p,turn,size,color,'Cube')
    for d in (-1,1):self.part(p+V(-math.sin(phase*math.pi*42/180),math.cos(phase*math.pi*42/180),0)*(24*d)+V(0,0,50*h+16),R(yaw=turn.yaw,roll=27*d),(.24,.62,.32),ribbon)
    self.part(p+V(0,0,50*h+12),turn,(.34,)*3,'Stars')
   for k,owner,a,y,life,target in game.shots:
    p,ang=pose(r,a,y);p+=V(0,0,95)
    if k==1:self.part(p,ang,(.86,)*3,'Powder')
    elif k==0:
     if life<=6:self.part(p-V(0,0,92),ang,(4.1,6.4,.07),'Ice')
     else:
      self.part(p,ang,(.8,.8,1.65),'Ice','Cone')
      for d in (-1,1):self.part(p-u.MathLibrary.get_forward_vector(ang)*22+u.MathLibrary.get_right_vector(ang)*(11*d),ang,(.11,)*3,'Jet')
    else:
     spin=R(yaw=clock*480);p+=V(0,0,30*math.sin(clock*7))
     for j,(dx,dz) in enumerate([(0,-72),(0,-42),(0,-12),(0,18),(0,48),(18,70),(46,70),(63,48),(63,20)]):self.part(p+u.MathLibrary.get_right_vector(spin)*dx+V(0,0,dz),spin,(.34,)*3,'Garnet' if j%2 else 'Powder')
   kart=self.obj[names[r.pick]];loc=kart.get_actor_location();f=kart.get_actor_forward_vector()
   if r.pick in game.nos:
    for j in range(10):
     angle=math.pi*j/5+clock*2;radius=85 if j%2 else 155
     self.part(loc+V(0,0,160)+kart.get_actor_right_vector()*(math.sin(angle)*radius)+V(0,0,math.cos(angle)*radius),rot,(.26,)*3,['Rose','Turquoise','Champagne','Ice','Amethyst'][(j+int(clock*9))%5])
   for t0,p,hit in session.sparks:
    age=(clock-t0)/.42
    if 0<=age<1:
     for j in range(5+round(5*hit)):
      angle=j*2.4;reach=(60+150*hit)*age**.6*(1+.4*(j%3));self.part(p+V(math.cos(angle)*reach,math.sin(angle)*reach,70+(90+j*13%70)*age-150*age*age),rot,((.10+.12*hit)*(1-age),)*3,'Stars' if j%2 else 'Amber')
   if game.block:self.part(loc-f*178+V(0,0,85),rot,(.8,.8,1.7),'Ice','Cone')
   if r.pick in game.nos or getattr(r,'boosting',False) or getattr(r,'launch',False):
    for d in (-1,1):
     p=loc-f*152+kart.get_actor_right_vector()*(d*44)+V(0,0,37)
     self.part(p,kart.get_actor_rotation(),(1.8+.4*math.sin(49*clock),.42,.47),'Amber');self.part(p+f*29,kart.get_actor_rotation(),(1.24,.45,.49),'Stars')
   wind=r.wind[r.pick]
   if wind>.12:
    # Slipstream: thin streaks of wind rush past the kart.
    for j in range(8):
     go=(clock*2.6+j*.381)%1;a=j*.785+.4;self.part(loc+f*(230-480*go)+kart.get_actor_right_vector()*(math.cos(a)*(125+j%3*22))+V(0,0,95+math.sin(a)*80),kart.get_actor_rotation(),((.5+.9*wind)*math.sin(math.pi*go)+.01,.022,.022),'Ice')
   label,news=game.label(now)
   if -3<=now<.55:label='RED' if now<-2 else 'YELLOW' if now<0 else 'GREEN  GO!'
   if any(z[5]==r.pick for z in game.shots):label+='   HOOK!'
   if session.movers and session.movers.fly and session.movers.fly[1]<4:label='HO HO HO!   FINAL LAP';news=False
   note=getattr(r,'note',(-9,''))
   if not label and 0<=now-note[0]<2.4:label=note[1]
   if not label and wind>=1:label='SLIPSTREAM!'
   if getattr(r,'lost',0)>.7:label='WRONG WAY!';news=False
   meter=min(10,round(1+5*pad[0]+4*abs(v)/40));rpm='|'*meter+'.'*(10-meter)
   left=f'P{r.place}   LAP {min(3,max(1,1+int(s/r.L)))}/3';right=f'{abs(v)*3.6:.0f} km/h   RPM [{rpm}]  D{r.level}'
   if not self.board:left+='   '+right
   fw=cam.get_actor_forward_vector();rt=cam.get_actor_right_vector();up=cam.get_actor_up_vector();width,height=session.pc.get_viewport_size();span=140*math.tan(math.radians(session.lens.field_of_view/2));h=span*height/max(1,width)
   for b,msg,u0,v0 in [(self.obj['Board0'],label,-.64,.78),(self.obj['Board1'],left,-.61 if self.board else 0,-.78),(self.board,right,.56,-.78)]:
    if not b:continue
    b.set_actor_hidden_in_game(False);b.set_actor_location_and_rotation(eye+fw*140+rt*(span*u0)+up*(h*v0),R(yaw=rot.yaw+180,pitch=-rot.pitch),False,True)
    text=b.get_component_by_class(u.TextRenderComponent)
    if b not in self.lit:self.lit[b]=text.set_text_material(u.load_asset('/Engine/EngineMaterials/UnlitText')) # readable in shade and coloured light
    text.set_world_size((5 if b==self.board else 6)*span/140*(1+.35*math.exp(-3*(now-game.got))*abs(math.cos(9*(now-game.got))) if news and b==self.obj['Board0'] else 1))
    if b==self.obj['Board0']:text.set_text_render_color(u.Color(r=255,g=205,b=60,a=255) if news else u.Color(r=255,g=255,b=255,a=255))
    text.set_text(msg)
  tags=session.movers.names if session.movers else [];podium=r.done and not session.menu and not r.solo
  for b in tags:b.set_actor_hidden_in_game(not podium)
  if podium:
   # Confetti over the podium.
   fw=cam.get_actor_forward_vector();rt=cam.get_actor_right_vector();t=session.clock
   for j,(i,b) in enumerate(zip(r.order,tags)):
    # Each name floats over its own racer.
    p=self.obj[names[i]].get_actor_location()+V(0,0,TALL[names[i]]);msg=('1ST','2ND','3RD')[j]+'  '+SHOWN[names[i]].upper();text=b.get_component_by_class(u.TextRenderComponent)
    if b not in self.lit:self.lit[b]=text.set_text_material(u.load_asset('/Engine/EngineMaterials/UnlitText'))
    text.set_world_size(46);text.set_text_render_color(u.Color(r=(255,225,255)[j],g=(205,235,165)[j],b=(60,255,95)[j],a=255));text.set_text(msg);b.set_actor_location_and_rotation(p,R(yaw=rot.yaw+180,pitch=-rot.pitch),False,True)
   for j in range(32):
    fall=(j*.377+t*(.16+.05*(j%4)))%1;p=eye+fw*(760+(j*331)%700)+rt*((j*457)%1500-750+45*math.sin(t*2+j))+V(0,0,330-1000*fall)
    self.part(p,R(yaw=t*150+j*40,pitch=t*210+j*70),(.15,.10,.02),['Rose','Turquoise','Champagne','Garnet','Amethyst','Stars'][j%6],'Cube')
  for j in range(self.used,36):self.obj['Flurry'+str(j)].set_actor_hidden_in_game(True)

class Session:
 def __init__(self,w,pc):
  self.pc=pc;self.w=w;self.menu=not SOLO;self.prev=set();self.cache={}
  actors=G.get_all_actors_of_class(w,u.Actor);upgrade(actors);self.r=grid();self.obj={str(t):a for a in actors for t in a.tags};self.cam=self.obj['Chase'];pc.set_view_target_with_blend(self.cam);pawn=G.get_player_pawn(w,0)
  if pawn:pawn.disable_input(pc);pawn.set_actor_hidden_in_game(True)
  # Motion blur smears the whole street at racing speed.
  for c in ('r.MotionBlurQuality 0','r.TSR.History.ScreenPercentage 150','r.Tonemapper.Sharpen 0.5'):u.SystemLibrary.execute_console_command(w,c)
  self.lens=self.cam.get_component_by_class(u.CameraComponent);self.fov=self.lens.field_of_view if self.lens else 90.;self.debt=0.;self.step=1/60;self.shown=-1;self.gifts=Presents(self.r);self.display=HolidayDisplay(self)
  self.names=names;self.sparks=[];self.movers=self.audio=None;self.events=[]
  try:self.movers=holiday_world.Movers(w)
  except Exception:u.log_warning(traceback.format_exc())
  try:
   self.audio=holiday_world.Sound(w)
   if self.audio.ready:music(None)
   else:self.audio=None
  except Exception:u.log_warning(traceback.format_exc());self.audio=None
  self.intro=None
  if self.menu:
   try:self.intro=intro.Intro(self)
   except Exception:u.log_warning(traceback.format_exc())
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
  if self.intro: # the opening video; any button skips it, and does nothing else
   skip=bool(tap) or down('SpaceBar');tap=set()
   try:playing=self.intro.tick(dt,skip,not self.movers or bool(self.movers.items))
   except Exception:u.log_warning(traceback.format_exc());self.intro.close();playing=False
   if not playing:self.intro=None
  SOLO=getattr(self.r,'solo',False)
  def reset(pick,alone):
   race=Race(path,pick);race.solo=alone
   if alone:race.cars[pick]=[-4.,0.,0.];race.t=0.
   self.r=race;self.gifts=Presents(race);self.look=0.
   if hasattr(self,'camYaw'):del self.camYaw
  if 'BackSpace' in tap or (self.r.done and 'Gamepad_FaceButton_Right' in tap):
   self.menu=True;reset(self.r.pick,SOLO);tap=set()
  elif tap&{'R','Gamepad_Special_Right'} or (self.r.done and tap&{'Gamepad_FaceButton_Bottom'}):
   self.menu=False;reset(self.r.pick,SOLO);tap=set()
  if self.menu:
   inc=int(bool(tap&{'Right','Gamepad_DPad_Right'}))-int(bool(tap&{'Left','Gamepad_DPad_Left'}))
   if tap&{'Y','Gamepad_FaceButton_Top'}:SOLO=not SOLO;reset(self.r.pick,SOLO)
   if inc:reset((self.r.pick+inc)%6,SOLO)
   if tap&{'Enter','Gamepad_FaceButton_Bottom'}:self.menu=False
  r=self.r;pad=(0.,)
  if not self.menu and not r.done:
   axis=pc.get_input_analog_key_state(key('Gamepad_LeftX'));turn=(axis if abs(axis)>.14 else 0)+int(down('D'))-int(down('A'))
   # Even out uneven frame times, then run the physics in small equal steps.
   self.debt=min(.1,self.debt+dt);self.step+=(min(.1,dt)-self.step)*.15;go=min(self.debt,self.step+.1*(self.debt-self.step));self.debt-=go;n=max(1,math.ceil(go*120))
   pad=(1. if down('W') else rt if rt>.06 else float(down('Gamepad_RightTrigger')),1. if down('S') or down('Gamepad_FaceButton_Right') else max(0.,(pc.get_input_analog_key_state(key('Gamepad_LeftTriggerAxis'))-.06)/.94) or float(down('Gamepad_LeftTrigger')),-turn,down('SpaceBar') or down('Gamepad_FaceButton_Bottom') or down('Gamepad_LeftShoulder'),down('LeftShift') or down('Gamepad_FaceButton_Left') or down('Gamepad_RightShoulder'))
   fire=bool(tap&{'Gamepad_FaceButton_Bottom'}) or (down('E') and not getattr(self,'eHeld',False))
   self.eHeld=down('E');guard=down('Gamepad_DPad_Down') or down('Q')
   if self.gifts.ammo or r.t>.25:pad=(*pad[:3],down('SpaceBar') or down('Gamepad_LeftShoulder'),pad[4])
   for sub in range(n):
    r.tick(go/n,*pad);self.gifts.step(go/n,fire and sub==0,guard)
   self.events+=self.gifts.sound;self.gifts.sound.clear()
   for i,j,hit,a,b in r.hits:
    self.sparks=self.sparks[-2:]+[(self.clock,pose(r,a,b)[0],hit)]
    if r.pick in (i,j):self.events.append('crash' if hit>.3 else 'block')
   r.hits.clear()
   if r.pick in r.times and not hasattr(r,'saved'):
    r.saved=True;r.best=records.finish(r.times[r.pick])
   # Lap times, and a nudge when driving the wrong way.
   lap=int(max(0,r.cars[r.pick][0])/r.L)
   if lap>getattr(r,'lap',0) and lap<3:r.note=(r.t,f'LAP {lap}   {r.t-getattr(r,"lapped",0):.1f}s');r.lap=lap;r.lapped=r.t
   r.lost=getattr(r,'lost',0)+dt if r.t>0 and r.pick not in r.times and math.cos(getattr(r,'heading',0))<-.3 and r.cars[r.pick][2]>2 else 0
  speed=r.cars[r.pick][2]
  gear=getattr(self,'gear',0)
  if speed>gear*7+5 or speed<gear*7-4:gear=max(0,min(5,int((abs(speed)+3)/7)))
  self.gear=gear
  if not self.audio:music(None if self.menu or abs(speed)<.5 or r.done else 'MotorAir' if getattr(r,'puff',0)>0 else 'Motor'+str(gear))
  for i,(s,x,v) in enumerate(r.cars):
   if SOLO and i!=r.pick:continue
   loc,ang=pose(r,s,x)
   if i==r.pick:
    yaw=math.degrees(getattr(r,'heading',0)+r.lean);ang=R(yaw=ang.yaw-yaw,roll=getattr(r,'yawrate',0)*2.1+r.lean*20);loc=loc+V(0,0,getattr(r,'hop',0))
   remaining=self.gifts.spin.get(i,0)-r.t if i in self.gifts.spin else 0
   if remaining>0:ang.yaw+=360*remaining/.78
   ang.yaw+=r.wob[i];ang.roll+=r.wob[i]*.55;loc.z+=r.rise[i]
   if i in self.gifts.pull:loc.z+=260*math.sin(math.pi*max(0,min(1,(self.gifts.pull[i][1]-r.t)/.72))) # hooked: sail over the others
   self.obj[names[i]].set_actor_location_and_rotation(loc,ang,False,True)
  s,x,v=r.cars[r.pick];p,y=pose(r,s,x);a=math.radians(y.yaw);f=V(math.cos(a),math.sin(a),0);side=V(-math.sin(a),math.cos(a),0);eye=p-f*(610+v*1.6)+V(0,0,405);rot=R(yaw=y.yaw,pitch=-13)
  if not self.menu:
   rx=pc.get_input_analog_key_state(key('Gamepad_RightX'))
   look=math.copysign(max(0,min(1,(abs(rx)-.14)/.86)),rx)*90
   self.look=getattr(self,'look',0)+(look-getattr(self,'look',0))*(1-math.exp(-6.5*dt))
   if abs(self.look)<.15 and not look:self.look=0
   heading=y.yaw-math.degrees(getattr(r,'heading',0)-getattr(r,'slip',0)*.64)
   last=getattr(self,'camYaw',heading);self.camYaw=last+((heading-last+180)%360-180)*(1-math.exp(-10*dt))
   az=self.camYaw+self.look;f=V(math.cos(math.radians(az)),math.sin(math.radians(az)),0);eye=p-f*(660+abs(v)*1.7)+V(0,0,409);rot=R(yaw=az,pitch=-13)
  if self.lens:
   fast=not self.menu and not r.done and (r.mini>0 or getattr(r,'boosting',False));self.kick=getattr(self,'kick',0.);self.kick+=((9. if fast else 0. if self.menu or r.done else 4.*r.wind[r.pick])-self.kick)*(1-math.exp(-5*dt));self.lens.set_field_of_view(self.fov+self.kick+(0 if self.menu else 5*min(1,abs(r.cars[r.pick][2])/38)**2))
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
     a=self.obj[names[idx]];a.set_actor_hidden_in_game(j>2)
     if j>2:continue # only the top three are on show
     h=[255,165,95][j];loc=p+side*[0,-430,430][j];angle=y.yaw+180;stand=self.obj['Podium'+str(j)];stand.set_actor_scale3d(V(4,4,h/100));stand.set_actor_location_and_rotation(loc+V(0,0,h/2),R(yaw=y.yaw),False,True)
     a.set_actor_location_and_rotation(loc+V(0,0,h),R(yaw=angle),False,True)
  if 'Flurry0' in self.obj:
   across=V(-f.y,f.x,0)
   for j in range(36,48):
    pos=eye+f*(370+(j*547)%1900)+across*((j*719)%2200-1100+60*math.sin(self.clock+j))+V(0,0,(j*373-self.clock*(110+j))%1270-680)
    self.obj['Flurry'+str(j)].set_actor_location(pos,False,True)
  if 'Flurry47' in self.obj:
   # The last 12 snowflakes become drift sparks: blue, orange, then pink.
   level=0 if self.menu or r.done else r.level
   if level!=self.shown:
    self.shown=level
    for j in range(36,48):
     a=self.obj['Flurry'+str(j)];a.static_mesh_component.set_material(0,surface(SPARK[level-1] if level else 'Powder'));a.set_actor_scale3d(V(1,1,1)*(.05+.02*level if level else .045))
   if level:
    kart=self.obj[names[r.pick]];kf=kart.get_actor_forward_vector();ks=kart.get_actor_right_vector();kp=kart.get_actor_location()
    for j in range(36,48):
     age=(self.clock*3.4+j*.137)%1;w=1 if j%2 else -1
     self.obj['Flurry'+str(j)].set_actor_location(kp-kf*(85+age*170)+ks*w*(62+age*(35+j*7%50))+V(0,0,12+age*(1-age)*(150+j*31%90)),False,True)
  self.cam.set_actor_location_and_rotation(eye,rot,False,True)
  # Santa flies over once on the last lap, just after the arcade roof opens up.
  if self.movers and not self.menu and not r.done and r.pick not in r.times and r.cars[r.pick][0]>=2*r.L+165 and not hasattr(r,'flown'):
   r.flown=True
   if self.movers.launch(r.cars[r.pick][0]) and self.audio:self.audio.play('SleighBells',.8);self.audio.duck=3.5
  if self.movers:
   try:self.movers.tick(dt,eye,r)
   except Exception:u.log_warning(traceback.format_exc());self.movers=None
  if self.audio and not (self.intro and not self.intro.music()):
   if down('N') or down('Gamepad_DPad_Up'):
    if not getattr(self,'skipHeld',False):self.audio.next_song()
    self.skipHeld=True
   else:self.skipHeld=False
   if down('M') and not getattr(self,'muteHeld',False):self.audio.muted=not self.audio.muted
   self.muteHeld=down('M')
   try:self.audio.tick(dt,self,self.movers,self.events,pad[0])
   except Exception:u.log_warning(traceback.format_exc());self.audio.stop();self.audio=None
  self.events=[]
  top=f'{SHOWN[names[r.pick]]}    LAP {max(1,min(3,1+int(s/r.L)))}/3    P{r.place}    {max(0,r.t):.1f}s';bottom='NOS   '+('BOOST' if getattr(r,'boosting',False) else f'{r.charge:.0%}')
  if self.menu:top='WINTER CIRCUIT     /     <  '+SHOWN[names[r.pick]].upper()+'  >';bottom=('SOLO' if SOLO else '6 RACERS')+'    Y MODE    A START'
  elif SOLO and r.done:top=SHOWN[names[r.pick]].upper()+f'    1ST    {r.times[r.pick]:.1f}s';bottom='A   RESTART      B   CHARACTERS'
  elif SOLO and s<=-4:bottom='RT DRIVE    HOLD X DRIFT    A ITEM'
  elif r.done:top='    '.join(str(i+1)+' '+SHOWN[names[n]] for i,n in enumerate(r.order[:3]));bottom=f'P{r.place}    A RESTART    B CHARACTERS'
  elif r.order:
   fresh=getattr(r,'best',(False,0))[0]
   idx=r.pick if r.pick in r.times else r.order[-1];rank=r.order.index(idx)+1
   top=SHOWN[names[idx]].upper()+'    /    '+str(rank)+{1:'ST',2:'ND',3:'RD'}.get(rank,'TH')+' PLACE'
   bottom=f'{r.times[idx]:.1f}s    /    {len(r.order)} OF {1 if SOLO else len(names)} FINISHED' 
   if idx==r.pick and fresh:bottom=f'{r.times[idx]:.1f}s    NEW BEST TIME!'
  elif r.drift:bottom='DRIFT   '+f'{r.drift:.0%}'
  elif r.t<0:bottom=str(math.ceil(-r.t))
  if r.done and r.pick in r.times and int(self.clock/2.8)%2==0:
   new,best=getattr(r,'best',(False,records.best));bottom=f'P{r.place}    {r.times[r.pick]:.1f}s    '+('NEW BEST TIME!' if new else f'BEST {best:.1f}s')
  notice=bool(r.order) and (r.pick in r.times or r.t-max(r.times.values())<1.75)
  self.said=(top,bottom);self.notice=self.menu or r.done or notice
  for j,msg in enumerate([top,bottom]):
   b=self.obj['Board'+str(j)];named=j==0 and r.done and not self.menu and not SOLO and bool(self.movers and self.movers.names) # the names are over the racers instead
   b.set_actor_hidden_in_game(named or not self.menu and not r.done and not notice)
   if named or not self.menu and not r.done and not notice:continue
   b.set_actor_location_and_rotation(eye+f*150+V(0,0,12 if j==0 else -78),R(yaw=rot.yaw+180,pitch=-rot.pitch),False,True);b.get_component_by_class(u.TextRenderComponent).set_text(msg)
  if self.display:
   try:self.display.draw(self,eye,rot,pad)
   except Exception:
    u.log_warning(traceback.format_exc());self.display=None
session=None
def tick(dt):
 global session
 try:
  w=u.get_editor_subsystem(u.UnrealEditorSubsystem).get_game_world()
  if not w or G.get_current_level_name(w) not in ('Festival','NeonMile','AuroraRun'):
   if session and session.intro:session.intro.player.close()
   music(None);session=None;return
  pc=G.get_player_controller(w,0)
  if not pc:return
  if not session or session.w!=w:session=Session(w,pc)
  session.frame(dt)
 except Exception:
  music(None);u.log_error(traceback.format_exc());u.unregister_slate_post_tick_callback(handle)
if '-run=pythonscript' not in u.SystemLibrary.get_command_line().lower():handle=u.register_slate_post_tick_callback(tick)