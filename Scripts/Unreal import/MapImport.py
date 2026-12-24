"""Imports the Christmas map, moving things, mitten karts, water, stars and sounds as new assets under /Game/Spirit/Wide.
Nothing that was already in the project is changed. The game swaps them in when it starts."""
from pathlib import Path
import unreal as u,json,re,time
PROJECT=Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve();HOME=PROJECT.parents[1];EXP=HOME/'Assets/Exports for Unreal/Wide'
lib=u.EditorAssetLibrary;tools=u.AssetToolsHelpers.get_asset_tools();mel=u.MaterialEditingLibrary;P=u.MaterialProperty;ROOT='/Game/Spirit/Wide'
clean=lambda n:re.sub('[^a-z0-9]','',re.sub(r'( part)?(\.\d+)?$','',str(n)).lower())
def save(o):
 """Save, trying again for a while if another program is holding the file. An open Unreal editor never lets go: close it first."""
 for wait in (0,1,2,4,8):
  if wait:u.SystemLibrary.collect_garbage();time.sleep(wait)
  if lib.save_loaded_asset(o,False):return
 raise RuntimeError('could not save '+o.get_path_name())
def new(name,folder):
 path=folder+'/'+name;m=lib.load_asset(path) if lib.does_asset_exist(path) else tools.create_asset(name,folder,u.Material,u.MaterialFactoryNew());mel.delete_all_material_expressions(m);return m
def node(m,kind,y=0,**k):
 n=mel.create_material_expression(m,kind,-600,y)
 for a,b in k.items():n.set_editor_property(a,b)
 return n
def flat(name,c,glow,rough=.4,metal=0.):
 m=new(name,ROOT+'/Materials')
 for i,(v,prop) in enumerate(((u.LinearColor(*c,1),P.MP_BASE_COLOR),(u.LinearColor(*glow,1),P.MP_EMISSIVE_COLOR),(rough,P.MP_ROUGHNESS),(metal,P.MP_METALLIC))):
  n=node(m,u.MaterialExpressionConstant3Vector,i*180,constant=v) if isinstance(v,u.LinearColor) else node(m,u.MaterialExpressionConstant,i*180,r=v);assert mel.connect_material_property(n,'',prop)
 mel.recompile_material(m);save(m);return m
def custom(m,code,kind,y,**inputs):
 n=node(m,u.MaterialExpressionCustom,y);n.set_editor_property('code',code);n.set_editor_property('output_type',kind);pins=[]
 for k in inputs:c=u.CustomInput();c.set_editor_property('input_name',k);pins.append(c)
 n.set_editor_property('inputs',pins)
 for k,s in inputs.items():assert mel.connect_material_expressions(s,'',n,k),k
 return n
F1,F3=u.CustomMaterialOutputType.CMOT_FLOAT1,u.CustomMaterialOutputType.CMOT_FLOAT3
# Six rolling waves. The same sums move the surface, tilt its light and place the foam. holiday_world.py uses the first three to float the boats.
WAVES="""float2 p=Pos.xy/100.0;float h=0;float2 g=0;float fade=saturate((540-max(abs(p.x),abs(p.y)))/140);
const float4 w[6]={float4(.115,.043,.17,.9),float4(-.071,.152,.12,1.15),float4(.21,-.17,.07,1.6),float4(.63,.38,.022,2.3),float4(-.47,.83,.018,2.7),float4(1.31,-.92,.009,3.9)};
for(int i=0;i<6;i++){float q=dot(p,w[i].xy)+T*w[i].w;h+=sin(q)*w[i].z;g+=cos(q)*w[i].z*w[i].xy;}
"""
def water():
 m=new('M_Water',ROOT+'/Materials');m.set_editor_property('tangent_space_normal',False);t=node(m,u.MaterialExpressionTime,0)
 pos=node(m,u.MaterialExpressionLocalPosition,200) if hasattr(u,'MaterialExpressionLocalPosition') else node(m,u.MaterialExpressionWorldPosition,200);print('WATER position node',type(pos).__name__)
 k=dict(Pos=pos,T=t)
 for y,(prop,kind,code) in enumerate(((P.MP_WORLD_POSITION_OFFSET,F3,WAVES+'return float3(0,0,h*100*fade);'),
  (P.MP_NORMAL,F3,WAVES+"""float2 r=0;const float4 s[4]={float4(2.7,1.9,.030,3.1),float4(-3.6,2.4,.022,3.7),float4(5.1,-4.3,.014,4.6),float4(-1.7,-4.9,.020,4.1)};
for(int j=0;j<4;j++){float q=dot(p+g*1.5,s[j].xy)+T*s[j].w;r+=cos(q)*s[j].z*s[j].xy*.55;}
return normalize(float3(-(g*1.6+r),1));"""),
  (P.MP_BASE_COLOR,F3,WAVES+"""float crest=smoothstep(.02,.36,h);float2 f=p*.9+g*3+float2(T*.22,-T*.16);float n=sin(f.x*1.7+sin(f.y*2.3))*sin(f.y*1.9+sin(f.x*1.3));float foam=smoothstep(.22,.40,h)*smoothstep(.25,.85,n)*fade;
return lerp(lerp(float3(.004,.030,.055),float3(.012,.15,.19),crest),float3(.75,.88,.95),foam*.55);"""),
  (P.MP_EMISSIVE_COLOR,F3,WAVES+'return float3(.002,.018,.030)+float3(.004,.05,.07)*smoothstep(.05,.36,h);'),
  (P.MP_ROUGHNESS,F1,'return .09;'),(P.MP_SPECULAR,F1,'return .6;'))):
  n=custom(m,code,kind,400+y*200,**(k if 'WAVES' or code else {}));assert mel.connect_material_property(n,'',prop),prop
 mel.recompile_material(m);save(m);return m
