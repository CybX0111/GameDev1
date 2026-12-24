"""Mittens that grip the bars, steering columns that reach into the car, and every racer split into parts.

blender -b --factory-startup -P racer_parts.py -- <project folder> karts <Name>      one racer for Unreal
blender -b --factory-startup -P racer_parts.py -- <project folder> parts             the sorted Blender file
Writes Assets/Exports for Unreal/Wide/Karts/<Name>.fbx or Characters/Racer Parts.blend. The original files are only read.
"""
import bpy,sys,json,numpy as np
from math import *
from pathlib import Path
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True;import racer_looks
a=sys.argv[sys.argv.index('--')+1:];ROOT=Path(a[0]);EXP=ROOT/'Assets/Exports for Unreal'
NAMES='Santa Pip Frost Crumb Cedar Captain'.split()
SCALE=dict(Santa=1.117,Captain=1.117,Pip=1.0221,Cedar=1.0221,Frost=1.1515,Crumb=1.1515) # character file to kart file, every kart is 3.2 m long
GRIP=dict(Santa=(.55,1.55),Captain=(.55,1.55),Pip=(.55,1.70),Cedar=(.55,1.70),Frost=(.34,1.07),Crumb=(.34,1.07)) # hand x and height
KART=('Frost','Crumb');Y=-.62
class Shape:
 def __init__(s):s.v=[];s.f=[];s.m=[]
 def rings(s,rings,m):
  k=len(s.v);n=len(rings[0])
  for r in rings:s.v+=r
  for i in range(len(rings)-1):
   for j in range(n):s.f.append((k+i*n+j,k+i*n+(j+1)%n,k+(i+1)*n+(j+1)%n,k+(i+1)*n+j));s.m.append(m)
  s.f.append(tuple(k+j for j in reversed(range(n))));s.m.append(m);s.f.append(tuple(k+(len(rings)-1)*n+j for j in range(n)));s.m.append(m)
 def tube(s,path,sizes,m,n=16,wide=None):
  """Rounded sweep. wide: a fixed side direction, with sizes as (side, thickness)."""
  out=[]
  for i,(p,r) in enumerate(zip(path,sizes)):
   d=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized();u=wide or d.cross(V((0,1,0)) if abs(d.y)<.9 else V((1,0,0))).normalized();w=d.cross(u).normalized();x,y=r if isinstance(r,tuple) else (r,r)
   out.append([p+u*x*cos(tau*j/n)+w*y*sin(tau*j/n) for j in range(n)])
  s.rings(out,m)
 def ball(s,c,r,m,n=20,h=12):s.rings([[c+V((r[0]*sin(pi*i/h)*cos(tau*j/n),r[1]*sin(pi*i/h)*sin(tau*j/n),r[2]*cos(pi*i/h))) for j in range(n)] for i in range(h+1)][:0] or [[c+V((r[0]*max(.02,sin(pi*i/h))*cos(tau*j/n),r[1]*max(.02,sin(pi*i/h))*sin(tau*j/n),r[2]*cos(pi*i/h))) for j in range(n)] for i in range(h+1)],m)
def mittens(name,glove,trim):
 s=Shape();x,z=GRIP[name]
 for side in (-1,1):
  h=V((side*x,Y,z));X=V((1,0,0))
  s.ball(h+V((0,.055,.075)),(.165,.15,.115),glove)
  # One soft mitt folded over the bar and back underneath it.
  p=[];r=[]
  for i in range(17):
   t=i/16;q=radians(62+205*t);end=min(1,(1-t)*6+.22);p.append(h+V((0,cos(q)*.118,sin(q)*.118)));r.append((.158*(1-.12*t)*min(1,end+.25),.068*end))
  s.tube(p,r,glove,20,X)
  # Thumb closes the grip from the inside.
  t0=[V((-side*.135,.075,.05)),V((-side*.175,.01,.03)),V((-side*.18,-.055,-.03)),V((-side*.15,-.075,-.095)),V((-side*.1,-.05,-.125))];s.tube([h+q for q in t0],[.05,.058,.056,.048,.022],glove,14)
  s.tube([h+V((side*.02,.115,.11))+V((side*.035,.1,.04))*k for k in (0,.35,.7)],[.168,.178,.168],trim,20)
  # Rubber grip and end cap, so the hand is holding something.
  if name not in KART:s.tube([h+X*side*d for d in (-.2,-.19,.2,.21)],[.062,.074,.074,.062],'Licorice',16);s.tube([h+X*side*d for d in (.205,.215,.245,.255)],[.05,.088,.088,.05],'Honey_gold',16)
 return s
