import bpy,pathlib,json
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=str(pathlib.Path('../../SourceArt/world.fbx').resolve()))
a=list(bpy.context.scene.objects);print(len(a),[(o.name,tuple(map(round,o.dimensions)),tuple(o.rotation_euler)) for o in a[:6]])
from mathutils import Vector as V
r=list(map(V,json.load(open('../../Stage/Content/Python/route.json'))));o=a[0]; print(o.matrix_world)
def hit(p):
 ok,q,n,i=o.ray_cast(o.matrix_world.inverted()@(p+V((0,0,240))),V((0,0,-1)));return o.data.materials[o.data.polygons[i].material_index].name[:4]+str(round((o.matrix_world@q).z,1)) if ok else '-'
from math import *
import random,numpy as np
random.seed(24);R=random.uniform
Z=V((0,0,1));s=bpy.context.scene
pal={};mats={};objects=[]
for name,h,k in [('Sand','ffdaa2',.24),('Court','167690',.24),('Ink','211535',.09),('Gold','ffb247',1.6),('Snow','fff8ee',1.2),('Wave','30faff',2),('Berry','ff1667',2),('Lilac','995aff',1.55),('Wood','864047',.3),('Rind','c87355',.3),('Palm','077569',.4),('Mint','40d99b',.4),('Grape','672bbb',.85),('Orchid','c338d9',1),('Peach','ff7760',1.25)]:
 c=[(i/255)**2.2 for i in bytes.fromhex(h)];m=bpy.data.materials.new('NY_'+name);m.diffuse_color=(*c,1);pal[m.name]=c+[k];mats[name]=m
json.dump(pal,open('palette.json','w'),indent=2)
def frame(i):
 global P,X,Y
 P=r[i];Y=(r[(i+1)%len(r)]-r[i-1]).normalized();X=Y.cross(Z)
def pt(x,y,z):return P+x*X+y*Y+z*Z
vs=[];fs=[];ids=[]
def geo(v,f,c):
 n=len(vs);vs.extend(v);fs.extend([[n+i for i in t] for t in f]);ids.extend([c]*len(f))
def finish(name):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);keys=list(dict.fromkeys(ids));
 for k in keys:me.materials.append(mats[k])
 for f,k in zip(me.polygons,ids):f.material_index=keys.index(k)
 me.update();obj=bpy.data.objects.new(name,me);s.collection.objects.link(obj);objects.append(obj);vs.clear();fs.clear();ids.clear()
def tube(a,b,w,c,t=None,n=8):
 u=(b-a).normalized();v=u.orthogonal().normalized();q=u.cross(v);ring=[v*cos(tau*i/n)+q*sin(tau*i/n) for i in range(n)]
 geo([p+d*h for p,h in [(a,w),(b,t or w)] for d in ring],[list(reversed(range(n))),list(range(n,n*2))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],c)
def bulb(p,w,c):
 for j in [-1,1]:tube(p,p+Z*j*w,w,c,w*.22)