def stars(k,c,power):
 m=new('M_Star%d'%k,ROOT+'/Materials');m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);t=node(m,u.MaterialExpressionTime);pos=node(m,u.MaterialExpressionLocalPosition,200) if hasattr(u,'MaterialExpressionLocalPosition') else node(m,u.MaterialExpressionWorldPosition,200)
 # Every star keeps its own rhythm, taken from where it hangs.
 n=custom(m,'float3 c=floor(Pos/900.0);float a=frac(sin(dot(c,float3(12.99,78.23,37.72)))*43758.5);float tw=.5+.5*sin(T*(1.1+2.6*a)+a*40+%d);return float3(%f,%f,%f)*%f*(.55+2.2*tw*tw*tw);'%(k,*c,power),F3,400,Pos=pos,T=t);assert mel.connect_material_property(n,'',P.MP_EMISSIVE_COLOR);mel.recompile_material(m);save(m);return m
def smoke():
 """Soft puffs: solid in the middle, fading out at the edge. The game turns Fade down as each puff grows."""
 m=new('M_Smoke',ROOT+'/Materials');m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);m.set_editor_property('blend_mode',u.BlendMode.BLEND_TRANSLUCENT)
 n=node(m,u.MaterialExpressionPixelNormalWS);v=node(m,u.MaterialExpressionCameraVectorWS,200);f=node(m,u.MaterialExpressionScalarParameter,400,parameter_name='Fade',default_value=0.)
 assert mel.connect_material_property(custom(m,'return saturate(Fade)*pow(saturate(dot(normalize(N),normalize(V))),1.7);',F1,300,N=n,V=v,Fade=f),'',P.MP_OPACITY);assert mel.connect_material_property(custom(m,'float up=.5+.5*normalize(N).z;return lerp(float3(.30,.30,.42),float3(.95,.90,.92),up);',F3,600,N=n),'',P.MP_EMISSIVE_COLOR);mel.recompile_material(m);save(m);return m
def toy(name,c):
 """A colour that stays itself under the bright pink and gold track lights, with its own soft shading."""
 m=new(name,ROOT+'/Materials');m.set_editor_property('shading_model',u.MaterialShadingModel.MSM_UNLIT);n=node(m,u.MaterialExpressionPixelNormalWS);v=node(m,u.MaterialExpressionCameraVectorWS,200)
 code='float3 n=normalize(N);float l=.62+.30*n.z+.16*dot(n,normalize(float3(.6,.8,.1)));float rim=pow(1-saturate(dot(n,normalize(V))),4);return float3(%g,%g,%g)*l+rim*.10;'%tuple(c)
 assert mel.connect_material_property(custom(m,code,F3,300,N=n,V=v),'',P.MP_EMISSIVE_COLOR);mel.recompile_material(m);save(m);return m
