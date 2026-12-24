"""Gives Santa long hair, a fuller beard, fur trim and polished peppermint wheels.

blender -b --factory-startup -P santa_fluff.py -- <project folder> [preview folder]
Reads Assets/Exports for Unreal/Karts/Santa.fbx, writes Assets/Exports for Unreal/Wide/Santa.fbx and Characters/Santa Fluffy.blend
"""
import bpy,json,sys,random,os
import numpy as np
from math import *
from pathlib import Path
from mathutils import Vector as V
a=sys.argv[sys.argv.index('--')+1:];ROOT=Path(a[0]);EXP=ROOT/'Assets/Exports for Unreal';random.seed(12);R=random.uniform
SIZE=1.1 # whole kart, so he fills more of the frame
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=str(EXP/'Karts/Santa.fbx'));santa=bpy.context.scene.objects['Santa']
pal=json.loads((EXP/'Karts/racerpalette.json').read_text(encoding='utf-8-sig'));NEW={'Santa_Fluff':[1,.93,.86,.05],'Santa_Chrome':[.86,.9,.96,0.]};verts=[];faces=[];ids=[];names=['Santa_Fluff','Santa_Chrome','Santa_Cranberry','Santa_Honey_gold']
def ring(c,u,v,r,n):return [c+(u*cos(tau*k/n)+v*sin(tau*k/n))*r for k in range(n)]
def tube(path,radii,m=0,n=7):
 k=len(verts);up=V((0,1,0))
 for i,(p,r) in enumerate(zip(path,radii)):
  d=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized();u=d.cross(up if abs(d.y)<.9 else V((1,0,0))).normalized();verts.extend(ring(p,u,d.cross(u),r,n))
 for i in range(len(path)-1):
  for j in range(n):a,b=k+i*n+j,k+i*n+(j+1)%n;faces.append((a,b,b+n,a+n));ids.append(m)
 faces.append(tuple(k+j for j in reversed(range(n))));ids.append(m);faces.append(tuple(k+(len(path)-1)*n+j for j in range(n)));ids.append(m)
def lock(f,w,steps=9,m=0):
 """One curl: thick near the root, ending in a soft point."""
 ts=[i/(steps-1) for i in range(steps)];tube([f(t) for t in ts],[w*(.55+.75*sin(pi*min(1,t*1.15+.12)))*(1-t**4)+.006 for t in ts],m)
H=V((-.036,0,2.85))
# Long wavy hair from under the hat, round the back and down over the collar. Angle 180 is straight back.
for layer,(top,end,grow,count) in enumerate([(3.0,2.02,.0,19),(3.08,1.84,.07,21),(3.2,1.7,.13,22)]):
 for i in range(count):
  ang=radians(180+(i/(count-1)-.5)*2*(100-layer*5)+R(-2.5,2.5));back=.5-.5*cos(ang);z1=end+(1-back)*.45+R(-.06,.06);ph=R(0,tau);wave=R(.03,.06)
  def f(t):
   z=top+(z1-top)*t;r=.615+grow+.13*sin(pi*min(1,t*.8))+.05*t+wave*sin(ph+t*7)*t+.12*max(0,t-.78)**1.0
   b=ang+.06*sin(ph+t*6)*t;return V((H.x+r*cos(b)*.97,r*sin(b)*1.06,z))
  lock(f,R(.085,.115))
# Full beard, longest in the middle.
for layer,(top,low,push,count) in enumerate([(2.62,2.0,.0,13),(2.56,1.86,.08,12)]):
 for i in range(count):
  ang=radians((i/(count-1)-.5)*2*(74-layer*10)+R(-2,2));mid=cos(ang)**2;z1=low+(1-mid)*.38+R(-.04,.04);ph=R(0,tau)
  def f(t):
   r=.655+push+.1*sin(pi*t*.75)+.03*sin(ph+t*6)*t;return V((H.x+r*cos(ang+.05*sin(ph+5*t)*t)*(.96+.06*mid),r*sin(ang+.05*sin(ph+5*t)*t)*(1-.28*t),top+(z1-top)*t))
  lock(f,R(.085,.11))
for s in (-1,1):
 for k in range(3):lock(lambda t:V((.72+.07*sin(pi*t)-.2*t*t,s*(.03+(.5-.07*k)*t),2.735-.05*k-.11*sin(pi*t*.8)+.13*t*t)),.075-.008*k)
 for k in range(2):lock(lambda t:V((.6-.03*t-.03*k,s*(.12+.24*t),3.045+.05*k+.05*sin(pi*t))),.036,6)
def fur(c,r,count,length,keep=lambda d:True):
 for i in range(count):
  z=1-2*(i+.5)/count;q=i*2.39996;d=V((sqrt(1-z*z)*cos(q),sqrt(1-z*z)*sin(q),z))
  if not keep(d):continue
  g=(d+V((R(-.35,.35),R(-.35,.35),R(-.45,.15)))).normalized();L=length*R(.7,1.25);b=c+d*r*.86;tube([b,b+(d+g)*.5*L*.6,b+g*L],[.04,.028,.004],0,5)
for k in range(26):
 q=tau*k/26;c=V((-.036+.625*cos(q),.625*sin(q),3.25));o=V((cos(q),sin(q),0));fur(c,.123,26,.115,lambda d:d.dot(o)>-.15)