def column(name,s):
 x,z=GRIP[name];hub=V((0,Y,z))
 if name in KART:
  end=V((0,-.93,.80));d=(end-hub);s.tube([hub+d*t for t in (-.05,0,.08,.1,.62,.64,.8,1)],[.05,.12,.12,.058,.058,.095,.12,.15],'Nickel',20)
  s.tube([hub+d*t for t in (-.12,-.1,-.05,-.04)],[.05,.085,.085,.05],'Honey_gold',20)
  for q in (90,210,330):
   s.tube([hub,hub+V((cos(radians(q))*.36,sin(radians(q))*.36*.86,sin(radians(q))*.36*.5))],[.034,.026],'Nickel',10)
 else:
  low=V((0,-.48,z-.55));d=low-hub;s.tube([hub+d*t for t in (.04,.07,.17,.2)],[.07,.115,.115,.075],'Honey_gold',20)
  s.tube([hub+d*t for t in (.1,.7,.72,1.,1.12)],[.072,.072,.1,.17,.21],'Nickel',20)
  for t in (.74,.82,.9,.98):s.tube([hub+d*(t-.02),hub+d*t,hub+d*(t+.02)],[.1+.28*(t-.7),.135+.28*(t-.7),.1+.28*(t-.7)],'Licorice',20)
 return s
def bounds(co,part,n):
 lo=np.full((n,3),1e9);hi=-lo;np.minimum.at(lo,part,co);np.maximum.at(hi,part,co);return (lo+hi)/2,hi-lo
def cut(c,s,to):
 """Loose parts that belong to the old hands: small and centred on a grip or just in front of it."""
 x,z=to;hand=(np.abs(np.abs(c[:,0])-x)<.03)&(np.abs(c[:,1]-Y)<.03)&(np.abs(c[:,2]-z)<.03)&(s.max(1)<.37)
 finger=(np.abs(np.abs(c[:,0])-x)<.1)&(np.abs(c[:,1]+.74)<.04)&(np.abs(c[:,2]-z-.03)<.05)&(s.max(1)<.24);return hand,finger
def mesh(s,label,mat):
 me=bpy.data.meshes.new(label);me.from_pydata([tuple(p) for p in s.v],[],s.f);keys=list(dict.fromkeys(s.m))
 for k in keys:me.materials.append(mat(k))
 me.polygons.foreach_set('material_index',[keys.index(k) for k in s.m]);me.polygons.foreach_set('use_smooth',[True]*len(s.f));me.update()
 import bmesh;b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();return bpy.data.objects.new(label,me)
