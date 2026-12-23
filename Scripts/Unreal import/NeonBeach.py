from pathlib import Path
import unreal as u
import json,re

STAGE=Path(__file__).resolve().parent
assets=u.EditorAssetLibrary
tools=u.AssetToolsHelpers.get_asset_tools()
mel=u.MaterialEditingLibrary

def save(obj):
    if not assets.save_loaded_asset(obj,False):
        raise RuntimeError(obj.get_path_name())

def material(folder,name,values):
    path=folder+'/'+name
    m=assets.load_asset(path) if assets.does_asset_exist(path) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew())
    mel.delete_all_material_expressions(m)
    r,g,b,strength=values
    for y,k,prop in [(0,1,u.MaterialProperty.MP_BASE_COLOR),(320,strength,u.MaterialProperty.MP_EMISSIVE_COLOR)]:
        node=mel.create_material_expression(m,u.MaterialExpressionConstant3Vector,-450,y)
        node.set_editor_property('constant',u.LinearColor(r*k,g*k,b*k,1))
        if not mel.connect_material_property(node,'',prop):
            raise RuntimeError(path)
    metal=any(k in name.lower() for k in ('gold','nickel','chrome','steel','brass','copper'))
    matte=any(k in name.lower() for k in ('rubber','biscuit','snow','powder','skin','peach','cream','velvet'))
    for j,(prop,value) in enumerate([(u.MaterialProperty.MP_ROUGHNESS,.28 if metal else .77 if matte else .43),(u.MaterialProperty.MP_METALLIC,.76 if metal else 0.)]):
        node=mel.create_material_expression(m,u.MaterialExpressionConstant,-340,640+j*160);node.set_editor_property('r',value);assert mel.connect_material_property(node,'',prop)
    # Save the graph for compilation on first load with a renderer.
    if '-nullrhi' not in u.SystemLibrary.get_command_line().lower():
        mel.recompile_material(m)
    save(m)
    return m

def build(source,names,root='/Game/Spirit'):
    if Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()!=STAGE.resolve():
        raise RuntimeError('Stage only')
    cache={}
    for name in names:
        world=name in ('world','Probe','Noel','Lagoon')
        palette=json.loads((source/('palette.json' if world else 'racerpalette.json')).read_text(encoding='utf-8-sig'))
        keys={re.sub(r'[^a-z0-9]','',k.lower()):k for k in palette}
        opt=u.FbxImportUI()
        opt.automated_import_should_detect_type=False
        opt.mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH
        opt.import_as_skeletal=False
        opt.import_materials=False
        opt.import_textures=False
        data=opt.static_mesh_import_data
        for key,val in dict(combine_meshes=True,convert_scene=True,convert_scene_unit=True,force_front_x_axis=False,transform_vertex_to_absolute=True,auto_generate_collision=False,generate_lightmap_u_vs=False).items():
            data.set_editor_property(key,val)
        t=u.AssetImportTask()
        t.filename=str(source/(name+'.fbx'))
        t.destination_path=root+'/Meshes'
        t.destination_name=name
        t.automated=True
        t.replace_existing=True
        t.replace_existing_settings=True
        t.options=opt
        t.factory=u.FbxFactory()
        tools.import_asset_tasks([t])
        meshes=[x for x in t.get_objects() if isinstance(x,u.StaticMesh)]
        if len(meshes)!=1 or meshes[0].get_name()!=name:
            raise RuntimeError(str(t.imported_object_paths))
        mesh=meshes[0]
        for i,slot in enumerate(mesh.get_editor_property('static_materials')):
            raw=str(slot.material_slot_name)
            key=raw if raw in palette else keys[re.sub(r'[^a-z0-9]','',raw.lower())]
            label=('M_W_' if world else 'M_R_')+re.sub(r'[^a-zA-Z0-9_]','_',key)
            if label not in cache:
                cache[label]=material(root+'/Materials',label,palette[key])
            mesh.set_material(i,cache[label])
        save(mesh)
        u.log('IMPORTED '+mesh.get_path_name()+' '+str(mesh.get_bounds()))