fur(V((-.058,-.871,3.42)),.18,130,.16)
for s in (-1,1):fur(V((.478,s*.648,1.8)),.184,70,.1)
# Wheels: chrome lip, gold bead and a peppermint cap on the outside face.
tyres=[(x,y,.47,.6,.89) for x in (-.91,.91) for y in (-.89,.88)] # centre, width and height in Santa.blend units
K=1.117
for x,y,z,wide,tall in tyres:
 c=V((-y*K-.036,x*K,z*K));s=1 if x>0 else -1;rad=tall*K/2;face=c+V((0,s*(wide*K/2+.012),0));X=V((1,0,0));Z=V((0,0,1))
 def loop(r,w,m,off=0.):
  n=40;p=[face+V((0,s*off,0))+(X*cos(tau*i/n)+Z*sin(tau*i/n))*r for i in range(n)];k=len(verts)
  for i in range(n):
   o=(X*cos(tau*i/n)+Z*sin(tau*i/n));verts.extend([p[i]+(o*cos(tau*j/8)+V((0,s,0))*sin(tau*j/8))*w for j in range(8)])
  for i in range(n):
   for j in range(8):q=[k+i*8+j,k+((i+1)%n)*8+j,k+((i+1)%n)*8+(j+1)%8,k+i*8+(j+1)%8];faces.append(q if s<0 else q[::-1]);ids.append(m)
 loop(rad*.66,.032,1);loop(rad*.585,.014,3,.012);cap=rad*.27;k0=12
 for i in range(k0):
  k=len(verts);seg=6;rows=[(1,0),(.85,.05),(.5,.085),(0,.1)]
  for q,(r,h) in enumerate(rows):
   for j in range(seg+1):
    t=tau*(i+j/seg)/k0+.75*(1-r);verts.append(face+V((0,s*(.02+h),0))+(X*cos(t)+Z*sin(t))*cap*r)
  for q in range(3):
   for j in range(seg):
    e=[k+q*(seg+1)+j,k+q*(seg+1)+j+1,k+(q+1)*(seg+1)+j+1,k+(q+1)*(seg+1)+j];faces.append(e if s<0 else e[::-1]);ids.append(2 if i%2 else 0)
me=bpy.data.meshes.new('Fluff');me.from_pydata([v[:] for v in verts],[],faces)
for n in names:me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n))
me.polygons.foreach_set('material_index',ids);me.polygons.foreach_set('use_smooth',[True]*len(faces));me.update();add=bpy.data.objects.new('Fluff',me);bpy.context.scene.collection.objects.link(add)
bpy.context.view_layer.objects.active=add;add.select_set(True);santa.select_set(False);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode='OBJECT')
print('ADDED',len(verts),'verts, tyres',len(tyres))
pal.update(NEW)
for m in bpy.data.materials:
 if m.name in pal:
  c=pal[m.name];m.use_nodes=True;m.diffuse_color=(*c[:3],1);b=m.node_tree.nodes['Principled BSDF'].inputs;b['Base Color'].default_value=(*c[:3],1);b['Emission Color'].default_value=(*c[:3],1);b['Emission Strength'].default_value=c[3];n=m.name;metal='Chrome' in n or 'Nickel' in n or 'gold' in n;b['Metallic'].default_value=1. if metal else 0.;b['Roughness'].default_value=.12 if 'Chrome' in n or 'Nickel' in n else .2 if metal else .9 if n in('Santa_Fluff','Santa_Cream','Santa_Cranberry') else .35
  if n in('Santa_Fluff','Santa_Cream','Santa_Cranberry'):b['Sheen Weight'].default_value=.8
S=bpy.context.scene;bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Characters/Santa Fluffy.blend'),compress=True)
if len(a)>1:
 S.render.engine='CYCLES';S.cycles.samples=24;S.cycles.use_denoising=True;S.render.resolution_x=S.render.resolution_y=560;w=bpy.data.worlds.new('w');w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.7,1);w.node_tree.nodes['Background'].inputs[1].default_value=.7;S.world=w
 sun=bpy.data.objects.new('k',bpy.data.lights.new('k','AREA'));S.collection.objects.link(sun);sun.data.energy=900;sun.data.size=4
 c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(c);S.camera=c;c.data.type='ORTHO';c.data.ortho_scale=5
 for n,p in (('front',(9,-5,3)),('back',(-9,-4,3.5)),('side',(1,-10,1.5)),('chase',(-10,0,4))):
  c.location=V((0,0,2))+V(p);c.rotation_euler=(-V(p)).to_track_quat('-Z','Y').to_euler();sun.location=V((0,0,3))+V(p)*.6+V((0,0,4));sun.rotation_euler=(V((0,0,2))-sun.location).to_track_quat('-Z','Y').to_euler();S.render.filepath=os.path.join(a[1],'n_'+n+'.png');bpy.ops.render.render(write_still=True)
for o in S.objects:o.select_set(o in (santa,add))
bpy.context.view_layer.objects.active=santa;bpy.ops.object.join();santa.scale=(SIZE,)*3;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
for o in S.objects:o.select_set(o==santa)
(EXP/'Wide').mkdir(exist_ok=True);bpy.ops.export_scene.fbx(filepath=str(EXP/'Wide/Santa.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,apply_scale_options='FBX_SCALE_UNITS');(EXP/'Wide/santapalette.json').write_text(json.dumps({k:v for k,v in pal.items() if k.startswith('Santa_')},indent=1));print('SAVED')
