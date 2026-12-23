"""Santa's sleigh and four reindeer for the final-lap fly-by.
blender -b --factory-startup -P sleigh.py -- <project folder> [preview.png]     writes Assets/Exports for Unreal/Wide/Map/Sleigh.fbx"""
import bpy,sys,bmesh
from math import *
from pathlib import Path
from mathutils import Vector as V
a=sys.argv[sys.argv.index('--')+1:];ROOT=Path(a[0]);bpy.ops.wm.read_factory_settings(use_empty=True);v=[];f=[];ms=[]
def rings(rs,m):
 k=len(v);n=len(rs[0])
 for r in rs:v.extend(r)
 for i in range(len(rs)-1):
  for j in range(n):f.append((k+i*n+j,k+i*n+(j+1)%n,k+(i+1)*n+(j+1)%n,k+(i+1)*n+j));ms.append(m)
 f.append(tuple(k+j for j in reversed(range(n))));ms.append(m);f.append(tuple(k+(len(rs)-1)*n+j for j in range(n)));ms.append(m)
def tube(p,r,m,n=10):
 p=[V(q) for q in p];r=r if isinstance(r,list) else [r]*len(p);o=[]
 for i,q in enumerate(p):
  d=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized();u=d.cross(V((0,1,0)) if abs(d.y)<.9 else V((1,0,0))).normalized();w=d.cross(u);o.append([q+(u*cos(tau*j/n)+w*sin(tau*j/n))*r[i] for j in range(n)])
 rings(o,m)
def ball(c,r,m,n=14,h=9):
 r=r if isinstance(r,tuple) else (r,)*3;rings([[V(c)+V((r[0]*max(.03,sin(pi*i/h))*cos(tau*j/n),r[1]*max(.03,sin(pi*i/h))*sin(tau*j/n),r[2]*cos(pi*i/h))) for j in range(n)] for i in range(h+1)],m)
# Sleigh body: a curled shell swept from the tail to the dash.
side=[(-2.6,2.5),(-2.75,1.9),(-2.5,1.2),(-1.9,.75),(-.6,.6),(.6,.62),(1.3,.85),(1.65,1.35),(1.75,1.85)]
rings([[V((x,s*w,z+dz)) for s,w,dz in ((-1,1.02,.55),(-1,1.12,.1),(-1,.9,-.12),(1,.9,-.12),(1,1.12,.1),(1,1.02,.55),(1,.9,.5),(1,.8,.05),(-1,.8,.05),(-1,.9,.5))] for x,z in side],'Velvet')
for s in (-1,1):
 tube([(x,s*1.04,z+.6) for x,z in side],.085,'Champagne');tube([(-2.8,s*.85,.05),(-1.5,s*.85,-.05),(1.2,s*.85,-.05),(2.2,s*.85,.12),(2.75,s*.85,.6),(2.6,s*.85,1.05),(2.3,s*.85,.95)],.075,'Champagne')
 for x in (-1.7,-.3,1.):tube([(x,s*.85,0),(x,s*.85,.68)],.055,'Champagne')
 for k in range(7):ball((-2.3+k*.6,s*1.13,1.02 if 0<k<6 else 1.3),.075,'Stars',8,5)
