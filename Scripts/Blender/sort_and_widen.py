"""Sorts the race track into movable Blender parts, widens the road and exports it for Unreal.

blender -b --factory-startup -P sort_and_widen.py -- <project folder> [extra metres per side]
Reads  Assets/Exports for Unreal/{Strip/world,Scenery/Noel,Beach/Lagoon,Neon/Neon}.fbx
Writes Assets/Blender track/Track Parts.blend and Assets/Exports for Unreal/Wide/*.fbx
"""
import bpy,json,sys,numpy as np
from pathlib import Path
from collections import defaultdict
argv=sys.argv[sys.argv.index('--')+1:];ROOT=Path(argv[0]);W=float(argv[1]) if len(argv)>1 else 1.5
EXP=ROOT/'Assets/Exports for Unreal';OUT=EXP/'Wide';OUT.mkdir(exist_ok=True)
ROAD=6.;SIDE=9.6              # asphalt half width, outer edge of the roadside strip
ARCADE=(93,189);BRIDGE=(746,994)
P=np.array(json.load(open(ROOT/'Game/Unreal/Content/Python/route.json')))[:,:2];N=len(P)
P=sum(w*np.roll(P,-k,0) for k,w in ((-2,.0625),(-1,.25),(0,.375),(1,.25),(2,.0625))) # same smoothing as drive.py
T=np.roll(P,-2,0)-np.roll(P,2,0);T/=np.linalg.norm(T,axis=1)[:,None]

def locate(q):
 """Route position, signed distance to the right of the road, and the outward direction."""
 pos=np.empty(len(q));s=np.empty(len(q));nor=np.empty((len(q),2))
 for a in range(0,len(q),20000):
  b=q[a:a+20000];i=((b[:,None,0]-P[None,:,0])**2+(b[:,None,1]-P[None,:,1])**2).argmin(1);best=None
  for j in ((i-1)%N,i):
   A=P[j];D=P[(j+1)%N]-A;f=np.clip(((b-A)*D).sum(1)/(D*D).sum(1),0,1);c=A+D*f[:,None];d=np.linalg.norm(b-c,axis=1)
   t=T[j]*(1-f)[:,None]+T[(j+1)%N]*f[:,None];t/=np.linalg.norm(t,axis=1)[:,None];r=np.stack([t[:,1],-t[:,0]],1);v=(d*np.where(((b-c)*r).sum(1)<0,-1,1),j+f,r,d)
   best=v if best is None else tuple(np.where((v[3]<best[3])[:,None] if x.ndim>1 else v[3]<best[3],x,y) for x,y in zip(v,best))
  s[a:a+20000],pos[a:a+20000],nor[a:a+20000]=best[:3]
 return pos,s,nor
def push(q):
 pos,s,nor=locate(q);d=np.abs(s);f=np.clip((d-22)/38,0,1);amount=W*np.clip(d/ROAD,0,1)*(1-f*f*(3-2*f))
 return nor*(np.sign(s)*amount)[:,None]
def components(n,a,b):
 lab=np.arange(n)
 while 1:
  m=np.minimum(lab[a],lab[b]);new=lab.copy();np.minimum.at(new,a,m);np.minimum.at(new,b,m);new=new[new]
  if (new==lab).all():return np.unique(lab,return_inverse=True)[1]
  lab=new

class Mesh:
 """One imported mesh as arrays, with its loose parts measured."""
 def __init__(self,o):
  m=o.data;self.name=o.name;self.mats=[x.name for x in m.materials];n=len(m.vertices)
  v=np.empty(n*3);m.vertices.foreach_get('co',v);M=np.array(o.matrix_world);self.v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
  self.li=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',self.li);k=len(m.polygons)
  self.lt=np.empty(k,'i');m.polygons.foreach_get('loop_total',self.lt);self.mi=np.empty(k,'i');m.polygons.foreach_get('material_index',self.mi)
  c=np.empty(len(m.loops)*3);m.corner_normals.foreach_get('vector',c);self.cn=c.reshape(-1,3)@M[:3,:3].T
  self.measure()
 def measure(self):
  ls=np.r_[0,np.cumsum(self.lt)[:-1]];first=np.repeat(self.li[ls],self.lt);self.part=components(len(self.v),first,self.li);n=self.n=self.part.max()+1
  self.lo=np.full((n,3),1e9);self.hi=-self.lo;np.minimum.at(self.lo,self.part,self.v);np.maximum.at(self.hi,self.part,self.v)
  self.fp=self.part[self.li[ls]];self.pm=np.zeros(n,'i');self.pm[self.fp]=self.mi;self.c=(self.lo+self.hi)/2;self.size=np.linalg.norm((self.hi-self.lo)[:,:2],axis=1)
  self.vpos,self.vs,_=locate(self.v[:,:2]);self.pos,self.s,_=locate(self.c[:,:2]);self.near=np.full(n,1e9);np.minimum.at(self.near,self.part,np.abs(self.vs))
 def material(self,*names):return np.isin(self.pm,[i for i,x in enumerate(self.mats) if x in names])

