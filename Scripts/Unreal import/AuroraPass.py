from pathlib import Path
import unreal as u,json,math,random
base=Path(__file__).resolve().parent
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==base
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);lib=u.EditorAssetLibrary
V=u.Vector;R=u.Rotator;C=u.LinearColor
m='/Game/Spirit/AuroraRun'
assert not lib.does_asset_exist(m)
assert L.load_level('/Game/Spirit/NeonMile')
actors={a.get_actor_label():a for a in A.get_all_level_actors()}
route=json.loads((base/'Content/Python/route.json').read_text())
def spawn(cls,label,p,rot=R()):
 a=A.spawn_actor_from_class(cls,p,rot);a.set_actor_label(label);a.set_editor_property('tags',[label]);return a
def shape(n,p,scale,mat,mesh='Cube',rot=R()):
 a=spawn(u.StaticMeshActor,n,p,rot);c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(u.load_asset('/Engine/BasicShapes/'+mesh));c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_cast_shadow(False);c.set_material(0,mat);a.set_actor_scale3d(V(*scale));return a
mel=u.MaterialEditingLibrary
sky=lib.load_asset('/Game/Spirit/Aurora/M_Twilight') if lib.does_asset_exist('/Game/Spirit/Aurora/M_Twilight') else u.AssetToolsHelpers.get_asset_tools().create_asset('M_Twilight','/Game/Spirit/Aurora',u.Material,u.MaterialFactoryNew())
mel.delete_all_material_expressions(sky);sky.set_editor_property('two_sided',True);sky.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT)
def node(cls,x,y,**kw):
 o=mel.create_material_expression(sky,getattr(u,'MaterialExpression'+cls),x,y)
 for k,v in kw.items():o.set_editor_property(k,v)
 return o
def wire(src,dst,key):assert mel.connect_material_expressions(src,'',dst,key)
cam=node('CameraVectorWS',-1300,200);up=node('Constant3Vector',-1300,400,constant=C(0,0,-1,1));dot=node('DotProduct',-1050,300);wire(cam,dot,'A');wire(up,dot,'B')
color=node('Constant3Vector',-1100,-200,constant=C(1.6,.33,.16,1))
for i,(mult,col) in enumerate([(6,(.29,.065,.49)),(1.7,(.009,.013,.095))]):
 x=-760+340*i;k=node('Multiply',x,350,const_b=mult);wire(dot,k,'A');sat=node('Saturate',x,520);wire(k,sat,'');mix=node('LinearInterpolate',x,0);wire(color,mix,'A');wire(node('Constant3Vector',x,180,constant=C(*col,1)),mix,'B');wire(sat,mix,'Alpha');color=mix
assert mel.connect_material_property(color,'',u.MaterialProperty.MP_EMISSIVE_COLOR);assert lib.save_loaded_asset(sky,False)
shape('Cranberry twilight',V(),(2400,)*3,sky,'Sphere')
fog=actors['Dusk'].get_component_by_class(u.ExponentialHeightFogComponent);fog.set_editor_property('fog_density',.006);fog.set_editor_property('fog_inscattering_luminance',C(.16,.085,.32,1));fog.set_editor_property('fog_cutoff_distance',90000.)
for j,col in enumerate([(.84,.88,1),(1,.43,.26)]):actors['Moon'+str(j)].get_component_by_class(u.DirectionalLightComponent).set_light_color(C(*col,1))
def mat(n):return u.load_asset('/Game/Spirit/Materials/M_W_'+n)
white=mat('Powder');dark=mat('Jet');gold=mat('Champagne');ice=mat('Ice');rose=mat('Rose')
x,y,z=route[0];dx,dy,_=route[1];yaw=math.atan2(y-dy,dx-x);f=V(math.cos(yaw),math.sin(yaw),0);side=V(-math.sin(yaw),math.cos(yaw),0);origin=V(x*100,-y*100,z*100);rot=R(yaw=math.degrees(yaw))
for i in range(16):
 for j in range(2):shape('Grid_%d_%d'%(i,j),origin+side*((i-7.5)*65)+f*((j-.5)*65)+V(0,0,4),(.65,.65,.035),white if (i+j)%2 else dark,'Cube',rot)
for k in [-1,1]:
 for j in range(12):shape('Peppermint%d_%d'%(k,j),origin+side*(k*611)+V(0,0,30+60*j),(.6,.6,.6),white if j%2 else rose,'Cylinder')
for i in range(31):
 q=i/15-1;shape('Festoon%d'%i,origin+side*(q*610)+V(0,0,620+100*q*q),(.24,)*3,[gold,ice,rose][i%3],'Sphere')
for i in range(0,len(route)-1,48):
 x,y,z=route[i];a=spawn(u.PointLight,'Glow%d'%i,V(x*100,-y*100,z*100+540));c=a.get_component_by_class(u.PointLightComponent);c.set_mobility(u.ComponentMobility.MOVABLE);c.set_cast_shadows(False);c.set_attenuation_radius(1370);c.set_light_color(C(*[(1,.36,.08),(.18,.54,1),(1,.045,.32),(.4,.12,1)][i//48%4],1));c.set_intensity(2400)
for i in range(48):shape('Flurry%d'%i,origin+V(0,0,1500+i),(.045,)*3,white if i%5 else gold,'Sphere')
assert L.save_current_level_as(m) if hasattr(L,'save_current_level_as') else u.EditorLoadingAndSavingUtils.save_map(u.get_editor_subsystem(u.UnrealEditorSubsystem).get_editor_world(),m)
u.log('AURORA_PASS_OK')
