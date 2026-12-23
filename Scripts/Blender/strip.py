import bpy,pathlib,json
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(pathlib.Path('../../SourceArt/world.fbx').resolve()))
a=list(bpy.context.scene.objects);print(len(a),[(o.name,tuple(map(round,o.dimensions)),tuple(o.rotation_euler)) for o in a[:6]])
from mathutils import Vector as V
r=list(map(V,json.load(open('../../Stage/Content/Python/route.json'))));o=a[0]; print(o.matrix_world)
def hit(p):
 ok,q,n,i=o.ray_cast(o.matrix_world.inverted()@(p+V((0,0,240))),V((0,0,-1)));return o.data.materials[o.data.polygons[i].material_index].name[:4]+str(round((o.matrix_world@q).z,1)) if ok else '-'
import numpy as np
m=o.data;verts=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',verts);verts.shape=(-1,3)

print([x.name for x in m.materials]);print([(j,tuple(round(x,1) for x in r[j])) for j in range(800,1001,20)])
mi=np.empty(len(m.polygons),'i');m.polygons.foreach_get('material_index',mi);li=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',li);ls=np.empty(len(mi),'i');m.polygons.foreach_get('loop_start',ls);vm=np.zeros(len(verts),'i');vm[li[ls]]=mi
import sys,os
sys.dont_write_bytecode=True;sys.path.insert(0,os.getcwd());from test_strip import check,bounds
names=[x.name for x in m.materials];matrix=np.array(o.matrix_world);name=o.name
for a,b,target in zip(bounds,bounds[1:],[(27,12),(34,-10),(39,-32),(47,-54),(51,-76),(56,-98),(59,-120),(56,-142)]):
 verts[a:b,:2]+=target-verts[a:a+64,:2].mean(0)
assert np.all(np.minimum.reduceat(np.searchsorted(bounds,li,side='right'),ls)==np.maximum.reduceat(np.searchsorted(bounds,li,side='right'),ls))
m.vertices.foreach_set('co',verts.ravel());m.update()
from math import *
route=r;orig=verts;verts=[];faces=[];ids=[]
def site(j,side,d):
 global O,X,Y
 X=(route[j+2]-route[j-2]).normalized()*side;Y=V((-X.y,X.x,0));O=route[j]+Y*d
def add(m,vs,fs):
 k=len(verts);verts.extend(tuple(O+X*x+Y*y+V((0,0,z))) for x,y,z in vs);faces.extend([k+j for j in f] for f in fs);ids.extend([m]*len(fs))
def rings(m,u,h):
 n=len(u);add(m,u+h,[list(reversed(range(n))),list(range(n,2*n))]+[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)])
def slab(m,q,y,d):rings(m,[(x,y+d,z) for x,z in q],[(x,y,z) for x,z in q])
def box(m,x,y,z,b,d,h):slab(m,[(x+b*j/2,z+h*k/2) for j,k in [(-1,-1),(1,-1),(1,1),(-1,1)]],y-d/2,d)
def rod(m,u,h,r,r2=None,n=6):
 U,H=V(u),V(h);D=(H-U).normalized();A=D.orthogonal().normalized();C=D.cross(A);q=[A*cos(t*tau/n)+C*sin(t*tau/n) for t in range(n)];rings(m,[U+r*f for f in q],[H+(r if r2==None else r2)*f for f in q])
def line(m,q,r):
 for u,h in zip(q,q[1:]):rod(m,u,h,r)
site(924,-1,13.25);p=names.index('Rose');black=names.index('Jet');gold=names.index('Champagne')
# Cantilever on the left fascia clear of lettering
box(black,-4,0,6.5,.19,1.1,4);box(black,-2.85,0,8.5,2.5,.25,.18)
def stroke(q,t=.084,c=p,y=-.16):line(c,[(x-2.7,y,z+8.55) for x,z in q],t)
stroke([(-.45,0),(-.32,2.08)],.061);stroke([(.6,0),(.03,1.04),(.99,1.29),(.1,2.12)],.061)
stroke([(-.97,2.82),(-.82,2.3),(-.36,2.04),(.29,2.05),(.96,2.43),(1.6,2.98),(.74,2.85),(.14,3.05),(-.43,3.08),(-.97,2.82)],.116)
stroke([(-.46,2.64),(-.04,2.39),(.39,2.45),(.87,2.73)],.056,gold)
stroke([(-.92,2.67),(-1.22,3.14),(-1.19,3.64),(-.94,4),(-.39,4.47),(-.25,4.86),(-.41,5.23),(-.73,5.37),(-1.06,5.27)],.155)
stroke([(-.72,5.33),(-1.1,5.22)],.31);stroke([(-1.19,5.18),(-1.52,5)],.16,gold);stroke([(-1.52,5),(-1.58,4.73)],.119,black);stroke([(-1,5.31),(-1,5.24)],.081,black,-.47)
m2=bpy.data.meshes.new('Bird');m2.from_pydata(verts,[],faces)
for x in m.materials:m2.materials.append(x)
m2.polygons.foreach_set('material_index',ids);assert not m2.validate();m2.update();bird=bpy.data.objects.new('Bird',m2);bpy.context.scene.collection.objects.link(bird);bird.matrix_world=o.matrix_world;bird.select_set(True);o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.join()
o.rotation_euler=(0,0,0);bpy.context.view_layer.update()
f=os.path.abspath('world.fbx');bpy.ops.export_scene.fbx(filepath=f,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,apply_scale_options='FBX_SCALE_UNITS',use_mesh_modifiers=False)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.fbx(filepath=f);o,=bpy.context.scene.objects;m=o.data
print(o.name,o.matrix_world,len(m.vertices),len(m.polygons));assert o.name==name and np.allclose(matrix,np.array(o.matrix_world),atol=1e-7);assert names==[x.name for x in m.materials]
v=np.empty(len(m.vertices)*3,'f');m.vertices.foreach_get('co',v);check(v.reshape(-1,3));materials=np.empty(len(m.polygons),'i');m.polygons.foreach_get('material_index',materials);assert np.array_equal(materials,np.r_[mi,ids]);print('PASS materials and transform',len(names),len(ids))