GLOVE=dict(Santa='Cranberry',Pip='Spruce',Frost='Frost',Captain='Cranberry')
def kart(name):
 import bmesh;K=SCALE[name]
 bpy.ops.wm.read_factory_settings(use_empty=True);wide=name=='Santa';size=1.1 if wide else 1.;bpy.ops.import_scene.fbx(filepath=str(EXP/('Wide/Santa.fbx' if wide else 'Karts/%s.fbx'%name)))
 o=next(x for x in bpy.context.scene.objects if x.type=='MESH');M=np.array(o.matrix_world);me=o.data;b=bmesh.new();b.from_mesh(me);b.verts.ensure_lookup_table();part=np.full(len(b.verts),-1);n=0
 for v in b.verts:
  if part[v.index]>=0:continue
  todo=[v];part[v.index]=n
  while todo:
   for e in todo.pop().link_edges:
    for w in e.verts:
     if part[w.index]<0:part[w.index]=n;todo.append(w)
  n+=1
 co=np.array([v.co[:] for v in b.verts])@M[:3,:3].T+M[:3,3];co/=size;fc,fs=bounds(co,part,n);bs=np.c_[fs[:,1],fs[:,0],fs[:,2]]/K
 # Each kart is centred on its own bounds, so find the shift that lines the hands up with the character file.
 grid=[(x,y) for x in np.arange(-.3,.3,.006) for y in (-.012,-.006,0.)]
 def score(q):
  hand,finger=cut(np.c_[fc[:,1]/K,-(fc[:,0]+q[0])/K,(fc[:,2]+q[1])/K],bs,GRIP[name]);return min(int(finger.sum()),6)+min(int(hand.sum()),4)
 marks=[score(q) for q in grid];ok=[q for q,m in zip(grid,marks) if m==max(marks)]
 shift,lift=np.mean(ok,0);hand,finger=cut(np.c_[fc[:,1]/K,-(fc[:,0]+shift)/K,(fc[:,2]+lift)/K],bs,GRIP[name]);gone=hand|finger;print('OFFSET',name,round(shift,3),round(lift,3))
 slot=np.zeros(n,int)
 for f in b.faces:slot[part[f.verts[0].index]]=f.material_index
 glove=next((me.materials[i].name for i in slot[finger]),None);print('HANDS',name,'removed',int(hand.sum()),'palms',int(finger.sum()),'fingers, glove',glove);assert hand.sum()>=2 and finger.sum()==6,(name,hand.sum(),finger.sum())
 old=np.array([racer_looks.gone(name,fc[i],fs[i],me.materials[slot[i]].name) for i in range(n)]);print('LOOKS',name,'replaces',int(old.sum()),'pieces')
 bmesh.ops.delete(b,geom=[v for v in b.verts if gone[part[v.index]] or old[part[v.index]]],context='VERTS');b.to_mesh(me);b.free()
 have={m.name for m in me.materials};pre=name+'_';key='Cranberry' if name=='Pip' else glove[len(pre):] if glove.startswith(pre) else glove;s=column(name,mittens(name,key,'Cream'))
 s.v=[V(((-p.y*K-shift)*size,p.x*K*size,(p.z*K-lift)*size)) for p in s.v];new=racer_looks.looks(name,Shape());k=len(s.v);s.v+=[p*size for p in new.v];s.f+=[tuple(k+i for i in q) for q in new.f];s.m+=new.m;missing=[pre+k for k in set(s.m) if pre+k not in have];print('NEW SLOTS',name,missing)
 add=mesh(s,'Grip',lambda k:bpy.data.materials.get(pre+k) or bpy.data.materials.new(pre+k));(EXP/'Wide/racerlooks.json').write_text(json.dumps(racer_looks.COLOURS,indent=1));bpy.context.scene.collection.objects.link(add);add.matrix_world=o.matrix_world@o.matrix_world.inverted()
 for q in bpy.context.scene.objects:q.select_set(q in (o,add))
 bpy.context.view_layer.objects.active=o;bpy.ops.object.join();o.name=name;(EXP/'Wide/Karts').mkdir(exist_ok=True)
 bpy.ops.export_scene.fbx(filepath=str(EXP/('Wide/Karts/%s.fbx'%name)),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,apply_scale_options='FBX_SCALE_UNITS');print('KART',name,len(o.data.vertices),[round(x,2) for x in o.dimensions])
 if len(a)>3:shots(a[3],name,V((-.036,0,2))*size)
