"""Imports the widened track, fluffy Santa and polished wheel materials as new assets in /Game/Spirit/Wide.
Nothing already in the project is changed. festival.py swaps them in when the game starts."""
from pathlib import Path
import unreal as u,json,re
PROJECT=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve();EXP=PROJECT.parents[1]/'Assets/Exports for Unreal'
assert (EXP/'Wide/world.fbx').exists(),EXP
lib=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools();mel=u.MaterialEditingLibrary;P=u.MaterialProperty;ROOT='/Game/Spirit/Wide'
def save(o):assert lib.save_loaded_asset(o,False),o.get_path_name()
def material(name,c,rough,metal,cloth=False):
 path=ROOT+'/Materials/'+name
 m=lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset(name,ROOT+'/Materials',u.Material,u.MaterialFactoryNew())
 mel.delete_all_material_expressions(m);y=[0]
 def wire(value,prop):
  kind=u.MaterialExpressionConstant3Vector if isinstance(value,tuple) else u.MaterialExpressionConstant;n=mel.create_material_expression(m,kind,-450,y[0]);y[0]+=180
  n.set_editor_property('constant' if isinstance(value,tuple) else 'r',u.LinearColor(*value,1) if isinstance(value,tuple) else value);assert mel.connect_material_property(n,'',prop),(name,prop)
 if cloth:m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_CLOTH)
 wire(tuple(c[:3]),P.MP_BASE_COLOR);wire(tuple(x*c[3] for x in c[:3]),P.MP_EMISSIVE_COLOR);wire(rough,P.MP_ROUGHNESS);wire(metal,P.MP_METALLIC)
 if cloth:wire(tuple(min(1.,x*.6+.25) for x in c[:3]),P.MP_SUBSURFACE_COLOR);wire(.85,P.MP_CUSTOM_DATA0)
 save(m);return m
def bring(source,name,slots):
 opt=u.FbxImportUI()
 for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_materials=False,import_textures=False).items():opt.set_editor_property(k,v)
 for k,v in dict(combine_meshes=True,convert_scene=True,convert_scene_unit=True,force_front_x_axis=False,transform_vertex_to_absolute=True,auto_generate_collision=False,generate_lightmap_u_vs=False).items():opt.static_mesh_import_data.set_editor_property(k,v)
 t=u.AssetImportTask()
 for k,v in dict(filename=str(source),destination_path=ROOT+'/Meshes',destination_name=name,automated=True,replace_existing=True,replace_existing_settings=True,options=opt,factory=u.FbxFactory()).items():t.set_editor_property(k,v)
 tools.import_asset_tasks([t]);mesh=lib.load_asset(ROOT+'/Meshes/'+name);assert isinstance(mesh,u.StaticMesh),name
 for i,s in enumerate(mesh.get_editor_property('static_materials')):
  key=re.sub('[^a-z0-9]','',str(s.material_slot_name).lower());assert key in slots,(name,str(s.material_slot_name),sorted(slots));mesh.set_material(i,slots[key])
 save(mesh);b=mesh.get_bounds();u.log('WIDE_OK %s %s %s'%(name,b.origin,b.box_extent))
def slots(path):return shared|{re.sub('[^a-z0-9]','',str(s.material_slot_name).lower()):s.material_interface for s in lib.load_asset(path).get_editor_property('static_materials')}
# Colours an older mesh version did not list still have their material in the project.
shared={re.sub('[^a-z0-9]','',p.split('/')[-1].split('.')[0].removeprefix('M_W_').lower()):lib.load_asset(p) for p in lib.list_assets('/Game/Spirit/Holiday/Materials') if '/M_W_' in p}
pal=json.loads((EXP/'Karts/racerpalette.json').read_text(encoding='utf-8-sig'));pal.update(json.loads((EXP/'Wide/santapalette.json').read_text()));made={}
for k,c in pal.items():
 label='M_R_'+re.sub('[^a-zA-Z0-9_]','_',k);low=k.lower()
 if 'chrome' in low or 'nickel' in low:made[k]=material(label,[min(1,x*1.35) for x in c[:3]]+[c[3]],.12,1.)
 elif 'honey_gold' in low or 'honey gold' in low:made[k]=material(label,c,.18,1.)
 elif 'rubber' in low:made[k]=material(label,c,.55,0.)
 elif k in ('Santa_Fluff','Santa_Cream','Santa_Cranberry'):made[k]=material(label,c,.92,0.,True)
old=slots('/Game/Spirit/Holiday/Meshes/Santa');old.update({re.sub('[^a-z0-9]','',k.lower()):m for k,m in made.items() if k.startswith('Santa')});bring(EXP/'Wide/Santa.fbx','Santa',old)
for name,where in dict(Lagoon='Holiday',Noel='Holiday',Neon='Strip',world='Holiday').items():bring(EXP/('Wide/%s.fbx'%name),name,slots('/Game/Spirit/%s/Meshes/%s'%(where,name)))
# Read-only look at the map, to confirm what the game will swap.
assert u.get_editor_subsystem(u.LevelEditorSubsystem).load_level('/Game/Spirit/NeonMile')
for a in u.get_editor_subsystem(u.EditorActorSubsystem).get_all_level_actors():
 c=a.get_component_by_class(u.StaticMeshComponent)
 if c and c.static_mesh and '/Game/' in c.static_mesh.get_path_name():
  b=c.static_mesh.get_bounds();u.log('WIDE_MAP %s | %s | %s | overrides %d | %s %s'%(a.get_actor_label(),c.static_mesh.get_path_name(),c.get_editor_property('mobility'),len(c.get_editor_property('override_materials')),b.origin,b.box_extent))
u.log('WIDE_DONE')