def mirror_garlands(m):
 """Where only one side of the road has garland posts, copy them to the other side."""
 fir=m.material('Fir')&(np.abs(np.abs(m.s)-8)<.9)&(m.c[:,2]<5.5);have=np.zeros((2,N),bool)
 for k in (0,1):
  for q in m.pos[fir&((m.s>0)==bool(k))].astype(int):have[k,(np.arange(q-3,q+4))%N]=True
 near=(m.near>7.05)&(np.abs(np.abs(m.s)-8)<1.2)&(m.lo[:,2]>-.6)&(m.hi[:,2]<5.8)&(m.size<4);pick=[]
 for k in (0,1):
  gap=have[k]&~have[1-k]
  runs=np.flatnonzero(gap&~np.roll(gap,1));print('GARLAND','right' if k else 'left','only:',[(int(a),int((~np.roll(gap,-a)).argmax())) for a in runs])
  for p in np.flatnonzero(near&((m.s>0)==bool(k))&gap[m.pos.astype(int)%N]):
   other=near&((m.s>0)!=bool(k))&(m.pm==m.pm[p])&(np.abs(m.pos-m.pos[p])<.7)&(np.abs(m.c[:,2]-m.c[p,2])<.7)
   if not other.any():pick.append(p)
 pick=np.array(pick,int);print('GARLAND copied parts',len(pick))
 if not len(pick):return
 pv=np.isin(m.part,pick);pf=np.isin(m.fp,pick);idx=np.full(len(m.v),-1);idx[pv]=np.arange(pv.sum())+len(m.v)
 pos=m.vpos[pv];i=pos.astype(int)%N;f=(pos%1)[:,None];c=P[i]*(1-f)+P[(i+1)%N]*f;t=T[i]*(1-f)+T[(i+1)%N]*f;t/=np.linalg.norm(t,axis=1)[:,None]
 q=m.v[pv].copy();off=q[:,:2]-c;r=np.stack([t[:,1],-t[:,0]],1);q[:,:2]=q[:,:2]-2*(off*r).sum(1)[:,None]*r
 # Mirrored faces run the other way round, so flip their loops too.
 ls=np.r_[0,np.cumsum(m.lt)[:-1]];order=np.concatenate([np.arange(ls[a]+m.lt[a]-1,ls[a]-1,-1) for a in np.flatnonzero(pf)])
 rn=np.zeros((len(m.v),2));rn[pv]=r;cn=m.cn[order].copy();rr=rn[m.li[order]];cn[:,:2]-=2*(cn[:,:2]*rr).sum(1)[:,None]*rr
 m.li=np.r_[m.li,idx[m.li[order]]];m.cn=np.r_[m.cn,cn];m.lt=np.r_[m.lt,m.lt[pf]];m.mi=np.r_[m.mi,m.mi[pf]];m.v=np.r_[m.v,q];m.measure()

def clusters(m,ids):
 """Join parts that stand on the same half metre of ground into one thing you can grab."""
 a=[];b=[];cells={}
 for k,p in enumerate(ids):
  x0,y0=np.floor(m.lo[p,:2]*2).astype(int);x1,y1=np.floor(m.hi[p,:2]*2).astype(int)
  for x in range(x0,x1+1):
   for y in range(y0,y1+1):a.append(k);b.append(len(ids)+cells.setdefault((x,y),len(cells)))
 return components(len(ids)+len(cells),np.array(a,int),np.array(b,int))[:len(ids)]