location=STAGE.parent/'2026-12-21'
folder='/Game/Spirit/Holiday'
build(location/'Beach',['Lagoon'],folder)
from pathlib import Path
import unreal as u,json,math,random
base=Path(__file__).resolve().parent
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==base
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem);lib=u.EditorAssetLibrary
V=u.Vector;R=u.Rotator;C=u.LinearColor
m='/Game/Spirit/AuroraRun'

assert L.load_level('/Game/Spirit/NeonMile')
actors={a.get_actor_label():a for a in A.get_all_level_actors()}
route=json.loads((base/'Content/Python/route.json').read_text())
def spawn(cls,label,p,rot=R()):
 if label in actors:return actors[label]
 a=A.spawn_actor_from_class(cls,p,rot);a.set_actor_label(label);a.set_editor_property('tags',[label]);return a
def shape(n,p,scale,mat,mesh='Cube',rot=R()):
 a=spawn(u.StaticMeshActor,n,p,rot);c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(u.load_asset('/Engine/BasicShapes/'+mesh));c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_cast_shadow(False);c.set_material(0,mat);a.set_actor_scale3d(V(*scale));return a
sky=u.load_asset('/Game/Spirit/Aurora/M_Twilight');assert sky
shape('Cranberry twilight',V(),(2400,)*3,sky,'Sphere')
fog=actors['Dusk'].get_component_by_class(u.ExponentialHeightFogComponent);fog.set_editor_property('fog_density',.006);fog.set_editor_property('fog_inscattering_luminance',C(.16,.085,.32,1));fog.set_editor_property('fog_cutoff_distance',90000.)
for j,col in enumerate([(.84,.88,1),(1,.43,.26)]):actors['Moon'+str(j)].get_component_by_class(u.DirectionalLightComponent).set_light_color(C(*col,1))
def mat(n):return u.load_asset('/Game/Spirit/Materials/M_W_'+n)
white=mat('Powder');dark=mat('Jet');gold=mat('Champagne');ice=mat('Ice');rose=mat('Rose')
x,y,z=route[0];dx,dy,_=route[1];yaw=math.atan2(y-dy,dx-x);f=V(math.cos(yaw),math.sin(yaw),0);side=V(-math.sin(yaw),math.cos(yaw),0);origin=V(x*100,-y*100,z*100);rot=R(yaw=math.degrees(yaw))
for i in range(16):
 for j in range(2):shape('Grid_%d_%d'%(i,j),origin+side*((i-7.5)*65)+f*((j-.5)*65)+V(0,0,4),(.65,.65,.035),white if (i+j)%2 else dark,'Cube',rot)
for i in range(0,len(route)-1,48):
 x,y,z=route[i];a=spawn(u.PointLight,'Glow%d'%i,V(x*100,-y*100,z*100+540));c=a.get_component_by_class(u.PointLightComponent);c.set_mobility(u.ComponentMobility.MOVABLE);c.set_cast_shadows(False);c.set_attenuation_radius(1370);c.set_light_color(C(*[(1,.36,.08),(.18,.54,1),(1,.045,.32),(.4,.12,1)][i//48%4],1));c.set_intensity(2400)
for i in range(48):shape('Flurry%d'%i,origin+V(0,0,1500+i),(.045,)*3,white if i%5 else gold,'Sphere')

for name in ['Noel','Lagoon']:
 mesh=u.load_asset('/Game/Spirit/Holiday/Meshes/'+name);assert mesh
 a=spawn(u.StaticMeshActor,name,V());c=a.static_mesh_component;c.set_static_mesh(mesh);c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);c.set_cast_shadow(False)
for j,surface in enumerate(['Champagne','Silver','Brass']):
 shape('Podium'+str(j),V(0,0,-5000-j*300),(4,4,1),mat(surface),'Cylinder')
assert actors['Neon Mile - Boulevard'].static_mesh_component.static_mesh.get_name()=='Neon'
assert L.save_current_level()
u.log('MILE_OK SAVED')