# Santa and a sack of presents.
ball((.0,0,1.55),(.62,.68,.72),'Velvet');ball((.05,0,2.5),(.46,.46,.44),'Peach' if 0 else 'Vanilla');ball((.3,0,2.28),(.36,.42,.42),'Powder');ball((.52,0,2.55),.1,'Rose',10,6);tube([(0,0,2.72),(-.15,0,3.05),(-.5,0,3.25),(-.8,0,3.1)],[.44,.3,.18,.08],'Velvet',14);tube([(.0,0,2.68),(0,0,2.82)],.5,'Powder',16);ball((-.88,0,3.05),.15,'Powder')
for s in (-1,1):tube([(0,s*.55,1.95),(.45,s*.68,1.7),(.95,s*.4,1.75)],.17,'Velvet');ball((1.03,s*.4,1.76),.19,'Fir')
ball((-1.55,0,1.9),(.85,.85,.95),'Fir');tube([(-1.55,0,2.65),(-1.55,0,2.95)],[.32,.45],'Fir',14);tube([(-1.55,0,2.72),(-1.55,0,2.8)],.37,'Champagne',14)
# Four pairs of reindeer in harness.
for k in range(4):
 x=5.2+k*3.3
 for s in (-1,1):
  y=s*.85;z=1.5;ball((x,y,z),(.95,.36,.42),'Cedar');tube([(x+.65,y,z+.15),(x+1.05,y,z+.75),(x+1.2,y,z+.95)],[.3,.21,.2],'Cedar');ball((x+1.38,y,z+1.05),(.4,.2,.21),'Cedar');ball((x+1.78,y,z+1.02),.17 if (k,s)==(3,-1) else .12,'Rose' if (k,s)==(3,-1) else 'Jet',10,6);ball((x-.98,y,z+.2),(.17,.12,.16),'Powder',8,5);tube([(x+.72,y,z-.02),(x+.8,y,z+.32)],.36,'Velvet',14);ball((x+1.0,y,z-.02),.09,'Stars',8,5)
  phase=.5 if (k+s)%2 else -.5
  for q,(lx,w) in enumerate(((.6,1),(.5,-1),(-.6,1),(-.7,-1))):sw=(.75 if q<2 else -.7)+phase*w*.35;tube([(x+lx,y+w*.17,z-.2),(x+lx+sw*.6,y+w*.17,z-.65),(x+lx+sw*.95-.25,y+w*.17,z-1.1)],[.13,.09,.07],'Cedar',8)
  for w in (-1,1):
   tube([(x+1.2,y+w*.1,z+1.2),(x+1.02,y+w*.3,z+1.6),(x+1.1,y+w*.42,z+2.05)],[.055,.045,.02],'Vanilla',7)
   for q in (.35,.7):tube([(x+1.2-.16*q,y+w*(.1+.22*q),z+1.2+.45*q),(x+1.42-.1*q,y+w*(.2+.24*q),z+1.5+.5*q)],[.04,.015],'Vanilla',6)
   ball((x+1.52,y+w*.15,z+1.14),.05,'Jet',7,4)
tube([(1.8,0,1.55),(16.2,0,1.62)],.045,'Champagne',7)
for s in (-1,1):tube([(1.05,s*.4,1.8),(3,s*.6,2.0),(6,s*.95,1.85),(16,s*.95,1.85)],.025,'Champagne',6)
me=bpy.data.meshes.new('Sleigh');me.from_pydata([q[:] for q in v],[],f);keys=list(dict.fromkeys(ms));col=dict(Velvet=(.45,.01,.03),Champagne=(.9,.6,.2),Stars=(1,.8,.4),Vanilla=(.8,.6,.45),Powder=(.9,.93,1),Rose=(1,.05,.05),Fir=(.02,.2,.08),Cedar=(.23,.1,.04),Jet=(.02,.02,.03))
for k in keys:m=bpy.data.materials.new(k);m.diffuse_color=(*col[k],1);me.materials.append(m)
me.polygons.foreach_set('material_index',[keys.index(k) for k in ms]);me.polygons.foreach_set('use_smooth',[len(q)==4 for q in f]);b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();o=bpy.data.objects.new('Sleigh',me);S=bpy.context.scene;S.collection.objects.link(o)
if len(a)>1:
 S.render.engine='BLENDER_WORKBENCH';S.display.shading.color_type='MATERIAL';S.render.resolution_x=1200;S.render.resolution_y=480;w=bpy.data.worlds.new('w');S.world=w;c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(c);S.camera=c;c.data.type='ORTHO';c.data.ortho_scale=21;p=V((3,-12,4));c.location=V((7,0,1.7))+p;c.rotation_euler=(-p).to_track_quat('-Z','Y').to_euler();S.render.filepath=a[1];bpy.ops.render.render(write_still=True)
o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=str(ROOT/'Assets/Exports for Unreal/Wide/Map/Sleigh.fbx'),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,apply_scale_options='FBX_SCALE_UNITS');print('SLEIGH',len(v))