def bring(jobs,folder):
 """Import many FBX files in one go. Returns the names that were new or changed."""
 tasks=[];names=set()
 for source,name in jobs:
  done=PROJECT/('Content'+folder.removeprefix('/Game')+'/'+name+'.uasset')
  if done.exists() and done.stat().st_mtime>Path(source).stat().st_mtime:continue # already up to date
  opt=u.FbxImportUI()
  for k,v in dict(automated_import_should_detect_type=False,mesh_type_to_import=u.FBXImportType.FBXIT_STATIC_MESH,import_as_skeletal=False,import_materials=False,import_textures=False).items():opt.set_editor_property(k,v)
  for k,v in dict(combine_meshes=True,convert_scene=True,convert_scene_unit=True,force_front_x_axis=False,transform_vertex_to_absolute=True,auto_generate_collision=False,generate_lightmap_u_vs=False).items():opt.static_mesh_import_data.set_editor_property(k,v)
  t=u.AssetImportTask()
  for k,v in dict(filename=str(source),destination_path=folder,destination_name=name,automated=True,replace_existing=True,replace_existing_settings=True,options=opt,factory=u.FbxFactory()).items():t.set_editor_property(k,v)
  tasks.append(t);names.add(name)
 tools.import_asset_tasks(tasks);u.log('IMPORTED %s'%sorted(names));return names
def dress(name,folder,slots,special=None):
 mesh=lib.load_asset(folder+'/'+name);assert isinstance(mesh,u.StaticMesh),name
 for i,s in enumerate(mesh.get_editor_property('static_materials')):
  key=clean(s.material_slot_name);m=special or slots.get(key);assert m,(name,str(s.material_slot_name));mesh.set_material(i,m)
 save(mesh);b=mesh.get_bounds();u.log('MAP_OK %s %s %s'%(name,b.origin,b.box_extent))
def have(path):return {clean(s.material_slot_name):s.material_interface for s in lib.load_asset(path).get_editor_property('static_materials') if s.material_interface}
STEP=u.SystemLibrary.get_command_line();which=next((x for x in ('sounds','karts','map') if 'step='+x in STEP),'all')
if which in ('sounds','all'):
 tasks=[]
 for f in sorted((HOME/'Audio/Game').glob('*.wav'))+sorted((HOME/'Audio/Playlist').glob('*.wav')):
  t=u.AssetImportTask()
  for k,v in dict(filename=str(f),destination_path=ROOT+('/Songs' if f.parent.name=='Playlist' else '/Sound'),destination_name=f.stem,automated=True,replace_existing=True).items():t.set_editor_property(k,v)
  tasks.append(t)
 tools.import_asset_tasks(tasks);n=0
 for p in lib.list_assets(ROOT+'/Sound')+lib.list_assets(ROOT+'/Songs'):
  s=lib.load_asset(p)
  if isinstance(s,u.SoundWave):
   loop=s.get_name().startswith(('Engine','DriftLoop','Chuff','RaveLoop'));s.set_editor_property('looping',loop)
   if loop:s.set_editor_property('virtualization_mode',u.VirtualizationMode.PLAY_WHEN_SILENT)
   save(s);n+=1
 u.log('SOUNDS_OK %d'%n)
if which in ('karts','all'):
 names='Santa Pip Frost Crumb Cedar Captain'.split();fresh=bring([(EXP/('Karts/%s.fbx'%n),n) for n in names],ROOT+'/Karts')
 for k,c in json.loads((EXP/'racerlooks.json').read_text()).items():flat('M_R_'+k,c[:3],[q*c[3] for q in c[:3]],.8)
 for n in sorted(fresh):
  slots=have('/Game/Spirit/Holiday/Meshes/'+n);slots.update(have(ROOT+'/Meshes/Santa') if n=='Santa' else {})
  for p in lib.list_assets(ROOT+'/Materials'):
   q=p.split('/')[-1].split('.')[0]
   if q.startswith('M_R_'+n+'_'):slots[clean(q[4:])]=lib.load_asset(p)
  for a,b in ((n+'Honeygold','CaptainHoneygold'),(n+'Nickel','CaptainNickel')):
   if clean(a) not in slots:slots[clean(a)]=lib.load_asset(ROOT+'/Materials/M_R_Captain_'+('Nickel' if 'Nickel' in a else 'Honey_gold'))
  dress(n,ROOT+'/Karts',slots)
 u.log('KARTS_OK')
