import bpy as B,math as m
from mathutils import Vector
from pathlib import Path
D=Path.cwd()
def mat(label,c,metal=0,glow=0):
 a=B.data.materials.new(n+' '+label);a.use_nodes=True;a.diffuse_color=(*c,1);s=a.node_tree.nodes.get('Principled BSDF').inputs
 for k,v in [('Base Color',(*c,1)),('Metallic',metal),('Roughness',.25),('Coat Weight',.38),('Emission Color',(*c,1)),('Emission Strength',glow)]:s[k].default_value=v
 return a
def part(label,pos,size,M,rot=(0,0,0),parent=None,ball=False):
 if ball:B.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=.5)
 else:B.ops.mesh.primitive_cube_add(size=1)
 a=B.context.object;a.name=n+' '+label;a.parent=parent or car;a.location=pos;a.rotation_euler=rot;a.scale=size;a.data.materials.append(M)
 if ball:
  for f in a.data.polygons:f.use_smooth=True
 else:
  q=a.modifiers.new('Soft corners','BEVEL');q.width=.11;q.segments=3
for p in sorted((D/'Copies').glob('*.blend')):
 n=p.stem;B.ops.wm.open_mainfile(filepath=str(p),use_scripts=False);S=B.context.scene;B.context.preferences.filepaths.save_version=0
 car,rider=[next(a for a in S.objects if a.name.startswith(t)) for t in ('Chassis','Rider')];car.rotation_euler.z=rider.rotation_euler.z=0
 paint,c,accent=dict(Captain=('Cobalt',(.012,.065,.65),(1,.49,.045)),Santa=('Cranberry',(.72,.009,.023),(1,.79,.44)),Pip=('Lime',(.25,.75,.009),(.67,1,.09)),Cedar=('Cranberry',(.58,.006,.015),(1,.26,.024)),Crumb=('Honey gold',(.93,.33,.015),(1,.78,.3)),Frost=('Glacier',(.002,.24,.87),(.05,.9,1)))[n]
 body=mat('Candy enamel',c,.36);edge=mat('Pinstripe',accent,.44,.25);led=mat('Projector',accent,0,3);dark=mat('Graphite',(.012,.018,.033),.48);white=mat('Ice',(.85,.94,1),0,.65)
 for a in list(S.objects):
  if a.type=='MESH' and not a.parent:B.data.objects.remove(a,do_unlink=True);continue
  if a.type=='MESH':
   if a.data.users>1:a.data=a.data.copy()
   if a.active_material:
    M=a.active_material;a.data.materials.clear();a.data.materials.append(M);a.material_slots[0].link='DATA'
  if not a.active_material:continue
  x,y,z=a.location;t=a.active_material.name
  if a.parent==car and t==paint:a.active_material=body
  if t=='LED':a.active_material=led
  if a.parent==rider:
   if n=='Cedar' and y<-.7 and z>2.5 and abs(x)<.01:a.active_material=mat('Beacon',(1,.006,.009),0,1.8)
   if abs(abs(x)-.23)<.012 and abs(y+.52)<.015 and t in ('Cream','Chestnut'):a.rotation_euler.y=-m.copysign(.39,x);a.location.z-=.04
   if t=='Licorice' and abs(abs(x)-.22)<.01 and y<-.5 and z>2:a.scale*=1.18
 for h in (-1,1):
  if n in ('Captain','Santa'):
   part('Lamp housing',(.48*h,-1.25,1.1),(.49,.1,.23),dark,(0,-h*.18,0))
   for j in (-1,1):part('Twin beam',((.48+j*.098)*h,-1.311,1.1+j*.018),(.159,.055,.131),led,ball=True)
   for j in range(3):part('Fender slash',(.86*h,-1.19+j*.15,1.141-j*.014),(.49,.062,.021),edge,(-.09,0,h*.21))
  elif n in ('Crumb','Frost'):
   part('Hood piping',(h*.316,-.999,.756),(.033,1.01,.032),edge,(.48,0,0));part('Splitter',(h*.78,-1.56,.37),(.56,.035,.042),led)
   part('Wing endplate',(h*.917,1,1),(.055,.48,.225),body)
  else:
   part('MX brow',(h*.12,-.99,1.61),(.27,.09,.062),dark,(.29,-h*.31,0));part('Blade',(h*.145,-1.23,1.28),(.039,.51,.025),edge,(-.12,0,0))
   for j in range(3):part('Fork collar',(h*.21,-.958,1.39+j*.07),(.067,.077,.036),edge)
 if n in ('Crumb','Frost'):
  part('Crest',(0,-1.02,.793),(.49,.49,.062),body,(.48,0,0),ball=True)
  for j in range(3 if n=='Frost' else 2):
   from mathutils import Euler
   rot=(Euler((.48,0,0)).to_matrix()@Euler((0,0,j*m.pi/(3 if n=='Frost' else 2)+.785)).to_matrix()).to_euler();part('Snow star',(0,-1.043,.826),(.39,.042,.024),white,rot)
 B.context.view_layer.update();pts=[a.matrix_world@Vector(v) for a in S.objects if a.type=='MESH' for v in a.bound_box];top=max(v.z for v in pts)
 cam=S.camera;target=Vector((0,0,top*.49));cam.location=target+Vector((3.6,-10,2.7));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=top*1.21
 for a in S.objects:
  if a.type=='LIGHT':a.hide_render=True
 for i,(pos,col,power) in enumerate([((-3,-4,6),(1,.81,.65),550),((4,-3,4),(.6,.79,1),380),((1,3,5),(.6,.84,1),850)]):
  B.ops.object.light_add(type='AREA',location=pos);a=B.context.object;a.rotation_euler=(target-a.location).to_track_quat('-Z','Y').to_euler();a.data.energy=power;a.data.color=col;a.data.size=3
 S.render.engine='CYCLES';S.cycles.samples=5;S.cycles.use_denoising=True;S.cycles.max_bounces=3;S.render.threads_mode='FIXED';S.render.threads=2;S.render.resolution_x=S.render.resolution_y=512;S.render.resolution_percentage=100;S.render.film_transparent=True;S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA';S.render.filepath='//'+n+'.png';S.render.use_compositing=False
 B.ops.object.select_all(action='DESELECT');B.ops.wm.save_as_mainfile(filepath=str(D/(n+'.blend')));B.ops.export_scene.fbx(filepath=str(D/(n+'.fbx')),object_types={'MESH','EMPTY','OTHER'},bake_anim=False);B.ops.render.render(write_still=True)
