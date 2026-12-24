"""Lays the Christmas map out in one folder, adds the casino roads and exports it all for Unreal.

blender -b --factory-startup -P christmas_map.py -- <project folder> build
blender -b --factory-startup -P christmas_map.py -- <project folder> train          (run once after build)
blender -b --factory-startup -P christmas_map.py -- <project folder> export <world|Noel|Lagoon|Neon|movers> [name ...]
build  reads  Assets/Blender track/Track Parts.blend (never changed), writes Assets/Blender track/Christmas Map.blend
export reads  Assets/Blender track/Christmas Map.blend, writes Assets/Exports for Unreal/Wide/Map/
Move things in Christmas Map.blend, save, then run export and Scripts/Unreal import/MapImport.py to see it in the game.
"""
import bpy,json,sys,random,numpy as np
from math import *
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];ROOT=Path(a[0]);OUT=ROOT/'Assets/Exports for Unreal/Wide/Map';FILE=ROOT/'Assets/Blender track/Christmas Map.blend'
P=np.array(json.load(open(ROOT/'Game/Unreal/Content/Python/route.json')))[:,:2];N=len(P);P=sum(w*np.roll(P,-k,0) for k,w in ((-2,.0625),(-1,.25),(0,.375),(1,.25),(2,.0625)))
T=np.roll(P,-2,0)-np.roll(P,2,0);T/=np.linalg.norm(T,axis=1)[:,None];RT=np.c_[T[:,1],-T[:,0]]
def road(q):
 q=np.atleast_2d(q)[:,:2];d=np.linalg.norm(q[:,None]-P[None],axis=2);i=d.argmin(1);return d[np.arange(len(q)),i],i
def co(o):
 n=len(o.data.vertices);v=np.empty(n*3);o.data.vertices.foreach_get('co',v);M=np.array(o.matrix_world);return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def loose(o):
 """Part number per vertex, with each part's box and material."""
 n=len(o.data.vertices);e=np.empty(len(o.data.edges)*2,'i');o.data.edges.foreach_get('vertices',e);e=e.reshape(-1,2);l=np.arange(n)
 while len(e):
  m=np.minimum(l[e[:,0]],l[e[:,1]]);k=l.copy();np.minimum.at(k,e[:,0],m);np.minimum.at(k,e[:,1],m);k=k[k]
  if (k==l).all():break
  l=k
 u,p=np.unique(l,return_inverse=True);v=co(o);lo=np.full((len(u),3),1e9);hi=-lo;np.minimum.at(lo,p,v);np.maximum.at(hi,p,v);f=o.data.polygons;s=np.empty(len(f),'i');f.foreach_get('loop_start',s);li=np.empty(len(o.data.loops),'i');o.data.loops.foreach_get('vertex_index',li);mi=np.empty(len(f),'i');f.foreach_get('material_index',mi);mat=np.zeros(len(u),int);mat[p[li[s]]]=mi;return p,lo,hi,mat
def mat(k,like=None):
 n=k+' part';return bpy.data.materials.get(n) or bpy.data.materials[like+' part']
class Build:
 def __init__(s,name):s.name=name;s.v=[];s.f=[];s.m=[]
 def add(s,v,f,m):k=len(s.v);s.v+=[tuple(map(float,x)) for x in v];s.f+=[tuple(k+i for i in q) for q in f];s.m+=[m]*len(f)
 def box(s,c,size,m,yaw=0.):
  x,y,z=[q/2 for q in size];p=[(i*x,j*y,k*z) for k in (-1,1) for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))];C,S=cos(yaw),sin(yaw);s.add([(c[0]+i*C-j*S,c[1]+i*S+j*C,c[2]+k) for i,j,k in p],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 def post(s,c,r,h,m,n=8,top=None):
  t=r if top is None else top;s.add([(c[0]+q*cos(tau*i/n),c[1]+q*sin(tau*i/n),c[2]+z) for z,q in ((0,r),(h,t)) for i in range(n)],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(2*n-1,n-1,-1))[::-1]],m)
 def ball(s,c,r,m,n=8,h=5):
  s.add([(c[0]+r*sin(pi*i/h)*cos(tau*j/n),c[1]+r*sin(pi*i/h)*sin(tau*j/n),c[2]+r*cos(pi*i/h)) for i in range(h+1) for j in range(n)],[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(h) for j in range(n)],m)
 def ribbon(s,path,side,x0,x1,z0,z1,m,closed=False):
  """A solid strip that follows a path, between two sideways distances and two heights above it."""
  n=len(path);v=[]
  for p,q in zip(path,side):
   for x,z in ((x0,z0),(x1,z0),(x1,z1),(x0,z1)):v.append((p[0]+q[0]*x,p[1]+q[1]*x,p[2]+z))
  f=[(i*4+k,((i+1)%n)*4+k,((i+1)%n)*4+(k+1)%4,i*4+(k+1)%4) for i in range(n if closed else n-1) for k in range(4)]
  if not closed:f+=[(0,1,2,3),((n-1)*4+3,(n-1)*4+2,(n-1)*4+1,(n-1)*4)]
  s.add(v,f,m)
 def finish(s,col):
  import bmesh
  me=bpy.data.meshes.new(s.name);me.from_pydata(s.v,[],s.f);keys=list(dict.fromkeys(s.m))
  for k in keys:me.materials.append(mat(k))
  me.polygons.foreach_set('material_index',[keys.index(k) for k in s.m]);b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free();o=bpy.data.objects.new(s.name,me);col.objects.link(o);return o
def resample(p,step,closed=False):
 p=np.array(p,float);q=np.vstack([p,p[:1]]) if closed else p;d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];n=max(3,int(round(d[-1]/step)));t=np.linspace(0,d[-1],n+1)[:n if closed else n+1];return np.stack([np.interp(t,d,q[:,k]) for k in range(q.shape[1])],1),d[-1]
def sides(p,closed=False):
 d=(np.roll(p,-1,0)-np.roll(p,1,0)) if closed else np.gradient(p,axis=0);d=d[:,:2]/np.linalg.norm(d[:,:2],axis=1)[:,None];return np.c_[d[:,1],-d[:,0]],np.arctan2(d[:,1],d[:,0])