if which in ('map','all'):
 slots={clean(p.split('/')[-1].split('.')[0].removeprefix('M_W_')):lib.load_asset(p) for p in lib.list_assets('/Game/Spirit/Holiday/Materials')+lib.list_assets('/Game/Spirit/Materials') if '/M_W_' in p}
 for n in ('world','Noel','Lagoon','Neon'):slots.update(have(ROOT+'/Meshes/'+n))
 pal=json.loads((EXP/'Map/palette.json').read_text());made=[]
 for k,c in pal.items():
  if clean(k) in slots:continue
  q='M_X_'+re.sub('[^A-Za-z0-9]','_',k);old=ROOT+'/Materials/'+q
  if lib.does_asset_exist(old):slots[clean(k)]=lib.load_asset(old);continue
  slots[clean(k)]=flat(q,[min(1,x) for x in c[:3]],[x*c[6] for x in c[3:6]]);made.append(k)
 for k,c in (('Gift_Blue',(.045,.25,.66)),('Gift_Red',(.80,.006,.015))):slots[clean(k)]=toy('M_'+k,c)
 u.log('MAP_COLOURS made %s'%made);data=json.loads((PROJECT/'Content/Python/movers.json').read_text());big=['world','Noel','Lagoon','Neon'];small=['Water','Sleigh','Gift','GiftShard']+[i['name'] for i in data['items']];folder=ROOT+'/Map';fresh=bring([(EXP/('Map/%s.fbx'%n),n) for n in big+small],folder)
 sky=lambda i:[stars(k,c,p) for k,(c,p) in enumerate((((1,.70,.36),7),((1,.92,.75),10),((1,.66,.62),6.5),((.74,.80,1),8))) if k==i][0]
 for n in [n for n in big+small if n in fresh]:dress(n,folder,slots,water() if n=='Water' else sky(int(n[-1])) if n.startswith('Starlight') else None)
 # The moving pieces live in their own small level, which the game streams in.
 les=u.get_editor_subsystem(u.LevelEditorSubsystem);eas=u.get_editor_subsystem(u.EditorActorSubsystem);path=ROOT+'/Movers'
 if lib.does_asset_exist(path):assert les.load_level(path);[eas.destroy_actor(a) for a in eas.get_all_level_actors() if isinstance(a,(u.StaticMeshActor,u.TextRenderActor))]
 else:assert les.new_level(path)
 def put(mesh,tag,p,yaw=0.,m=None):
  a=eas.spawn_actor_from_class(u.StaticMeshActor,u.Vector(*p),u.Rotator(yaw=yaw));c=a.static_mesh_component;c.set_mobility(u.ComponentMobility.MOVABLE);c.set_static_mesh(mesh);c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION);a.set_actor_label(tag);a.set_editor_property('tags',['Holiday','HW_'+tag])
  if m:c.set_material(0,m)
  if tag.startswith(('Star','Beam','Trail','Puff','Water')):c.set_cast_shadow(False)
 away=(0,0,-9000);ball=u.load_asset('/Engine/BasicShapes/Sphere');tube=u.load_asset('/Engine/BasicShapes/Cylinder');glow=lambda n:u.load_asset('/Game/Spirit/Materials/M_W_'+n);n=0
 put(lib.load_asset(folder+'/Water'),'Water',(0,0,-492));put(lib.load_asset(folder+'/Sleigh'),'Sleigh',away)
 for i in data['items']:x,y,z=i['pivot'];put(lib.load_asset(folder+'/'+i['name']),i['name'],(x*100,-y*100,z*100),-i['turn']*57.29578)
 puff=smoke()
 for k in range(3):put(lib.load_asset(folder+'/Gift'),'Gift%d'%k,away)
 for k in range(36):put(lib.load_asset(folder+'/GiftShard'),'Shard%02d'%k,away,m=glow('Stars') if k%6==5 else slots['giftred'] if k%3==2 else None)
 for t in ('express','steam'):
  for k in range(16 if t=='steam' else 10):put(ball,'Puff_%s%d'%(t,k),away,m=puff)
 for k,q in enumerate(('Rose','Ice','Amethyst','Amber')):put(tube,'Beam%d'%k,away,m=glow(q))
 for k in range(14):put(ball,'Trail%d'%k,away,m=glow('Stars'))
 a=eas.spawn_actor_from_class(u.TextRenderActor,u.Vector(*away));c=a.get_component_by_class(u.TextRenderComponent);c.set_mobility(u.ComponentMobility.MOVABLE);c.set_horizontal_alignment(u.HorizTextAligment.EHTA_CENTER);c.set_text('');a.set_actor_label('SpeedPanel');a.set_editor_property('tags',['Holiday','HW_SpeedPanel'])
 assert les.save_current_level();u.log('MOVERS_LEVEL %d actors'%len(eas.get_all_level_actors()));u.log('MAP_DONE')
