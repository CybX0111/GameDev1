"""The mystery present and the pieces it breaks into.

blender -b --factory-startup -P gift.py -- <project folder> [preview.png]
Writes Assets/Exports for Unreal/Wide/Map/Gift.fbx and GiftShard.fbx
"""
import bpy,bmesh,sys
from math import *
from pathlib import Path
from mathutils import Vector as V
a=sys.argv[sys.argv.index('--')+1:];ROOT=Path(a[0]);OUT=ROOT/'Assets/Exports for Unreal/Wide/Map';sys.path.insert(0,str(Path(__file__).resolve().parent));sys.dont_write_bytecode=True
from racer_looks import curve,sweep
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
class Shape:
 def __init__(s):s.v=[];s.f=[];s.m=[]
def build(name,s,boxes=()):
 b=bmesh.new();keys=['Gift_Blue','Gift_Red']
 vs=[b.verts.new(p) for p in s.v]
 for f,m in zip(s.f,s.m):q=b.faces.new([vs[i] for i in f]);q.material_index=keys.index(m);q.smooth=True
 for c,size,bevel,m in boxes:
  g=bmesh.ops.create_cube(b,size=1)['verts']
  for v in g:v.co=V(c)+V([v.co[i]*size[i] for i in range(3)])
  e=list({e for v in g for e in v.link_edges});r=bmesh.ops.bevel(b,geom=e+g,offset=bevel,segments=3,profile=.5,affect='EDGES')
  for f in {f for v in r['verts'] for f in v.link_faces}:f.material_index=keys.index(m);f.smooth=False
 bmesh.ops.recalc_face_normals(b,faces=b.faces);me=bpy.data.meshes.new(name);b.to_mesh(me);b.free()
 for k,c in zip(keys,((.10,.42,.82),(.75,.01,.03))):m=bpy.data.materials.get(k) or bpy.data.materials.new(k);m.diffuse_color=(*[x**.6 for x in c],1);me.materials.append(m)
 o=bpy.data.objects.new(name,me);S.collection.objects.link(o);return o
s=Shape();top=.72
# Bow: two fat ribbon loops each way, a knot and two tails.
for yaw,z,size in ((0,.0,1.),(90,.02,.86)):
 Y=radians(yaw+45);X=V((cos(Y),sin(Y),0));N=V((-sin(Y),cos(Y),0))
 for w in (-1,1):
  p=curve([(0,.02),(.24,.10),(.48,.34),(.60,.50),(.50,.60),(.28,.46),(.06,.14)],26);sweep(s,[X*(w*q[0]*size)+V((0,0,top+z+q[1]*size)) for q in p],[(.045,.17*(.55+.45*sin(pi*i/25)))for i in range(26)],'Gift_Red',[N.cross((X*w*(p[min(i+1,25)][0]-p[max(i-1,0)][0])+V((0,0,p[min(i+1,25)][1]-p[max(i-1,0)][1]))).normalized()) for i in range(26)],12)
for w in (-1,1):
 p=curve([(w*.03,-.05,top+.10),(w*.20,-.30,top+.17),(w*.32,-.62,top+.17),(w*.39,-.87,top+.03),(w*.43,-.93,top-.30)],14);sweep(s,p,[(.028,.13)]*14,'Gift_Red',[(0,-.35,1)]*8+[(0,-1,.35)]*6,10)
k=len(s.v)
from math import tau
rows=[[V((.16*max(.03,sin(pi*i/9))*cos(tau*j/16),.16*max(.03,sin(pi*i/9))*sin(tau*j/16),top+.13+.14*cos(pi*i/9))) for j in range(16)] for i in range(10)]
for r in rows:s.v+=r
for i in range(9):
 for j in range(16):s.f.append((k+i*16+j,k+i*16+(j+1)%16,k+(i+1)*16+(j+1)%16,k+(i+1)*16+j));s.m.append('Gift_Red')
gift=build('Gift',s,[((0,0,-.10),(1.40,1.40,1.18),.07,'Gift_Blue'),((0,0,.56),(1.54,1.54,.32),.06,'Gift_Blue'),((0,0,-.10),(1.44,.30,1.22),.03,'Gift_Red'),((0,0,-.10),(.30,1.44,1.22),.03,'Gift_Red'),((0,0,.56),(1.59,.31,.37),.03,'Gift_Red'),((0,0,.56),(.31,1.59,.37),.03,'Gift_Red')])
s=Shape();s.v=[V(q) for q in ((-.5,-.32,0),(.42,-.44,.03),(.12,.55,-.03),(-.02,-.05,.16),(-.02,-.05,-.13))];s.f=[(0,1,3),(1,2,3),(2,0,3),(1,0,4),(2,1,4),(0,2,4)];s.m=['Gift_Blue']*6;shard=build('GiftShard',s)
for f in shard.data.polygons:f.use_smooth=False
if len(a)>1:
 shard.location=(2,0,0);S.render.engine='BLENDER_WORKBENCH';S.display.shading.color_type='MATERIAL';S.render.resolution_x=900;S.render.resolution_y=560;S.world=bpy.data.worlds.new('w');c=bpy.data.objects.new('c',bpy.data.cameras.new('c'));S.collection.objects.link(c);S.camera=c;c.data.type='ORTHO';c.data.ortho_scale=4.6;p=V((2,-9,4));c.location=V((.8,0,.3))+p;c.rotation_euler=(-p).to_track_quat('-Z','Y').to_euler();S.render.filepath=a[1];bpy.ops.render.render(write_still=True);shard.location=(0,0,0)
for o in (gift,shard):
 for q in S.objects:q.select_set(q is o)
 bpy.context.view_layer.objects.active=o;bpy.ops.export_scene.fbx(filepath=str(OUT/(o.name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,apply_scale_options='FBX_SCALE_UNITS')
print('GIFT',len(gift.data.vertices),[round(x,2) for x in gift.dimensions])