def box(x,y,z,w,d,h,c):
 geo([pt(x+i*w/2,y+j*d/2,z+k*h/2) for k in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
def star(x,y,z,w,c):
 for i in range(8):
  a=i*pi/4;tube(pt(x,y,z),pt(x,y,z)+w*(.6 if i%2 else 1)*(X*cos(a)+Z*sin(a)),w*.18,c,.012,4)

for i in range(1026,1098,3):
 frame(i);box(-23,0,-.67,25,4,1.14,'Sand');box(-13,0,.01,4,3.2,.13,'Rind')
for i in range(1030,1066,6):
 frame(i);c=['Berry','Wave','Gold'][i%5%3]
 for y in [-1.1,1.1]:
  for j in range(7):box(-19,y+(j-3)*.13,.48,1.9,.135,.09,c if j%2 else 'Snow')
  for sign in [-1,1]:
   for k in [-1,1]:box(-19+sign*.74,y+.37*k,.19,.08,.08,.55,'Wood')
   tube(pt(-18.25,y+sign*.42,.5),pt(-17.83,y+sign*.42,1.2),.05,'Wood')
  for j in range(6):box(-18.25+.075*j,y,.53+j*.12,.12,.86,.13,c if j%2 else 'Snow')
 tube(pt(-18,0,-.3),pt(-18,0,3),.055,'Wood')
 for j in range(12):
  a=pt(-18,0,3);v=[pt(-18+1.8*cos(tau*k/12),1.8*sin(tau*k/12),2.32) for k in [j,j+1]];geo([a]+v,[(0,1,2),(2,1,0)],c if j%2 else 'Snow')
for i in (1073,1089):
 frame(i);box(-25,0,.04,24,11,.18,'Court')
 for x in [-36.7,-31.4,-18.6,-13.3]:box(x,0,.14,.1,10.6,.03,'Snow')
 for y in [-5.3,-4.1,4.1,5.3]:box(-25,y,.14,23.5,.1,.03,'Snow')
 for y in [-5.4,5.4]:box(-25,y,.68,.09,.09,1.1,'Ink')
 for j in range(9):box(-25,0,.28+.11*j,.04,10.8,.04,'Snow' if j==8 else 'Ink')
frame(1052);tube(pt(-52,0,-6),pt(-52,0,.75),13,'Sand',8,32)
for x,y in [(-54,1),(-49,-2)]:
 a=pt(x,y,7);tube(pt(x+1,y,.6),a,.39,'Wood',.16)
 for j in range(10):
  d=X*cos(j*2.4)+Y*sin(j*2.4);tube(a,a+d*1.8+Z,.14,'Mint',.44);tube(a+d*1.8+Z,a+d*3.7-Z*.35,.44,'Palm',.02)
 for j in range(3):bulb(a+X*.4*cos(j*2.1)+Y*.4*sin(j*2.1)-Z*.36,.29,'Wood')
for j in range(17):
 a=pt(R(-48,-21),R(-24,24),R(6,13));
 for k in (-1,1):tube(a,a+X*k*.45+Z*.24,.06,'Snow');tube(a+X*k*.45+Z*.24,a+X*k*.88+Z*.1,.06,'Snow',.01)
frame(1051)
for side in [-1,1]:
 box(-27+side*4,0,.07,.09,16,.065,'Snow');box(-27,side*8,.07,8,.09,.065,'Snow')
 tube(pt(-27+side*4.4,0,0),pt(-27+side*4.4,0,2.7),.11,'Berry')
for j in range(9):box(-27,0,1.45+j*.127,8.8,.036,.055,'Snow' if j in (0,8) else 'Ink')
for j in range(45):box(-31.4+j*.2,0,1.96,.024,.03,1,'Ink')
for j in range(8):
 for k in range(12):
  def ball(a,b):return pt(-26+.59*cos(a)*cos(b),1+.59*sin(a)*cos(b),3.68+.59*sin(b))
  for h in range(3):
   a=(j*3+h)*tau/24;b=(k-6)*pi/12;geo([ball(a,b),ball(a+tau/24,b),ball(a+tau/24,b+pi/12),ball(a,b+pi/12)],[(0,1,2,3)],['Berry','Snow','Gold','Snow','Wave','Snow','Mint','Snow'][j])
for j,(x,y) in enumerate([(-26,1.4),(-29,5),(-28,-2),(-25,-5)]):
 shirt='Berry' if y>0 else 'Wave';skin=['Rind','Wood','Peach','Rind'][j];z=.38 if j==0 else 0
 tube(pt(x,y,z+.83),pt(x,y,z+1.44),.21,shirt,.27);bulb(pt(x,y,z+1.68),.23,skin);bulb(pt(x,y,z+1.83),.21,'Ink');tube(pt(x,y,z+1.78),pt(x,y,z+1.83),.24,shirt)
 for k in [-1,1]:
  tube(pt(x+k*.12,y,z+.92),pt(x+k*.38,y+k*.13,z+.08),.103,skin);tube(pt(x+k*.12,y,z+.93),pt(x+k*.23,y,z+.59),.145,'Ink');tube(pt(x+k*.2,y,z+1.37),pt(x+k*.39,y-copysign(.36,y),z+(2.16 if j in (0,2) else 1.05)),.082,skin)
finish('Lagoon')
bpy.ops.object.select_all(action='DESELECT')
for obj in objects:obj.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(pathlib.Path('Lagoon.fbx').resolve()),use_selection=True,axis_forward='-Y',axis_up='Z',use_triangles=True,add_leaf_bones=False)