def shots(folder,name,t):
 S=bpy.context.scene;S.render.engine='BLENDER_WORKBENCH';S.display.shading.color_type='MATERIAL';S.render.resolution_x=S.render.resolution_y=520;pal=json.loads((EXP/'Karts/racerpalette.json').read_text(encoding='utf-8-sig'))
 for m in bpy.data.materials:m.diffuse_color=(*[min(1,x) for x in pal.get(m.name,pal.get(m.name.replace('_',' '),[.9,.9,.9]))[:3]],1)
 c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(c);S.camera=c;c.data.type='ORTHO';c.data.ortho_scale=2.7;t=V((.7,0,GRIP[name][1]*SCALE[name]))
 for n,p in (('a',(5,-3,2.6)),('b',(3,-7,.3))):c.location=t+V(p);c.rotation_euler=(-V(p)).to_track_quat('-Z','Y').to_euler();S.render.filepath=folder+'/k_%s_%s.png'%(name,n);bpy.ops.render.render(write_still=True)
def parts():
 bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;home=bpy.data.collections.new('Racers');S.collection.children.link(home)
 for i,name in enumerate(NAMES):
  src=ROOT/'Characters'/('%s.blend'%name)
  with bpy.data.libraries.load(str(src)) as (f,t):t.objects=f.objects
  obs=[o for o in t.objects if o];top=bpy.data.collections.new(name);home.children.link(top);cols={}
  def folder(k):
   if k not in cols:cols[k]=bpy.data.collections.new('%s - %s'%(name,k));top.children.link(cols[k])
   return cols[k]
  bpy.context.view_layer.update();x,z=GRIP[name];glove=None;stage=bpy.data.collections.new('load');S.collection.children.link(stage)
  for o in obs:stage.objects.link(o)
  bpy.context.view_layer.update();world={o:o.matrix_world.copy() for o in obs}
  for o in obs:
   if o.type!='MESH':stage.objects.unlink(o);continue
   p=world[o].translation;size=max(o.dimensions);rider=bool(o.parent and o.parent.name.startswith('Rider'));mat=o.active_material.name.split('.')[0] if o.active_material else '';hand=abs(abs(p.x)-x)<.03 and abs(p.y-Y)<.03 and abs(p.z-z)<.03 and size<.37;finger=abs(abs(p.x)-x)<.1 and abs(p.y+.74)<.04 and abs(p.z-z-.03)<.05 and size<.24
   if rider and (hand or finger):
    if finger:glove=o.active_material
    stage.objects.unlink(o);continue
   if not o.parent or not (rider or o.parent.name.startswith('Chassis')):stage.objects.unlink(o);continue
   if rider:k='Driver head and hat' if p.z>(1.75 if name in KART else 2.2) else 'Driver arms' if abs(p.x)>.4 and p.y<-.05 and p.z>.95 else 'Driver body and legs'
   else:k='Wheels' if 'ubber' in mat or p.z<.62 and abs(p.y)>.6 and size<1 and (abs(p.x)>.6 or name in('Pip','Cedar')) else 'Steering' if abs(p.x)<.12 and -.75<p.y<-.4 and p.z>1 else 'Kart body'
   m=world[o];o.parent=None;o.matrix_world=m;stage.objects.unlink(o);folder(k).objects.link(o);o.name='%s %s %s'%(name,k.split()[-1],mat or 'part')
  def mat(k):return glove if k=='GLOVE' else next((m for m in bpy.data.materials if m.name.split('.')[0].replace(' ','_')==k),None) or bpy.data.materials.new(k)
  for k,s,l in (('Mittens',mittens(name,'GLOVE','Cream'),'mittens'),('Steering',column(name,Shape()),'steering column')):folder(k).objects.link(mesh(s,name+' '+l,mat))
  S.collection.children.unlink(stage);bpy.data.collections.remove(stage)
  for c in cols.values():
   for o in c.objects:o.location.x+=(i-2.5)*4.2
  print('PARTS',name,{k.split(' - ')[-1]:len(c.objects) for k,c in cols.items()})
 for w in bpy.data.screens:
  for ar in w.areas:
   for s in ar.spaces:
    if s.type=='VIEW_3D':s.shading.color_type='MATERIAL'
 bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Characters/Racer Parts.blend'),compress=True);print('PARTS SAVED')
if a[1]=='karts':kart(a[2])
else:parts()
