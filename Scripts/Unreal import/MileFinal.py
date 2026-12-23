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
        world=name in ('world','Probe','Noel')
        palette=json.loads((STAGE.parent/'SourceArt/palette.json' if world else source/'racerpalette.json').read_text(encoding='utf-8-sig'))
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
racers='Santa Pip Frost Crumb Cedar Captain'.split()
build(location/'Karts',racers,folder)
build(location/'Strip',['world'],folder)
import unreal as u
from pathlib import Path
base=Path(__file__).resolve().parent
assert Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()==base
L=u.get_editor_subsystem(u.LevelEditorSubsystem);A=u.get_editor_subsystem(u.EditorActorSubsystem)
assert L.load_level('/Game/Spirit/NeonMile')
actors={a.get_actor_label():a for a in A.get_all_level_actors()}
assert actors['Neon Mile - Boulevard'].static_mesh_component.static_mesh.get_name()=='Neon'
folder='/Game/Spirit/Holiday/Meshes/'
def install(name):
 mesh=u.load_asset(folder+name);assert mesh,name
 a=actors[name];a.static_mesh_component.set_static_mesh(mesh);assert a.static_mesh_component.static_mesh==mesh
 u.log('MILE_OK '+name+' '+str(mesh.get_bounds()))
for n in racers+['world']:install(n)
assert L.save_current_level()
u.log('MILE_OK SAVED')
