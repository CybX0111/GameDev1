import bpy as B,json,os,random
from math import *
from mathutils import Vector as V
random.seed(42);R=random.choice
B.ops.wm.read_factory_settings(use_empty=True);s=B.context.scene;s.unit_settings.system='METRIC';s.render.engine='CYCLES';s.cycles.samples=3;s.cycles.use_denoising=True;s.cycles.max_bounces=1
route=list(map(V,json.load(open('../route.json'))));verts=[];faces=[];ids=[];pal={};mats=[]
def mat(name,r,g,b,e):
 n='Vegas'+name;pal[n]=[r,g,b,e];m=B.data.materials.new(n);m.diffuse_color=(r,g,b,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=e;mats.append(m);return len(mats)-1
ink=mat('Ink',.012,.018,.057,.34);blue=mat('Cobalt',.012,.107,.36,.65);glass=mat('Lagoon',.018,.29,.54,.67);a=mat('Ice',.014,.91,1,3);p=mat('Rose',1,.009,.23,4);v=mat('Iris',.34,.035,1,3);g=mat('Fizz',1,.54,.15,3);w=mat('Pearl',1,.86,.62,3);i=mat('Ivory',.89,.68,.46,.6);t=mat('Spruce',.014,.34,.18,.44);l=mat('Mint',.02,1,.34,3);red=mat('Cherry',.55,.011,.075,.54);br=mat('Bronze',.35,.14,.05,.45)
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
def sign(m,text,x,y,z,width,height):
 c=B.data.curves.new('Type','FONT');c.body=text;c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=3;c.extrude=.014;o=B.data.objects.new('Type',c);s.collection.objects.link(o);B.context.view_layer.update();mesh=B.data.meshes.new_from_object(o.evaluated_get(B.context.evaluated_depsgraph_get()));b=min(width/o.dimensions.x,height/o.dimensions.y);add(m,[(x+b*f.co.x,y-b*f.co.z,z+b*f.co.y) for f in mesh.vertices],[list(f.vertices) for f in mesh.polygons]);B.data.objects.remove(o,do_unlink=True);B.data.meshes.remove(mesh)
def podium(name,c,b):
 box(ink,0,0,3,b,14,6.4);box(c,0,-7,3,b,.35,.22);sign(c,name,0,-7.2,4.65,b*.84,2.3)
 for x in range(-b//2+1,b//2,2):box(glass,x,-7,1.48,1.85,.1,2.7)
 for z in [5.99,6.3]:box(g,0,0,z,b+.4,14.5,.12)
 for x in [-5,5]:
  for y in [-8,-13]:rod(g,(x,y,0),(x,y,4),.28,.19)
 box(ink,0,-10.6,3.4,11,7,.48);box(c,0,-10.6,3.65,11.3,7.3,.16)
 for x in range(-10,11):rod(w,(x*.5,-14.2,3.1),(x*.5,-14.2,3.35),.12)
 for x in [-1,1]:
  for k in range(3):box(c,x*(b/2-1-k*.56),-7.23,4,.24,.24,8-k*1.3)
# electric double cutaway and six strings
site(884,1,35);podium('OVERDRIVE',p,32)
q=[(0,5),(6,5),(11,7),(14,11),(14.5,16),(13,20),(10,24),(9,28),(10,32),(10,36),(8,39),(7,39),(6,35),(4,34),(2,35),(2,61),(4,66),(3,72),(-3,69),(-2,61),(-2,36),(-4,36),(-6,39),(-7,45),(-9,45),(-11,41),(-11,36),(-9,29),(-10,25),(-14,19),(-15,14),(-13,9),(-8,6)];slab(red,q,-5,10)
for y in [-5.16,5.16]:
 for k,c in [(1,p),(.94,g)]:line(c,[(x*k,y,30+(z-30)*k) for x,z in q+[q[0]]],.23 if k==1 else .095)
for z in range(9,34,2):
 b=next(abs(x+(z-u)*(h-x)/(j-u)) for (x,u),(h,j) in zip(q,q[1:]) if u<=z<j)-1.5
 box(ink,0,-5.05,z,b*2,.14,1.44)
 for x in range(-int(b)+1,int(b)):box(R([v,blue,glass,p]),x,-5.14,z,.72,.08,.86)
box(ink,0,-5.34,46,3.7,.4,32)
for z in range(32,62,2):box(a,0,-5.6,z,3.55,.2,.12)
for z in [16,22,27]:box(ink,0,-5.42,z,6,.5,2);box(g,0,-5.71,z,5,.12,.52)
for j in range(6):
 x=(j-2.5)*.48;rod(w,(x,-5.87,16),(x,-5.87,65),.065);x=(-1)**j*4;rod(g,(0,0,63+j),(x,0,63+j),.35,.85)
# convex blue hotel
site(900,-1,36);podium('TIDAL',a,34)
for j in range(18):
 u=(j-9)*.085;h=u+.085
 def arc(r,f,z):return (r*sin(f),20-r*cos(f),z)
 def panel(m,z,H,r):
  Q=[arc(k,f,z) for k,f in [(r,u),(r,h),(16,h),(16,u)]];rings(m,Q,[(x,y,H) for x,y,_ in Q])
 panel(R([blue,glass]),5,49,27)
 for z in range(7,50,2):panel(a if z%10==9 else ink,z,z+(.13 if z%10==9 else .35),27.2)
 rod(a if j%6==0 else blue,arc(27,u,6),arc(27,u,50),.11)
 panel(blue,49,50,27);panel(a,50,50.32,27.3)
# paired wedding cake skyline
for J in [938,966]:
 site(J,1,34);podium('DUET',g,24)
 for z,H,b in [(6,36,23),(36,42,19),(42,46,14),(46,49,9)]:
  box(ink,0,0,(H+z)/2,b,12,H-z)
  for k in range(z+1,H,2):
   box(blue,0,0,k,b+.1,12.12,1.32)
   for x in range(-b//2+2,b//2):box(R([glass,glass,i,blue]),x,-6.1,k,.78,.12,1)
  for k in [H-.54,H]:box(g,0,0,k,b+.6,12.6,.19)
  for x in [-1,1]:box(v,x*b/2,-6,(H+z)/2,.36,.42,H-z)
 rod(g,(0,0,49),(0,0,56),.36,.03)
site(955,-1,40)
for j in range(4):
 def edge(k,z):return ((1-z/34)*17*(1 if k%4 in (1,2) else -1),(1-z/34)*17*(1 if k%4>=2 else -1),z)
 add(blue,[edge(j,0),edge(j+1,0),(0,0,34)],[(0,1,2)]);rod(a,edge(j,0),(0,0,34),.16)
 for k in range(1,17):
  rod(glass,edge(j,k*2),edge(j+1,k*2),.083);rod(glass,V(edge(j,0)).lerp(V(edge(j+1,0)),k/17),(0,0,34),.055)
rod(a,(0,0,34),(0,0,94),.58,.07,12);rod(w,(0,0,34),(0,0,38),1,.2)
site(844,-1,38);box(i,0,2,9,34,12,18)
for z in [1,6,11,16,18]:box(g,0,2,z,35,13,.26)
for x in range(-15,16,3):
 for z in [3,8,13]:box(blue,x,-4,z,1.55,.3,3.5)
 rod(i,(x,-9,1),(x,-9,15),.8,.58,12)
 for z in [1,1.6,14,14.6]:box(g if z in [1.6,14] else i,x,-9,z,1.87,1.87,.48)
for z in [0,.4,.8,15,15.5]:box(i,0,-7,z,36-z%1*2,9,.5)
slab(i,[(-18,15.6),(18,15.6),(0,23)],-11,9);slab(br,[(-14,16.4),(14,16.4),(0,22)],-11.15,.22);sign(g,'AURELIA',0,-11.4,18.2,13,2.4)
line(g,[(-18,-11,15.6),(0,-11,23),(18,-11,15.6)],.27)
for z,r,m in [(0,5,i),(.52,4.7,a),(1,1,i),(2,2.6,i),(2.5,2.3,a)]:rod(m,(0,-17,z),(0,-17,z+.52),r,r,24)
for j in range(12):line(a,[(4*k/10*cos(j*pi/6),-17+4*k/10*sin(j*pi/6),3+.43*k-.063*k*k) for k in range(11)],.077)
# promenade
for side,stop in [(1,985),(-1,985)]:
 for j in range(824,stop,10):
  if j in ([884,934,964] if side==1 else [834,844,854,894,904,954]):continue
  site(j,side,17);c=[a,p,v,g][(j//10+side)%4];H=R([5,6,7,8]);box(ink,0,0,H/2,9,6,H);box(R([red,blue,br]),0,-3,H/2,8.8,.2,H-.3)
  for x in [-3,-1,1,3]:box(glass,x,-3.13,1.45,1.8,.2,2.7)
  for x in [-4.22,4.22]:box(c,x,-3.25,H/2,.17,.3,H)
  for z in [3,H,H-.34]:box(c,0,0,z,9.25,6.7,.14)
  for k in range(15):
   x=(k-7)*.56;box(i if k%2 else red,x,-3.65,2.9,.55,1.23,.26);rod([g,p,l,w][k%4],(x,-4.28,2.71),(x,-4.28,2.94),.126)
  sign(c,'MINGO' if j==924 else ['ACE','JOY','24/7','LUCK','JAZZ','NOEL','SODA','GEMS','NOVA','WILD','BAR'][(j//10+side)%11],0,-3.3,(H+2.7)/2,7,1.48)
  if j==924 and side==1:
   start=len(verts);X*=.46;Y*=.46;O+=Y*(-4);H*=2.174
   def pink(q,r):line(p,[(x,-3.3,H+z) for x,z in q],r)
   pink([(-.5,0),(-.45,2.9)],.08);pink([(1,0),(.35,1.54),(1.4,1.74),(0,3)],.08);rod(p,(-1.8,-3.3,H+3.65),(.9,-3.3,H+2.95),.75,.04,12);pink([(-1.4,3.5),(-1.9,4),(-2,4.55),(-1.65,5.13),(-.7,5.8),(-.45,6.4),(-.76,6.93),(-1.48,7),(-1.9,6.6)],.21);pink([(-1.42,6.89),(-1.85,6.55)],.39);pink([(-1.9,6.6),(-2.35,6.1)],.13)
   for idx in range(start,len(verts)):verts[idx]=(*verts[idx][:2],verts[idx][2]*.46)
   assert len(verts)-start>100
   site(j,side,12.8)
   for x in [-3,3]:
    box(br,x,0,.4,2.5,1,.8)
    for k in range(16):
     u=k*2.4;dx=cos(u);dy=sin(u);C=V((x,0,.8));M=C+V((dx*.67,dy*.46,.54));A=V((-dy*.27,dx*.27,0));add(t if k%2 else glass,[C,M+A,M+V((0,0,.23)),M-A,C+V((dx*1.27,dy*.8,.72+k%4*.27))],[(0,2,1),(0,3,2),(1,2,4),(2,3,4)])
     if k%3==0:rod(p,M,M+V((0,0,.32)),.04,.13)
  site(j,side,12.8);x=3;h=R([7,8,9]);rod(br,(x,0,0),(x,0,h),.23,.14)
  for k in range(13):rod([p,g,l][k%3],(x,0,k*.49+.2),(x,0,k*.49+.32),.24)
  for k in range(9):
   u=k*tau/9;D=V((cos(u),sin(u),0));A=V((-sin(u),cos(u),0));C=V((x,0,h));M=C+1.28*D+V((0,0,1 if k%2 else .42));add(t,[C,M+.44*A,M+V((0,0,.29)),M-.44*A,C+2.38*D-V((0,0,k%3*.48))],[(0,2,1),(0,3,2),(1,2,4),(2,3,4)]);rod(l,C,M,.035)
mesh=B.data.meshes.new('MidnightStrip');mesh.from_pydata(verts,[],faces);mesh.materials.clear()
for m in mats:mesh.materials.append(m)
mesh.polygons.foreach_set('material_index',ids);mesh.validate();mesh.update();obj=B.data.objects.new('MidnightStrip',mesh);s.collection.objects.link(obj);obj.select_set(True);B.context.view_layer.objects.active=obj
json.dump(pal,open('racerpalette.json','w'),indent=1);B.ops.export_scene.fbx(filepath=os.path.abspath('Neon.fbx'),object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,apply_scale_options='FBX_SCALE_UNITS')
s.world=B.data.worlds.new('Indigo');s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.004,.006,.027,1);B.ops.object.camera_add(location=(58,168,93));cam=s.camera=B.context.object;cam.rotation_euler=(V((119,-50,28))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.lens=38;cam.data.clip_end=1000;s.render.resolution_x=1280;s.render.resolution_y=800;s.render.resolution_percentage=100;s.render.filepath=os.path.abspath('preview.png');s.render.use_compositing=True
ng=B.data.node_groups.new('Halation','CompositorNodeTree');s.compositing_node_group=ng;ng.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor');src=ng.nodes.new('CompositorNodeRLayers');gl=ng.nodes.new('CompositorNodeGlare');gl.inputs.get('Type') and setattr(gl.inputs['Type'],'default_value','Fog Glow');out=ng.nodes.new('NodeGroupOutput');ng.links.new(src.outputs[0],gl.inputs[0]);ng.links.new(gl.outputs[0],out.inputs[0]);B.context.preferences.filepaths.save_version=0;B.ops.wm.save_as_mainfile(filepath=os.path.abspath('Neon.blend'));B.ops.render.render(write_still=True)
