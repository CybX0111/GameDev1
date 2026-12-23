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
for name,h,k in [('Ink','211535',.09),('Gold','ffb247',1.6),('Snow','fff8ee',1.2),('Wave','30faff',2),('Berry','ff1667',2),('Lilac','995aff',1.55),('Wood','864047',.3),('Rind','c87355',.3),('Palm','077569',.4),('Mint','40d99b',.4),('Grape','672bbb',.85),('Orchid','c338d9',1),('Peach','ff7760',1.25)]:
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
count=0
for i in range(1004,1218,7):
 frame(i)
 for x in [-R(10.8,14),-R(17,24)]:
  p=pt(x,0,-.65)
  if not hit(p).startswith('Pear') or min((p-q).length for q in r)<10:continue
  count+=1;h=R(6,12);lean=R(-2,2)*X+R(-1,1)*Y
  def stem(t):return p+Z*h*t+lean*(2*t-t*t)
  for j in range(18):
   a=stem(j/18);b=stem((j+1)/18);w=.32-j*.008;tube(a,b,w,'Wood',w*.85);tube(a,a+(b-a)*.17,w*1.04,'Rind',w)
   if j%2==0:bulb(a+w*(cos(j)*X+sin(j)*Y),.125,['Gold','Berry','Wave'][j%3])
  crown=stem(1)
  for j in range(12):
   a=j*2.4+i;u=cos(a)*X+sin(a)*Y;v=Z.cross(u);L=R(3,4.3)*(1-.033*j);lift=j*.18-1.3
   def rib(t):return crown+u*t*L+Z*(lift*t+4.5*t*(1-t))
   for k in range(8):
    t=k/8;b=rib(t);e=rib(t+.125);tube(b,e,.052,'Palm',.034,5)
    for sign in [-1,1]:
     w=.53*sin(pi*(t+.08))**.55;tip=e+v*sign*w+u*.24-Z*.24
     f=[b,e,tip,b+v*sign*w*.88+u*.21-Z*.21];f=f[::sign];geo(f+[p-Z*.032 for p in f],[(0,1,2),(0,2,3),(6,5,4),(7,6,4),(0,3,7,4),(3,2,6,7),(2,1,5,6),(1,0,4,5)],'Mint' if (j+sign)%3==0 else 'Palm')
  for j in range(3):bulb(crown+.32*(X*cos(j*2.1)+Y*sin(j*2.1))-Z*.26,.23,'Gold')
print('PALMS',count)
P=V((-318.64,-572.69,40));Y=(P-V((50,-200,40))).normalized();X=Y.cross(Z)
for j,k in enumerate(['Grape','Lilac','Orchid']):tube(pt(0,4-j,0),pt(0,3.4-j,0),66-7*j,k,n=96)
for j in range(16):
 z=-40+5*j;h=5-min(2.8,max(0,(7-j)*.42));a=[asin((z+t)/40) for t in [0,h]];ring=[pt(sign*40*cos(q),-4,40*sin(q)) for sign in [1,-1] for q in [a[0]+(a[1]-a[0])*k/8 for k in (range(9) if sign==1 else reversed(range(9)))]];geo(ring,[tuple(range(18))],['Orchid','Berry','Peach','Gold'][j//4])
for j in range(35):
 x=R(-145,145);z=R(-37,45);box(x,7,z,R(10,65),.6,R(.5,2.8),random.choice(['Grape','Lilac','Orchid']))
finish('Noel_Coast')
frame(0)
for j in [-1,1]:
 box(j*7.5,0,4,.88,.88,8.4,'Ink');box(j*7.5,-.46,4,.32,.08,8,'Berry');star(j*7.5,-.6,8.5,1.36,'Gold')
box(0,0,7.7,16,.7,2.55,'Ink')
for j in [-1,1]:box(0,-.37,7.7+j*1.17,16,.14,.13,'Gold')
for i in range(28):
 for j in range(4):
  if (i+j)%2:box((i-13.5)*.5,-.38,6.95+.5*j,.5,.1,.5,'Snow')
for i in range(-12,13):bulb(pt(i*.55,-.32,9.1),.135,'Berry' if i%2 else 'Wave')
finish('Noel_Finish')
for i,j,label in [(286,1,'VEGAS'),(425,-1,'NOEL')]:
 frame(i);P=pt(j*12,0,3.5);Y=(Y+X*j*.48).normalized();X=Y.cross(Z)
 for side in [-1,1]:
  box(side*2,0,-1,.48,.65,16,'Ink');box(side*2,-.36,3.5,.17,.12,7,'Wave')
 box(0,0,8,10,.6,4,'Ink');star(-2,-.4,10.8,1.8,'Berry');star(-2,-.68,10.8,1,'Gold')
 for side in [-1,1]:
  box(0,-.4,8+side*1.82,10,.1,.1,'Wave');box(side*4.88,-.4,8,.12,.1,3.7,'Wave')
  for k in range(-10,11):bulb(pt(k*.45,-.44,8+side*1.49),.11,'Gold')
 bpy.ops.object.text_add(location=pt(0,-.41,8));t=bpy.context.object;t.rotation_euler=(pi/2,0,atan2(X.y,X.x));t.data.body=label;t.data.align_x='CENTER';t.data.align_y='CENTER';t.data.extrude=.06;t.data.bevel_depth=.025;t.data.size=2.55;t.data.space_character=1.1;bpy.ops.object.convert(target='MESH');t=bpy.context.object;t.data.calc_loop_triangles();geo([t.matrix_world@v.co for v in t.data.vertices],[tuple(f.vertices) for f in t.data.loop_triangles],'Berry');bpy.data.objects.remove(t,do_unlink=True)
finish('Noel_Strip')
for side in [-1,1]:
 for i in range(758,985):
  frame(i);h=9.3+.00192*(i-870)**2;a=pt(side*8.32,0,h);b=pt(side*6.86,0,1.24)
  if i>758:tube(last,a,.075,'Gold');tube(rail,b,.055,'Wave' if i%16<12 else 'Lilac')
  if i%2==0:bulb(a,.22,'Snow' if i%6 else 'Berry')
  if i%8==0:
   tube(a,pt(side*8.32,0,0),.047,'Lilac');star(side*8.32,0,4,1,'Gold')
  last=a;rail=b
finish('Noel_Span')
bpy.ops.object.select_all(action='DESELECT')
for obj in objects:obj.select_set(True)
bpy.ops.export_scene.fbx(filepath=str(pathlib.Path('Noel.fbx').resolve()),use_selection=True,axis_forward='-Y',axis_up='Z',use_triangles=True,add_leaf_bones=False)