WATER=-5.
def avenue(b,path,w,closed=False,rails=(1,1),arches=True,lamps=11.):
 """Raised casino road: asphalt, stone kerbs, light strips, balustrade, lamps and an arcade of arches down to the water."""
 p,L=resample(path,1.1,closed);r,yaw=sides(p,closed);h=w/2
 b.ribbon(p,r,-h,h,-.7,0,'Granite',closed);b.ribbon(p,r,-h+.42,h-.42,0,.025,'Jet',closed)
 for s in (-1,1):
  x=sorted((s*h,s*(h-.42)));b.ribbon(p,r,*x,0,.14,'Limestone',closed);x=sorted((s*(h-.42),s*(h-.52)));b.ribbon(p,r,*x,.02,.17,'Stars',closed);x=sorted((s*h,s*(h+.09)));b.ribbon(p,r,*x,-.4,-.24,'Champagne',closed)
 for i in range(0,len(p)-1,4):b.ribbon(p[i:i+2],r[i:i+2],-.07,.07,.02,.04,'Champagne')
 for s,on in zip((-1,1),rails):
  if not on:continue
  x=s*(h-.17);b.ribbon(p,r,x-.09,x+.09,.86,.99,'Champagne',closed)
  for i in range(0,len(p)):
   c=(p[i,0]+r[i,0]*x,p[i,1]+r[i,1]*x,p[i,2]+.12)
   if i%5:b.post(c,.055,.76,'Limestone',5,.04)
   else:b.box((c[0],c[1],c[2]+.46),(.34,.34,.98),'Limestone',yaw[i]);b.ball((c[0],c[1],c[2]+1.08),.17,'Stars',7,4)
  k=max(4,int(lamps/1.1))
  for i in range(k//2,len(p),k):
   c=(p[i,0]+r[i,0]*x,p[i,1]+r[i,1]*x,p[i,2]+.1);b.post(c,.16,.5,'Brass',8,.09);b.post(c,.07,3.7,'Brass',7,.05)
   for q in (-1,1):
    e=(c[0]-r[i,0]*s*.35+cos(yaw[i])*q*.42,c[1]-r[i,1]*s*.35+sin(yaw[i])*q*.42,c[2]+3.45);b.ribbon([(c[0],c[1],c[2]+3.3),(e[0],e[1],e[2]-.12)],[r[i]]*2,-.035,.035,0,.07,'Brass');b.ball(e,.2,'Stars',8,5)
   b.ball((c[0],c[1],c[2]+3.85),.14,'Champagne',7,4)
 if arches:
  span=8;n=len(p)
  for i in range(0,n if closed else n-1,span):
   idx=[(i+j)%n if closed else min(n-1,i+j) for j in range(span+1)]
   if not closed and i+span>n-1 or closed and i+span>n:continue
   for s in (-1,1):
    x=s*(h-.05);top=[(p[j,0]+r[j,0]*x,p[j,1]+r[j,1]*x,p[j,2]-.65) for j in idx];low=[]
    for k,q in enumerate(top):
     f=(k/span-.5)*2;low.append((q[0],q[1],WATER+(q[2]-.45-WATER)*sqrt(max(0,1-(f/.86)**2)) if abs(f)<.86 else WATER-.6))
    m=span+1;b.add(top+low,[(k,k+1,m+k+1,m+k) for k in range(span)],'Limestone');b.ribbon([(x0,y0,max(z0,WATER)) for x0,y0,z0 in low[1:-1]],[r[j] for j in idx[1:-1]],-.1*s if s<0 else 0,0 if s<0 else .1,-.06,.1,'Champagne')
   j=idx[0];b.box((p[j,0],p[j,1],(p[j,2]-.65+WATER-.6)/2),(1.15,w-.05,p[j,2]-.05-WATER),'Limestone',yaw[j])
 return p,r,yaw
def gateway(b,c,yaw,w,h=6.2):
 """Twin columns and a lit arch over the road."""
 X=(-sin(yaw),cos(yaw))
 for s in (-1,1):
  q=(c[0]+X[0]*s*w/2,c[1]+X[1]*s*w/2,c[2]);b.box((q[0],q[1],q[2]+.45),(1.1,1.1,.9),'Limestone',yaw);b.post((q[0],q[1],q[2]+.9),.38,h-1.9,'Limestone',12,.31);b.box((q[0],q[1],q[2]+h-.85),(.95,.95,.35),'Champagne',yaw);b.ball((q[0],q[1],q[2]+h-.28),.34,'Stars',10,6)
 for r,m,t in ((w/2,'Champagne',.2),(w/2-.3,'Stars',.07)):
  arc=[(c[0]+X[0]*r*cos(q),c[1]+X[1]*r*cos(q),c[2]+h-.9+r*.62*sin(q)) for q in np.linspace(0,pi,19)];d=(cos(yaw),sin(yaw));b.ribbon(arc,[d]*19,-t,t,-t,t,m)
 b.ball((c[0],c[1],c[2]+h-.9+w*.31+.35),.42,'Stars',10,6)
def bridge(b,p,q,w,rise):
 n=max(8,int(np.linalg.norm(np.subtract(q,p)[:2])/1.1));path=[(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,p[2]+(q[2]-p[2])*t+rise*sin(pi*t)) for t in np.linspace(0,1,n+1)];avenue(b,path,w,arches=False,lamps=9)
def outline(corners,grow,radius):
 """Rounded rectangle road around a casino plaza."""
 c=np.array(corners);m=c.mean(0);u=(c[1]-c[0])/np.linalg.norm(c[1]-c[0]);v=np.array([-u[1],u[0]]);hu=abs((c-m)@u).max()+grow;hv=abs((c-m)@v).max()+grow;out=[]
 for su,sv,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
  for q in np.radians(np.linspace(a0,a0+90,9)):out.append(m+u*(su*(hu-radius)+radius*cos(q))+v*(sv*(hv-radius)+radius*sin(q)))
 return np.array(out),m,u,v,hu,hv

def build():
 bpy.ops.wm.open_mainfile(filepath=str(ROOT/'Assets/Blender track/Track Parts.blend'));D=bpy.data.objects;bpy.context.view_layer.update();S=bpy.context.scene
 # ---- trees back from the road
 trees=[o for o in bpy.data.collections['08 Christmas trees'].objects if o.name not in ('Tree 0471','Tree 0000')];spot={};shape={}
 for o in trees:
  v=co(o);q=v[v[:,2]<.6][:,:2] if (v[:,2]<.6).any() else v[:,:2];shape[o]=q[::max(1,len(q)//160)];spot[o]=(q.min(0)+q.max(0))/2
 start={o:spot[o].copy() for o in trees};before=[road(shape[o])[0].min() for o in trees];move={o:np.zeros(2) for o in trees}
 for o in trees:
  want=13.4 if max(np.ptp(shape[o],axis=0))<16 else 12.4
  for _ in range(24):
   d,i=road(shape[o]+move[o]);k=d.argmin()
   if d[k]>=want:break
   away=(shape[o][k]+move[o]-P[i[k]]);step=away/np.linalg.norm(away)*.35
   if road(shape[o]+move[o]+step)[0].min()<=d[k]+.02:break
   move[o]+=step
  spot[o]=spot[o]+move[o]
 after=[road(shape[o]+move[o])[0].min() for o in trees];print('TREES %d nearest to the centre line %.1f -> %.1f m, average %.1f -> %.1f'%(len(trees),min(before),min(after),np.mean(before),np.mean(after)))
 # ---- one tower was stuck to the Statue of Liberty; give it back its own island
 import bmesh
 def split(o,pick,name):
  new=o.copy();new.data=o.data.copy();new.name=name;bpy.data.collections['07 Skyscrapers'].objects.link(new)
  for q,gone in ((o,pick),(new,~pick)):
   b=bmesh.new();b.from_mesh(q.data);b.faces.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.faces[i] for i in np.flatnonzero(gone)],context='FACES');b.to_mesh(q.data);b.free()
  return new
 st=D['Statue'];p,lo,hi,mi=loose(st);names=[m.name.split(' part')[0] for m in st.data.materials];c=(lo+hi)/2;sz=hi-lo;core=next(i for i in range(len(c)) if names[mi[i]].startswith('Jade') and sz[i,0]>10);x=c[core,:2];tower=(abs(c[:,:2]-x).max(1)<8.2);bits=[split(st,tower[p[[f.vertices[0] for f in st.data.polygons]]],'Skyscraper 0034')]
 for o in [o for q in bpy.data.collections if q.name[:2] in ('11','13') for o in q.objects if o.type=='MESH' and o.name not in ('Sea 0','Tidal swell')]:
  v=co(o)
  if (np.linalg.norm(v[:,:2]-x,axis=1)<16).sum()<20:continue
  p,lo,hi,_=loose(o);c2=(lo+hi)/2;ok=(np.linalg.norm(c2[:,:2]-x,axis=1)<4)&((hi-lo)[:,0]>24)&((hi-lo)[:,0]<34)
  if ok.any():print('ISLAND base from',o.name,int(ok.sum()));bits.append(split(o,ok[p[[f.vertices[0] for f in o.data.polygons]]],'Island base'))
 for o in bpy.data.objects:o.select_set(o in bits)
 bpy.context.view_layer.objects.active=bits[0];bpy.ops.object.join();bpy.context.view_layer.update();print('STATUE freed from its tower at',x.round(1),int(tower.sum()),'pieces; island now',np.ptp(co(D['Skyscraper 0034']),axis=0).round(1))
 # ---- islands: clear of the statue, of each other, of the casinos and their new roads
 towers=[D['Skyscraper %04d'%n] for n in (19,22,24,25,26,27,28,29,30,31,32,33,34,35,38,39,40,41,42,43,44,45,46,47,48,49)];pos=np.array([np.r_[(co(o)[:,:2].min(0)+co(o)[:,:2].max(0))/2] for o in towers]);home=pos.copy();R=np.array([17.5 if o.name.endswith('0035') else 15.3 for o in towers]);statue=np.r_[(co(D['Statue'])[:,:2].min(0)+co(D['Statue'])[:,:2].max(0))/2]
 fixed=[(spot[o],max(np.ptp(shape[o],axis=0))/2) for o in trees]+[((co(D[n])[:,:2].min(0)+co(D[n])[:,:2].max(0))/2,r) for n,r in (('Skyscraper 0021',19),('Skyscraper 0036',19),('Skyscraper 0037',9))]
 casinos=[]
 for k in range(5):
  o=D['Plaza Neon building %03d'%k];v=co(o);v=v[v[:,2]>v[:,2].mean()][:,:2];m=v.mean(0);v=v[np.argsort(np.arctan2(*(v-m).T[::-1]))];casinos.append((k,v))
 rings=[outline(v,3.4,5.) for k,v in casinos];inside=lambda s,q:road(q)[1]
 def penalty(i,q,pos,skip=()):
  """How deep an island sits inside anything it should clear, and which way is out."""
  push=np.zeros(2);deep=0.
  def off(c,need):
   nonlocal push,deep
   d=q-c;l=np.linalg.norm(d)+1e-6
   if l<need:push=push+d/l*(need-l);deep=max(deep,need-l)
  for j in range(len(pos)):
   if j!=i and j not in skip:off(pos[j],R[i]+R[j]+1.2)
  off(statue,R[i]+34)
  for c,r in fixed:off(c,R[i]+r*.82)
  d,k=road(q);off(P[k[0]],R[i]+11.5)
  for _,m,u,v,hu,hv in rings:
   x,y=(q-m)@u,(q-m)@v;cx,cy=np.clip(x,-hu,hu),np.clip(y,-hv,hv);off(m+u*cx+v*cy if (cx,cy)!=(x,y) else m,R[i]+4.2 if (cx,cy)!=(x,y) else R[i]+max(hu,hv))
  return push,deep
 side0=[np.sign((home[i]-P[road(home[i])[1][0]])@RT[road(home[i])[1][0]]) for i in range(len(towers))]
 slots=[np.array((x,y)) for x,y in ((236,2),(246,-36),(252,-76),(250,-118),(240,-160),(276,-18),(284,-58),(288,-98),(280,-140),(226,38))];moved=[]
 rnd=random.Random(3)
 while True:
  live=[i for i in range(len(towers)) if i not in moved];q=pos.copy()
  for it in range(900):
   worst=0
   for i in live:
    p,d=penalty(i,q[i],q,moved);worst=max(worst,d)
    if d>.05:
     n=q[i]+p*.32+np.array([rnd.uniform(-.1,.1),rnd.uniform(-.1,.1)]);k=road(n)[1][0]
     if np.sign((n-P[k])@RT[k])==side0[i]:q[i]=n
    else:q[i]+=(home[i]-q[i])*.004
   if worst<.35 and it>60:break
  bad=[(penalty(i,q[i],q,moved)[1],i) for i in live];d,i=max(bad)
  if d<1.2 or len(moved)>=len(slots):pos=q;break
  # Too crowded: the infield tower nearest the statue moves out to the skyline behind Vegas.
  crowd=[i for _,i in bad if side0[i]==side0[bad[0][1]] or _>.4];i=min((np.linalg.norm(home[i]-statue)+(0 if penalty(i,q[i],q,moved)[1]>.4 else 60),i) for i in live)[1];moved.append(i)
 for k,i in enumerate(moved):pos[i]=slots[k]
 lap=[(towers[i].name,towers[j].name) for i in range(len(towers)) for j in range(i) if np.linalg.norm(pos[i]-pos[j])<R[i]+R[j]-.2];print('ISLANDS overlapping before',sum(np.linalg.norm(home[i]-home[j])<R[i]+R[j]-.2 for i in range(len(towers)) for j in range(i)),'after',len(lap),lap[:5]);print('BEHIND VEGAS',[towers[i].name for i in moved],'worst squeeze %.2f'%max(penalty(i,pos[i],pos)[1] for i in range(len(towers))));print('STATUE nearest tower %.1f -> %.1f m (island edge)'%(min(np.linalg.norm(home-statue,axis=1)-R),min(np.linalg.norm(pos-statue,axis=1)-R)))
 # ---- small things travel with the island or tree they stand on
 anchors=[(home[i],R[i],pos[i]-home[i]) for i in range(len(towers))]+[(start[o],max(np.ptp(shape[o],axis=0))/2+.4,move[o]) for o in trees];carried=0
 for o in list(bpy.data.collections['13 Small props'].objects)+list(bpy.data.collections['13 Big props'].objects):
  if max(o.dimensions)>60 and 'bits' not in o.name and 'Small' not in o.name:continue
  p,lo,hi,_=loose(o);c=((lo+hi)/2)[:,:2];step=np.zeros((len(c),2));best=np.full(len(c),1e9);low=lo[:,2]<30
  for q,r,m in anchors:
   d=np.linalg.norm(c-q,axis=1);w=(d<r)&(d/r<best)&low;step[w]=m;best[w]=(d/r)[w]
  if abs(step).max()>.01:
   carried+=int((abs(step).max(1)>.01).sum());M=np.array(o.matrix_world)[:3,:3];v=np.empty(len(p)*3);o.data.vertices.foreach_get('co',v);v=v.reshape(-1,3)+np.c_[step[p],np.zeros(len(p))]@np.linalg.inv(M).T;o.data.vertices.foreach_set('co',v.ravel());o.data.update()
 for i,o in enumerate(towers):o.location.x+=pos[i][0]-home[i][0];o.location.y+=pos[i][1]-home[i][1]
 for o in trees:o.location.x+=move[o][0];o.location.y+=move[o][1]
 print('CARRIED small parts',carried)
 # ---- casino roads
 new=bpy.data.collections.new('22 Casino roads and bridges');S.collection.children.link(new);bpy.context.view_layer.update()
 stall=np.vstack([co(o) for o in bpy.data.collections['10 Neon strip'].objects if o.name.startswith('Stall')]+[co(o) for o in bpy.data.collections['21 Lantern promenade'].objects if o.name.startswith('Plaza Stall')]);sd,si=road(stall);ss=np.sign(((stall[:,:2]-P[si])*RT[si]).sum(1));cas=np.vstack([v for k,v in casinos for v in [np.array([v[i]+(v[(i+1)%4]-v[i])*t for i in range(4) for t in np.linspace(0,1,30)])]]);cd,ci=road(cas);cs=np.sign(((cas-P[ci])*RT[ci]).sum(1));W=4.6;lane={}
 for s,label in ((1,'infield'),(-1,'seaside')):
  idx=np.arange(812,992);back=np.array([sd[(ss==s)&(abs(si-i)<3)].max(initial=17.5) for i in idx]);front=np.array([cd[(cs==s)&(abs(ci-i)<3)].min(initial=40) for i in idx]);want=np.array([back[max(0,i-9):i+10].max() for i in range(len(idx))])+.5+W/2;k=np.hanning(31);k/=k.sum();want=np.convolve(np.pad(want,15,'edge'),k,'valid');print('BOULEVARD',label,'behind stalls %.1f-%.1f, casinos from %.1f, road centre %.1f-%.1f'%(back.min(),back.max(),front.min(),want.min(),want.max()));lane[s]=(idx,want,[np.r_[P[i]+RT[i]*s*w,.10] for i,w in zip(idx,want)])
 for s,label in ((1,'infield'),(-1,'seaside')):
  idx,want,_=lane[s];spot=lambda i:np.r_[P[int(i)]+RT[int(i)]*s*float(np.interp(i,idx,want)),.1];turns=[]
  for (k,v),(path,m,u,vv,hu,hv) in zip(casinos,rings):
   i=road(m)[1][0]
   if np.sign((m-P[i])@RT[i])!=s:continue
   # The half of the outline that runs behind the casino, in driving direction.
   q,_=resample(np.c_[path,np.full(len(path),.1)],1.1,True);d,j=road(q);lat=d;front=(np.abs(vv@RT[i])>np.abs(u@RT[i]));ax,h=(vv,hv) if front else (u,hu);far=((q[:,:2]-m)@ax)*np.sign(ax@RT[i])*s;keep=far>-h+(11. if h>13 else 7.);st=int(np.flatnonzero(keep&~np.roll(keep,1))[0]);q=np.roll(q,-st,0);n=int(np.roll(keep,-st).argmin());q=q[:n]
   if road(q[0])[1][0]>road(q[-1])[1][0]:q=q[::-1]
   turns.append((int(road(q[0])[1][0]),int(road(q[-1])[1][0]),k,q))
  turns.sort(key=lambda t:t[0]);line=[];at=idx[0]
  for i0,i1,k,q in turns:
   if not line or i0-at>45:line+=[spot(i) for i in range(at,i0-7)]
   line+=list(q);at=max(i1+8,at)
  line+=[spot(i) for i in range(at,idx[-1])];line,_=resample(np.array(line),1.1)
  k=np.hanning(9);k/=k.sum()
  for _ in range(2):line=np.stack([np.convolve(np.pad(line[:,c],4,'edge'),k,'valid') for c in range(3)],1)
  b=Build('Casino road '+label);p,r,yaw=avenue(b,line,4.6)
  gates=[4,len(p)-5]+[int(np.linalg.norm(p-q[len(q)//2],axis=1).argmin()) for *_,q in turns]
  for j in gates:gateway(b,p[j],yaw[j],5.9,6.2)
  b.finish(new);hit=0
  for k,v in casinos:
   m=v.mean(0);e=[(v[i],v[(i+1)%4]) for i in range(4)];ins=np.ones(len(p),bool)
   for x,y in e:n=np.array([-(y-x)[1],(y-x)[0]]);n=n*np.sign((m-x)@n);ins&=((p[:,:2]-x)@n)/np.linalg.norm(n)>-1.9
   hit+=int(ins.sum())
  shop=stall[ss==s];gap=min(np.linalg.norm(shop[k:k+4000,None,:2]-p[None,:,:2],axis=2).min() for k in range(0,len(shop),4000));print('CASINO ROAD',label,'%.0f m, casinos passed %d, spots touching a casino %d, nearest shop %.1f m from the centre line'%(len(p)*1.1,len(turns),hit,gap))
 # Lit rim on each tower island, and arched bridges between neighbours.
 links=[]
 b=Build('Island rims and bridges')
 for i in range(len(towers)):
  if R[i]>16:continue
  q=[(pos[i][0]+14.2*cos(t),pos[i][1]+14.2*sin(t),.06) for t in np.linspace(0,tau,49)[:-1]];q=np.array(q);r,yaw=sides(q,True);b.ribbon(q,r,-.45,.45,-.5,.1,'Limestone',True);b.ribbon(q,r,.3,.42,.1,.2,'Stars',True)
  for j in range(0,48,4):b.box((q[j,0],q[j,1],.42),(.3,.3,.7),'Limestone',yaw[j]);b.ball((q[j,0],q[j,1],.92),.17,'Stars',7,4)
  for j in range(i):
   if R[j]<16 and side0[i]==side0[j]:links.append((np.linalg.norm(pos[i]-pos[j]),i,j))
 parent=list(range(len(towers)))
 def root(x):
  while parent[x]!=x:x=parent[x]
  return x
 made=0
 for d,i,j in sorted(links):
  if d>46 or root(i)==root(j):continue
  u=(pos[j]-pos[i])/d;p0=np.r_[pos[i]+u*13.6,.1];p1=np.r_[pos[j]-u*13.6,.1];mid=np.linspace(p0[:2],p1[:2],12)
  if road(mid)[0].min()<11 or np.linalg.norm(mid-statue,axis=1).min()<26:continue
  parent[root(i)]=root(j);bridge(b,p0,p1,3.2,.5+.09*d*.5);made+=1
 b.finish(new);print('BRIDGES',made)
 # ---- things that move in the game, each as its own object
 mv=bpy.data.collections.new('23 Moving things');S.collection.children.link(mv);info=[];old=set()
 def mover(name,obs,pivot,turn=0.,**k):
  """Join objects into one, centred on its pivot and facing +X."""
  verts=[];faces=[];ms=[];slots=[];nrm=[];n=0;C,Sn=cos(-turn),sin(-turn);RZ=np.array([[C,-Sn,0],[Sn,C,0],[0,0,1]])
  for o,pick in obs:
   v=co(o);me=o.data;keep=np.ones(len(me.polygons),bool) if pick is None else pick;mp=[]
   for m in me.materials:
    if m not in slots:slots.append(m)
    mp.append(slots.index(m))
   cn=np.empty(len(me.loops)*3);me.corner_normals.foreach_get('vector',cn);M=np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T;cn=cn.reshape(-1,3)@M.T;cn/=np.linalg.norm(cn,axis=1)[:,None]+1e-9
   for f in me.polygons:
    if keep[f.index]:faces.append([n+i for i in f.vertices]);ms.append(mp[f.material_index]);nrm.append(cn[list(f.loop_indices)])
   verts.append(v);n+=len(v)
  v=(np.vstack(verts)-np.array(pivot))@RZ.T;used=np.unique(np.concatenate([np.array(f) for f in faces]));ren=np.full(n,-1);ren[used]=np.arange(len(used));me=bpy.data.meshes.new(name);me.from_pydata(v[used].tolist(),[],[[int(ren[i]) for i in f] for f in faces])
  for m in slots:me.materials.append(m)
  me.polygons.foreach_set('material_index',ms);me.polygons.foreach_set('use_smooth',[True]*len(faces));me.update();me.normals_split_custom_set((np.vstack(nrm)@RZ.T).tolist());o=bpy.data.objects.new(name,me);o.location=pivot;o.rotation_euler.z=turn;mv.objects.link(o);info.append(dict(name=name,pivot=[float(x) for x in pivot],turn=float(turn),**k))
 def drop(obs):
  for o in obs:bpy.data.objects.remove(o,do_unlink=True)
 # Northlight Express: one engine and three coaches on the ring behind Vegas.
 c=np.array([129.,76.]);north=[o for o in bpy.data.collections['18 Northlight Express'].objects if o.type=='MESH'];kinds=('Boiler','Cab','Chimney','Coach','Hub','Lamp','Rim','Snow cap','Wheel');cars=sorted([o for o in north if o.name.split('.')[0]=='Coach'],key=lambda o:-atan2(*(np.array(o.matrix_world.translation)[:2]-c)[::-1]));groups=[[] for _ in cars];ang=lambda o:atan2(*(co(o).mean(0)[:2]-c)[::-1]);ca=[ang(o) for o in cars]
 for o in north:
  if o.name.startswith(kinds):groups[int(np.argmin([abs(ang(o)-x) for x in ca]))].append(o)
 rad=float(np.mean([np.linalg.norm(co(o).mean(0)[:2]-c) for o in cars]))
 for k,g in enumerate(groups):mover('Express%d'%k,[(o,None) for o in g],(*(c+rad*np.array([cos(ca[k]),sin(ca[k])])),1.34),ca[k]+pi/2,kind='express',phase=ca[k],centre=c.tolist(),radius=rad)
 drop([o for g in groups for o in g]+[o for o in north if o.name.startswith('Steam')])
 # The mountain engine and coach come off the viaduct and run round their own tunnel loop.
 o=D['Tree 0471'];p,lo,hi,mi=loose(o);names=[m.name.split(' part')[0] for m in o.data.materials];cc=(lo+hi)/2;sz=hi-lo;body=(abs(cc[:,0]+41.1)<2.6)&(lo[:,2]>1.2)&(sz[:,1]<10.2)&(hi[:,2]<8.4)&np.isin(mi,[k for k,n in enumerate(names) if n in ('Brass','Soda','Jet','Silver','Stars','Fir','Champagne','Vanilla')])
 fp=p[[f.vertices[0] for f in o.data.polygons]];gone=np.zeros(len(o.data.polygons),bool);tie=np.flatnonzero((mi==names.index('Steel'))&(abs(sz[:,2]-.25)<.03));path=cc[tie][:,:2]
 # Order the sleepers into a loop by walking to the nearest unused one.
 order=[0];left=set(range(1,len(path)))
 while left:
  q=path[order[-1]];j=min(left,key=lambda j:np.linalg.norm(path[j]-q))
  if np.linalg.norm(path[j]-q)>6:break
  order.append(j);left.remove(j)
 loop=path[order];print('MOUNTAIN LOOP sleepers',len(tie),'in order',len(loop),'gap where it closes %.1f m'%np.linalg.norm(loop[0]-loop[-1]),'unused',len(left))
 for k,(y0,y1) in enumerate(((175.8,187.),(164.9,175.7))):
  w=body&(lo[:,1]>y0-.3)&(hi[:,1]<y1+.3);pick=w[fp];gone|=pick;mover('Steam%d'%k,[(o,pick)],(-41.1,(y0+y1)/2-(.4 if k==0 else 0),1.23),pi/2,kind='steam',offset=0. if k==0 else 11.);print('STEAM TRAIN part',k,int(w.sum()),'pieces')
 import bmesh;b=bmesh.new();b.from_mesh(o.data);b.faces.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.faces[i] for i in np.flatnonzero(gone)],context='FACES');b.to_mesh(o.data);b.free()
 # Dancers, equaliser and the rest of the rink stay by the big tree.
 stage=[o for o in bpy.data.collections['19 Candy Cane Soundstage'].objects if o.type=='MESH'];who=('Head','Ear','Eye','Foot','Hat','Brim','Muzzle','Nose','Paw','Pom','Snout','Scarf','Tail','Leg','Coal','Carrot','Cola','Label' if 0 else 'Lid','Stripe','Beanie');lead=[o for o in stage if o.name.split('.')[0] in ('Bear','Snowman','Hound')];lc=np.array([co(o).mean(0) for o in lead]);gr=[[o] for o in lead]
 for q in stage:
  if q.name.split('.')[0] in who:
   x=co(q).mean(0);gr[int(np.argmin(np.linalg.norm(lc[:,:2]-x[:2],axis=1)))].append(q)
 for k,(q,g) in enumerate(zip(lead,gr)):mover('Dancer%02d'%k,[(x,None) for x in g],(lc[k][0],lc[k][1],min(co(x)[:,2].min() for x in g)),0.,kind='dance',style=q.name.split('.')[0],beat=k)
 drop([x for g in gr for x in g]);beats=sorted([o for o in stage if o.name in D and o.name.split('.')[0]=='Beat'] if 0 else [o for o in bpy.data.collections['19 Candy Cane Soundstage'].objects if o.name.split('.')[0]=='Beat'],key=lambda o:o.matrix_world.translation.y)
 for k,q in enumerate(beats):v=co(q);mover('Beat%02d'%k,[(q,None)],(*((v.min(0)+v.max(0))/2)[:2],v[:,2].min()),0.,kind='beat',beat=k)
 drop(beats)
 for k,g in enumerate((['Prop 1075'],['Prop 1077','Prop 1078'],['Prop 1079'],['Prop 1080'],['Prop 1081'])):
  v=np.vstack([co(D[n]) for n in g]);m=(v.min(0)+v.max(0))/2;mover('Sailboat%d'%k,[(D[n],None) for n in g],(m[0],m[1],-5.),0.,kind='boat');at=info[-1]
  x=max(m[0],[206,214,204,190,222][k]);info[-1]['pivot'][0]=float(x);mv.objects['Sailboat%d'%k].location.x=x;drop([D[n] for n in g])
 fish=[o for o in bpy.data.collections['20 South shore'].objects if o.name.startswith('Dolphin')];key={}
 for q in fish:key.setdefault(int(q.name.split('.')[1]) // 11 if '.' in q.name else 0,[]).append(q)
 for k,g in key.items():
  v=np.vstack([co(q) for q in g]);m=(v.min(0)+v.max(0))/2;mover('Dolphin%d'%k,[(q,None) for q in g],(m[0],m[1],-5.),0.,kind='dolphin',phase=k)
 drop(fish)
 for k in range(4):mover('Starlight%d'%k,[(D['Starlight %d'%k],None)],(0,0,0),0.,kind='stars');drop([D['Starlight %d'%k]])
 for n in ('Prop 1082','Prop 1083','Prop 1092','Prop 1097'):
  if n in D:D[n].location.x+=27 # leaping dolphins, out from under the new road
 # ---- one folder for the whole map
 top=bpy.data.collections.new('CHRISTMAS MAP');S.collection.children.link(top)
 for q in sorted([q for q in S.collection.children if q is not top],key=lambda q:q.name):S.collection.children.unlink(q);top.children.link(q)
 lanterns();boards()
 S['movers']=json.dumps(dict(items=info,loop=[[float(x) for x in q] for q in loop]));print('MOVERS',len(info));bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(FILE),compress=True);print('MAP SAVED')

def lanterns():
 """Turn the plain glowing cubes on the roadside posts into small framed lanterns."""
 if 'Lantern frames' in bpy.data.objects:return
 b=Build('Lantern frames');n=0
 for o in [o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Garland') and o.library is None]:
  if o.data.users>1:o.data=o.data.copy()
  me=o.data;par=list(range(len(me.vertices)))
  def f(i):
   while par[i]!=i:par[i]=par[par[i]];i=par[i]
   return i
  for e in me.edges:
   i,j=map(f,e.vertices)
   if i!=j:par[i]=j
  g={}
  for q in me.polygons:
   if me.materials[q.material_index].name.startswith('Stars'):g.setdefault(f(q.vertices[0]),[]).append(q)
  W=o.matrix_world;I=W.inverted()
  for ps in g.values():
   ids={i for q in ps for i in q.vertices};v=np.array([W@me.vertices[i].co for i in ids]);lo,hi=v.min(0),v.max(0)
   if not .5<hi[2]-lo[2]<.7 or lo[2]<3:continue
   c=(lo+hi)/2;q=max((q for q in ps if abs((W.to_3x3()@q.normal).z)<.3),key=lambda q:q.area);d=W.to_3x3()@q.normal;yaw=atan2(d.y,d.x);C,S=cos(yaw),sin(yaw);u=(v-c)[:,0]*C+(v-c)[:,1]*S;w=float(u.max()-u.min());h=float(hi[2]-lo[2])
   for i in ids:
    p=W@me.vertices[i].co;me.vertices[i].co=I@type(p)((c[0]+(p.x-c[0])*.5,c[1]+(p.y-c[1])*.5,c[2]+(p.z-c[2])*.72))
   z0,z1=float(lo[2]),float(hi[2]);r=w*.39
   b.box((c[0],c[1],z0+.03),(w*.94,w*.94,.07),'Brass',yaw);b.box((c[0],c[1],z1-.03),(w*1.02,w*1.02,.06),'Brass',yaw)
   for x,y in ((1,1),(1,-1),(-1,1),(-1,-1)):b.box((c[0]+(x*C-y*S)*r,c[1]+(x*S+y*C)*r,c[2]),(.055,.055,h-.06),'Brass',yaw)
   k=w*.56;b.add([(c[0]+(x*C-y*S)*k,c[1]+(x*S+y*C)*k,z1) for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(c[0],c[1],z1+.36)],[(3,2,1,0),(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'Garnet');b.ball((c[0],c[1],z1+.39),.07,'Brass',6,4);n+=1
 col=next(q for q in bpy.data.collections if q.name.startswith('02'));b.finish(col);print('LANTERNS',n)
def boards():
 """Take out the blank arcade light boards that stand behind three of the trees."""
 import bmesh
 for n in ('Tree 0053','Tree 0069','Tree 0086'):
  o=bpy.data.objects[n];names=[m.name.split(' part')[0] for m in o.data.materials];b=bmesh.new();b.from_mesh(o.data);left=set(b.faces);parts=[]
  while left:
   todo=[left.pop()];g=list(todo)
   while todo:
    for v in todo.pop().verts:
     for f in v.link_faces:
      if f in left:left.remove(f);todo.append(f);g.append(f)
   parts.append(g)
  def box(g):
   v=np.array([q.co for f in g for q in f.verts]);return v.min(0),v.max(0)
  lit=[box(g) for g in parts if names[g[0].material_index]=='Arcade' and max(f.calc_area() for f in g)>5]
  kill=[g for g in parts for lo,hi in [box(g)] if names[g[0].material_index] in ('Arcade','Brass') and np.linalg.norm(hi-lo)>2 and any((lo>a-.8).all() and (hi<c+.8).all() for a,c in lit)]
  bmesh.ops.delete(b,geom=[f for g in kill for f in g],context='FACES');bmesh.ops.delete(b,geom=[v for v in b.verts if not v.link_faces],context='VERTS');b.to_mesh(o.data);b.free();print('BOARDS',n,'lit',len(lit),'removed',len(kill))
def train():
 """The whole mountain train moves: engine and three coaches, coupled. The rails stay put and nothing is left parked."""
 import bmesh;D=bpy.data.objects;S=bpy.context.scene;bpy.context.view_layer.update();o=D['Tree 0471'];assert 'Steam2' not in D,'already done'
 def names(q):return np.array([m.name.split(' part')[0] for m in q.data.materials])
 def take(q,pick,name):
  """Move these loose parts out of an object into a new one."""
  part=loose(q)[0];mask=pick[part];out=q.copy();out.data=q.data.copy();out.name=name;q.users_collection[0].objects.link(out)
  for x,bad in ((out,~mask),(q,mask)):
   b=bmesh.new();b.from_mesh(x.data);b.verts.ensure_lookup_table();bmesh.ops.delete(b,geom=[b.verts[i] for i in np.flatnonzero(bad)],context='VERTS');b.to_mesh(x.data);b.free()
  bpy.context.view_layer.update();return out
 def join(into,*more):
  with bpy.context.temp_override(active_object=into,object=into,selected_objects=[into,*more],selected_editable_objects=[into,*more]):bpy.ops.object.join()
 for q in S.collection.children[0].children:q.hide_viewport=False
 for lc in S.view_layers[0].layer_collection.children[0].children:lc.exclude=False;lc.hide_viewport=False
 p,lo,hi,mi=loose(o);c=(lo+hi)/2;n=names(o)[mi];on=(abs(c[:,0]+41.1)<2.7)&(lo[:,2]>1.45)&(hi[:,2]<9)
 parked=on&(c[:,1]>143.2)&(c[:,1]<164.4)&(hi[:,1]-lo[:,1]<10.4)&np.isin(n,('Powder','Brass','Champagne','Fir','Jet','Silver','Soda','Vanilla'));print('PARKED COACH pieces',int(parked.sum()));old=take(o,parked,'old');bpy.data.objects.remove(old,do_unlink=True)
 for k,(mat,a0,a1) in enumerate((('Velvet',177,180),('Powder',165,175.5))):
  p,lo,hi,mi=loose(o);c=(lo+hi)/2;pick=(abs(c[:,0]+41.1)<2.7)&(lo[:,2]>1.45)&(hi[:,2]<9)&(c[:,1]>a0)&(c[:,1]<a1)&(names(o)[mi]==mat);print('PUT BACK on Steam%d'%k,mat,int(pick.sum()));join(D['Steam%d'%k],take(o,pick,'lost'))
 for k in (0,1):
  s=D['Steam%d'%k];p,lo,hi,mi=loose(s);rail=(names(s)[mi]=='Silver')&(hi[:,2]<1.6);print('RAILS returned from Steam%d'%k,int(rail.sum()));join(o,take(s,rail,'rail'))
 jet=next(m for m in D['Steam1'].data.materials if m.name.startswith('Jet'));bits=[]
 def rod(p,q,r):
  p,q=np.array(p),np.array(q);d=q-p;L=np.linalg.norm(d);u=np.cross(d,(0,0,1.) if abs(d[2])<.9*L else (1.,0,0));u/=np.linalg.norm(u);w=np.cross(d/L,u);v=[(e+(u*cos(tau*j/10)+w*sin(tau*j/10))*r).tolist() for e in (p,q) for j in range(10)];me=bpy.data.meshes.new('rod');me.from_pydata(v,[],[(j,(j+1)%10,10+(j+1)%10,10+j) for j in range(10)]+[tuple(range(9,-1,-1)),tuple(range(10,20))]);me.materials.append(jet);x=bpy.data.objects.new('rod',me);D['Steam1'].users_collection[0].objects.link(x);bits.append(x)
 rod((-41.1,174.7,2.75),(-41.1,176.6,2.75),.13)
 for w in (-1,1): # side chains, sagging between the cars
  y=np.linspace(174.9,176.3,7);z=2.95-.22*np.sin(np.linspace(0,pi,7))
  for i in range(6):rod((-41.1+w*(.8+.05*(i%2)),y[i],z[i]),(-41.1+w*(.8+.05*(i%2)),y[i+1],z[i+1]),.06)
 bpy.context.view_layer.update();join(D['Steam1'],*bits);info=json.loads(S['movers']);i1=next(i for i in info['items'] if i['name']=='Steam1');i1['offset']=10.75
 for k in (2,3):
  s=D['Steam1'].copy();s.data=s.data.copy();s.name='Steam%d'%k;s.location.y=170.3-10.9*(k-1);D['Steam1'].users_collection[0].objects.link(s);info['items'].insert(info['items'].index(i1)+k-1,dict(i1,name='Steam%d'%k,pivot=[float(x) for x in s.location],offset=10.75+10.9*(k-1)))
 S['movers']=json.dumps(info);bpy.context.view_layer.update();p,lo,hi,mi=loose(o);c=(lo+hi)/2;left=(abs(c[:,0]+41.1)<2.7)&(lo[:,2]>1.6)&(hi[:,2]<9)&(c[:,1]>144)&(c[:,1]<188);print('STILL ON THE TRACK',sorted(set(names(o)[mi][left])),'home',[q.name for q in o.users_collection])
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(FILE),compress=True);print('TRAIN SAVED',{k:len(D['Steam%d'%k].data.vertices) for k in range(4)})
GROUPS=dict(world=('01','02','03','04','05','06','11','13','17'),Noel=('08','12','18','20'),Lagoon=('09','10','19','21','22'),Neon=('07',))
def export(which):
 bpy.ops.wm.open_mainfile(filepath=str(FILE));S=bpy.context.scene;OUT.mkdir(parents=True,exist_ok=True);bpy.context.view_layer.update()
 def save(obs,name):
  for o in S.objects:o.select_set(o in obs)
  bpy.context.view_layer.objects.active=obs[0];bpy.ops.export_scene.fbx(filepath=str(OUT/(name+'.fbx')),use_selection=True,object_types={'MESH'},axis_forward='-Y',axis_up='Z',bake_anim=False,apply_scale_options='FBX_SCALE_UNITS')
 for q in S.collection.children[0].children:
  if not q.name.startswith('99'):q.hide_viewport=False
 for lc in S.view_layers[0].layer_collection.children[0].children:lc.exclude=False;lc.hide_viewport=False
 if which=='movers':
  only=a[3:];data=json.loads(S['movers']);n=241;half=560.;x=np.linspace(-half,half,n);X,Y=np.meshgrid(x,x);me=bpy.data.meshes.new('Water');me.from_pydata(np.c_[X.ravel(),Y.ravel(),np.zeros(n*n)].tolist(),[],[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1)]);me.materials.append(bpy.data.materials['Atlantic part']);w=bpy.data.objects.new('Water',me);S.collection.objects.link(w);only or save([w],'Water')
  pal={}
  for m in bpy.data.materials:
   b=m.node_tree and m.node_tree.nodes.get('Principled BSDF')
   if b:i=b.inputs;pal[m.name.replace(' part','')]=[*[round(q,4) for q in i['Base Color'].default_value[:3]],*[round(q,4) for q in i['Emission Color'].default_value[:3]],round(i['Emission Strength'].default_value,3)]
  if not only:(OUT/'palette.json').write_text(json.dumps(pal,indent=0))
  for it in data['items']:
   o=S.objects[it['name']];it['pivot']=[round(q,3) for q in o.location];it['turn']=round(o.rotation_euler.z,4);o.location=(0,0,0);o.rotation_euler=(0,0,0);bpy.context.view_layer.update()
   if it['kind']=='stars': # bigger, so they still sparkle from the driver's seat
    part=loose(o)[0];v=np.array([q.co for q in o.data.vertices]);n=part.max()+1;c=np.stack([np.bincount(part,v[:,k],n)/np.bincount(part,minlength=n) for k in range(3)],1)[part];o.data.vertices.foreach_set('co',(c+(v-c)*2.3).ravel());o.data.update()
   if not only or it['name'] in only:save([o],it['name'])
  (ROOT/'Game/Unreal/Content/Python/movers.json').write_text(json.dumps(data));print('EXPORTED movers',len(data['items']));return
 obs=[o for q in S.collection.children[0].children if q.name[:2] in GROUPS[which] for o in q.objects if o.type=='MESH' and o.name not in ('Sea 0','Tidal swell') and len(o.data.polygons)]
 for o in S.objects:o.select_set(False)
 for o in obs:
  if o.data.users>1:o.data=o.data.copy()
  for m in list(o.modifiers):
   bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=m.name)
  o.hide_select=o.hide_viewport=False;o.select_set(True)
 if which=='world':
  sea=S.objects['Sea 0'];sea.location.z-=.75;sea.select_set(True);obs.append(sea)
 bpy.context.view_layer.objects.active=obs[0];bpy.ops.object.join();o=obs[0];o.name=which;bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 # Slots with the same colour become one.
 seen={};remap=[]
 for i,m in enumerate(o.data.materials):remap.append(seen.setdefault(m.name.split(' part')[0],len(seen)))
 mi=np.empty(len(o.data.polygons),'i');o.data.polygons.foreach_get('material_index',mi);mats=[bpy.data.materials.get(k) or bpy.data.materials.new(k) for k in seen];o.data.materials.clear()
 for m in mats:o.data.materials.append(m)
 o.data.polygons.foreach_set('material_index',np.array(remap,'i')[mi]);save([o],which);print('EXPORTED',which,len(o.data.vertices),'verts',len(mats),'materials')
if a[1]=='build':build()
elif a[1]=='train':bpy.ops.wm.open_mainfile(filepath=str(FILE));train()
elif a[1]=='tidy':bpy.ops.wm.open_mainfile(filepath=str(FILE));lanterns();boards();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(FILE),compress=True)
else:export(a[2])