def sort(m):
 """Folder and object label for every loose part; rigid groups move as one when the road widens."""
 folder=np.empty(m.n,object);label=np.empty(m.n,object);rigid=np.zeros(m.n,bool);z=m.hi[:,2];S=np.abs(m.s);pos=m.pos
 world=m.name=='APWorld';side=np.where(m.s>0,'right','left')
 def put(mask,f,l):
  for p in np.flatnonzero(mask):folder[p]=f;label[p]=l(p) if callable(l) else l
 free=np.ones(m.n,bool)
 if world:
  flat=m.material('Atlantic','Pearl_sand','Blue_granite');put(flat,'11 Sea, sand and mountains',lambda p:{'Atlantic':'Sea','Pearl_sand':'Sand','Blue_granite':'Mountain'}[m.mats[m.pm[p]]]+' %d'%p);free&=~flat
  sun=m.material('Sunset');put(sun,'12 Sky','Sun');free&=~sun
 strip=(m.near<SIDE)&((S<SIDE)|(m.size>25))&free&(m.name not in ('Lagoon','MidnightStrip','Noel_Coast'))
 if m.name=='Noel_Strip':strip[:]=False
 if m.name=='Noel_Finish':put(strip,'04 Finish line','Finish gate')
 elif m.name=='Noel_Span':put(strip,'06 Bridge',lambda p:'Fairy light cables '+side[p])
 elif world:
  glass=strip&m.material('Sapphire_glass');put(glass,'99 Removed roof boards','Roof boards')
  low=strip&~glass&((m.near<7.15)|(m.size>25))&(z<1.7);put(low,'01 Road',lambda p:'Asphalt' if m.mats[m.pm[p]].startswith('Salt') else 'Road edges and deck' if m.size[p]>25 else 'Kerbs and markings %02d'%(pos[p]//61))
  rest=strip&~glass&~low;arc=rest&(pos>ARCADE[0])&(pos<ARCADE[1]);bri=rest&(pos>BRIDGE[0])&(pos<BRIDGE[1])&(z>5.5)
  put(arc,'05 Star arcade',lambda p:'Hanging stars' if S[p]<2.4 and m.mats[m.pm[p]]=='Stars' else 'Arches' if z[p]>5.6 else 'Arcade walls '+side[p])
  put(bri,'06 Bridge',lambda p:'Tower and cables '+('start' if pos[p]<868 else 'end'))
  gate=rest&~arc&~bri&(S<6.5);put(gate,'03 Lights over the road',lambda p:'String %02d'%(pos[p]//12))
  put(rest&~arc&~bri&~gate,'02 Garlands and lamps',lambda p:'Garland %s %02d'%(side[p],pos[p]//61))
 free&=~strip
 if m.name=='MidnightStrip':
  stall=S<26;put(stall,'10 Neon strip',lambda p:'Stall %s %d'%(side[p],round((pos[p]-4)/10)*10+4));free&=~stall;rigid[stall]=True
 if m.name=='Lagoon':
  def beach(p):
   q=pos[p]
   if S[p]>42:return 'Palm island'
   if q>1066:return 'Tennis court 1' if q<1081 else 'Tennis court 2'
   if 1042<q<1060 and S[p]>21.5:return 'Volleyball court'
   return 'Beach set %02d'%round((q-1030)/6)
  put(free,'09 Beach',beach);rigid[free]=True;free[:]=False
 pads=free&(m.size>5)&(z<1.2)&(m.lo[:,2]<.3) if world else np.zeros(m.n,bool)
 body=np.flatnonzero(free&~pads&(m.size<60))
 if len(body):
  g=clusters(m,body);k=g.max()+1;lo=np.full((k,3),1e9);hi=-lo;np.minimum.at(lo,g,m.lo[body]);np.maximum.at(hi,g,m.hi[body]);tall=(hi-lo)[:,2];wide=np.linalg.norm((hi-lo)[:,:2],axis=1);count=np.bincount(g)
  has=lambda *n:np.bincount(g,weights=m.material(*n)[body],minlength=k)>0
  ctr=(lo+hi)/2;cp,cs,_=locate(ctr[:,:2]);small=(wide<3)&(tall<4)|(count<4);names=np.empty((k,2),object)
  stone=has(*[x for x in m.mats if x.startswith(('Jade','Stone','Limestone'))]);tree=has('Balsam','Blue_spruce');lib=has('Verdigris','Aged_copper');floating=lo[:,2]>18
  for c in range(k):
   spot='%02d_%02d'%(int(ctr[c,0]//40)+20,int(ctr[c,1]//40)+20)
   if m.name=='Noel_Coast':n=('12 Sky','Sun and clouds') if abs(cs[c])>300 else ('08 Palm trees','Palm group %02d'%(cp[c]//8) if small[c] else 'Palm %04d'%c)
   elif m.name=='Noel_Strip':n=('03 Lights over the road','Sign '+('VEGAS' if cp[c]<355 else 'NOEL'))
   elif m.name=='Lagoon':n=('09 Beach','Beach bits '+spot if small[c] else 'Beach set %03d'%c)
   elif m.name=='MidnightStrip':n=('10 Neon strip','Neon bits '+spot if small[c] else 'Neon building %03d'%c)
   elif lib[c]:n=('07 Statue of Liberty','Statue')
   elif stone[c] and tall[c]>12:n=('07 Skyscrapers','Skyscraper %04d'%c)
   elif tree[c]:n=('08 Christmas trees','Tree %04d'%c)
   elif floating[c]:n=('12 Sky','Fireworks '+spot)
   elif small[c]:n=('13 Small props','Small props '+spot)
   else:n=('13 Big props','Prop %04d'%c)
   names[c]=n
  folder[body]=names[g,0];label[body]=names[g,1]
  # Ground pads travel with whatever stands on them.
  big=np.flatnonzero(~small)
  for p in np.flatnonzero(pads):
   d=np.linalg.norm(ctr[big,:2]-m.c[p,:2],axis=1) if len(big) else np.array([1e9]);j=d.argmin()
   folder[p],label[p]=names[big[j]] if d[j]<m.size[p]*.5 else ('11 Sea, sand and mountains','Snow ground')
  rigid[body]=True;rigid[pads]=True
 left=np.array([f is None for f in folder]);put(left,'13 Big props',lambda p:'Wide prop %04d'%p);rigid[left]=True
 return folder,label,rigid

def widen(m,folder,label,rigid):
 new=m.v.copy();vr=rigid[m.part];ground=np.isin(folder,['11 Sea, sand and mountains','12 Sky'])&(label!='Road edges and deck');stay=ground[m.part]
 flex=~vr&~stay;new[flex,:2]+=push(m.v[flex,:2])
 # Bulbs, bows and lamps keep their shape instead of stretching.
 tiny=~rigid&~ground&(m.size<1.3);tv=tiny[m.part];step=push(m.c[:,:2]);new[tv,:2]=m.v[tv,:2]+step[m.part[tv]]
 groups=defaultdict(list)
 for p in np.flatnonzero(rigid&~ground):groups[folder[p],label[p]].append(p)
 for k,ps in groups.items():
  ps=np.array(ps);loose='bits' in k[1] or 'Small' in k[1] or k[1].startswith(('Sign','Palm group'))
  if not loose or k[1].startswith('Sign'):step[ps]=push(((m.lo[ps].min(0)+m.hi[ps].max(0))/2)[None,:2])
 rv=(rigid&~ground)[m.part];new[rv,:2]=m.v[rv,:2]+step[m.part[rv]];return new

MATS={}
def material(name,pal):
 key=name.split('.')[0]
 if key not in MATS:
  m=bpy.data.materials.new(key+' part');m.use_nodes=True;c=pal.get(key.lower(),[.5,.5,.5,0]);rgb=[min(1,x) for x in c[:3]];m.diffuse_color=(*rgb,1);b=m.node_tree.nodes['Principled BSDF'].inputs;b['Base Color'].default_value=(*rgb,1);b['Emission Color'].default_value=(*rgb,1);b['Emission Strength'].default_value=c[3];b['Roughness'].default_value=.4;MATS[key]=m
 return MATS[key]
def build(name,m,v,faces,mats,centre=False):
 ls=np.r_[0,np.cumsum(m.lt)[:-1]];lt=m.lt[faces];total=lt.sum();start=np.r_[0,np.cumsum(lt)[:-1]];loops=np.repeat(ls[faces]-start,lt)+np.arange(total);used,li=np.unique(m.li[loops],return_inverse=True);q=v[used];o=np.zeros(3)
 if centre:o=np.array([*(q.min(0)+q.max(0))[:2]/2,q[:,2].min()])
 me=bpy.data.meshes.new(name);me.vertices.add(len(q));me.vertices.foreach_set('co',(q-o).ravel());me.loops.add(total);me.loops.foreach_set('vertex_index',li.astype('i'));me.polygons.add(len(faces));me.polygons.foreach_set('loop_start',start.astype('i'))
 slots,mi=np.unique(m.mi[faces],return_inverse=True) if centre else (range(len(m.mats)),m.mi[faces])
 for x in slots:me.materials.append(mats[x])
 me.polygons.foreach_set('material_index',mi.astype('i'));me.polygons.foreach_set('use_smooth',np.ones(len(faces),bool));me.update(calc_edges=True);me.normals_split_custom_set(m.cn[loops])
 ob=bpy.data.objects.new(name,me);ob.location=o;return ob

bpy.ops.wm.read_factory_settings(use_empty=True);pal={}
for f in (ROOT/'Assets/Blender track/palette.json',EXP/'Scenery/palette.json',EXP/'Beach/palette.json',EXP/'Neon/racerpalette.json'):pal.update({k.replace(' ','_').lower():x for k,x in json.loads(f.read_text(encoding='utf-8-sig')).items()})
done=[]
for f in ('Strip/world','Scenery/Noel','Beach/Lagoon','Neon/Neon'):
 bpy.ops.import_scene.fbx(filepath=str(EXP/(f+'.fbx')));obs=[o for o in bpy.context.scene.objects if o.type=='MESH'];ms=[Mesh(o) for o in obs]
 for m in ms:
  if m.name=='APWorld':mirror_garlands(m)
  folder,label,rigid=sort(m);done.append((f,m,folder,label,widen(m,folder,label,rigid)));print('SORTED',m.name,m.n)
 for o in list(bpy.context.scene.objects):bpy.data.objects.remove(o,do_unlink=True)
 for x in list(bpy.data.meshes):bpy.data.meshes.remove(x)
 for x in list(bpy.data.materials):bpy.data.materials.remove(x)
# Unreal files first: one mesh each, same names and materials as before, without the roof boards.
sc=bpy.context.scene
for f in dict.fromkeys(d[0] for d in done):
 obs=[]
 for _,m,folder,label,v in [d for d in done if d[0]==f]:
  mats=[bpy.data.materials.get(x) or bpy.data.materials.new(x) for x in m.mats];ob=build(m.name,m,v,np.flatnonzero(folder[m.fp]!='99 Removed roof boards'),mats);sc.collection.objects.link(ob);obs.append(ob)
 for o in sc.objects:o.select_set(o in obs)
 bpy.context.view_layer.objects.active=obs[0];name=f.split('/')[1]
 bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,**({} if name=='Noel' or name=='Lagoon' else dict(apply_scale_options='FBX_SCALE_UNITS')),use_triangles=name in ('Noel','Lagoon'));print('EXPORTED',name,sum(len(o.data.vertices) for o in obs))
 for o in obs:bpy.data.objects.remove(o,do_unlink=True)
for x in list(bpy.data.meshes):bpy.data.meshes.remove(x)
# Then the sorted Blender file.
total=defaultdict(int)
for f,m,folder,label,v in done:
 mats=[material(x,pal) for x in m.mats];groups=defaultdict(list);pair=np.array([a+'|'+b for a,b in zip(folder,label)]);keys,inv=np.unique(pair,return_inverse=True);fk=inv[m.fp];order=np.argsort(fk,kind='stable');cut=np.searchsorted(fk[order],np.arange(len(keys)+1))
 for i,k in enumerate(keys):
  a,b=k.split('|');faces=order[cut[i]:cut[i+1]]
  if not len(faces):continue
  col=bpy.data.collections.get(a)
  if not col:col=bpy.data.collections.new(a)
  col.objects.link(build(b,m,v,np.sort(faces),mats,True));total[a]+=1
for c in sorted(bpy.data.collections,key=lambda c:c.name):
 sc.collection.children.link(c)
 if c.name.startswith('99'):c.hide_viewport=c.hide_render=True
for k,n in sorted(total.items()):print('FOLDER',k,n)
pts=np.c_[P,np.zeros(N)];cu=bpy.data.curves.new('Racing line','CURVE');cu.dimensions='3D';sp=cu.splines.new('POLY');sp.points.add(N-1);sp.points.foreach_set('co',np.c_[pts,np.ones(N)].ravel());sp.use_cyclic_u=True;ob=bpy.data.objects.new('Racing line (do not move)',cu);bpy.data.collections['01 Road'].objects.link(ob);ob.hide_select=True
sc.unit_settings.system='METRIC'
for a in (s for w in bpy.data.screens for ar in w.areas if ar.type=='VIEW_3D' for s in ar.spaces if s.type=='VIEW_3D'):a.clip_end=5000;a.shading.color_type='MATERIAL'
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Assets/Blender track/Track Parts.blend'),compress=True);print('SAVED')
