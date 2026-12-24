"""Race remixes: finds the beat of a song, rearranges it into builds and drops, and adds kick, claps, sleigh bells and risers.
blender -b --factory-startup -P remix.py -- <song> <tempo> <output.wav>"""
import sys;from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];src=(Path(__file__).parent/'make_sounds.py').read_text(encoding='utf-8');lib=src.split("report={}")[0].replace("a=sys.argv[sys.argv.index('--')+1:];a.append(a[1]);a[1]=a[1]+'/Game Audio';ROOT=Path(a[0]);G=ROOT/'Audio/Game';L=ROOT/'Audio/Playlist';G.mkdir(exist_ok=True);L.mkdir(exist_ok=True);","");exec(lib)
exec("def T(s)"+src.split("def T(s)")[1].split("# Train:")[0])
x=load(a[0]);x/=np.sqrt((x**2).mean())/.14;bpm=float(a[1]);m=x.mean(1)
h=441;n=2048;idx=range(0,len(m)-n,h);fr=np.array([abs(np.fft.rfft(m[i:i+n]*np.hanning(n))) for i in idx],'f');LG=np.log1p(20*fr);on=np.maximum(0,np.diff(LG,axis=0));low=on[:,:7].sum(1);mid=on[:,70:400].sum(1);k=np.arange(len(low))
def score(b,o,e):q=np.arange(o,len(e)-1,6000/b);return np.interp(q,k,e).mean()
b,o=max(((b,o) for b in np.arange(bpm-.12,bpm+.121,.02) for o in np.arange(0,6000/b,.5)),key=lambda q:score(*q,low));B=60/b
beats=np.arange(o,len(low)-1,6000/b);mids=np.interp(beats,k,mid);two=max(range(2),key=lambda q:mids[q::2].mean());energy=np.array([np.sqrt((m[int(t*h):int((t+6000/b)*h)]**2).mean()) for t in beats])
# The bar starts on the beat before a clap, choosing the one where sections change.
jump=lambda q:sum(abs(energy[i:i+4].mean()-energy[i-4:i].mean()) for i in range(q+16,len(energy)-4,16));q=max(((two+1)%2,(two+1)%2+2),key=jump);first=(o+q*6000/b)*h/SR;bar=4*B;total=int((len(m)/SR-first)/bar)
loud=np.array([np.sqrt((m[int((first+i*bar)*SR):int((first+(i+1)*bar)*SR)]**2).mean()) for i in range(total)]);print('BEAT %.2f bpm, first bar at %.3f s, %d bars'%(b,first,total))
def bars(i,n):
 """n bars of the song from bar i, on the sample."""
 s=int(round((first+i*bar)*SR));return x[s:s+int(round(n*bar*SR))].copy()
eights=[i for i in range(0,total-7,4)];hot=sorted(eights,key=lambda i:-loud[i:i+8].mean());calm=sorted([i for i in eights if 4<=i],key=lambda i:loud[i:i+8].mean())
def pick(pool,used,gap=8):
 for i in pool:
  if all(abs(i-j)>=gap for j in used):used.append(i);return i
 return pool[len(used)%len(pool)]
used=[];d1,d2,d3,d4=sorted(pick(hot,used) for _ in range(4));c1=pick(calm,[],0);c2=pick([i for i in calm if abs(i-c1)>=8] or calm,[],0)
plan=[('intro',0 if total>40 else c1,8),('build',c1,4),('drop',d1,8),('drop',d2,8),('break',c2,8),('build',c2+4 if c2+8<=total else c2,4),('drop',d3,8),('drop',d4,8),('outro',max(0,total-8) if loud[-8:].mean()>.02 else d4,8)]
kick=np.sin(tau*(46*T(.34)+42*.05*(1-np.exp(-T(.34)/.05))))*np.exp(-T(.34)/.13)+.25*band(noise(.34),1500,6000)*np.exp(-T(.34)/.006);clap=sum(np.r_[np.zeros(int(d*SR)),band(noise(.25),900,5600)*np.exp(-T(.25)/.06)][:int(.25*SR)] for d in (0,.011,.021));hat=band(noise(.08),7000,16000)*np.exp(-T(.08)/.018);sl=sum(g*np.sin(tau*f*T(.16)+p) for f,g,p in ((3136,1,0),(4186,.7,1),(5274,.6,2),(6644,.4,.5)))*np.exp(-T(.16)/.035)
out=[]
for kind,i,n in plan:
 y=bars(i,n);N=len(y);d=np.zeros((N,2));t=np.arange(N)/SR;g=np.linspace(0,1,N)[:,None]
 def put(s,at,v,pan=0.):
  j=int(round(at*B*SR));w=min(len(s),N-j)
  if w>0:d[j:j+w,0]+=s[:w]*v*(1-pan);d[j:j+w,1]+=s[:w]*v*(1+pan)
 for q in range(n*4):
  if kind=='drop':put(kick,q,.62);put(hat,q+.5,.16,.25)
  if kind in('drop','outro') and q%2:put(clap,q,.24)
  if kind=='outro':put(kick,q,.45)
  if kind!='break':
   for e in (0,.5):put(sl,q+e,(.05 if e else .075)*(1 if kind!='intro' else .8),(-.3,.3)[int(e*2)])
 if kind=='drop':
  duck=1-.42*np.exp(-((t/B)%1)*B/.085);y*=duck[:,None]
 if kind=='intro':y=band(y,0,650)*(1-g)+y*g
 if kind=='break':y=y*.95;pad=band(y,250,20000);y=pad*(1-g*.5)+y*g*.5
 if kind=='build':
  y=band(y,320,20000)*g+y*(1-g);half=N//2
  for div,s0,s1 in ((1,N//2,3*N//4),(2,3*N//4,int(N*.875)),(4,int(N*.875),N)): # beat repeats that speed up
   L0=int(B*SR/div);src0=y[s0:s0+L0].copy();f=min(200,L0//4);src0[:f]*=np.linspace(0,1,f)[:,None];src0[-f:]*=np.linspace(1,0,f)[:,None]
   for j in range(s0,s1,L0):w=min(L0,s1-j,N-j);y[j:j+w]=src0[:w]
  rise=noise(N/SR)[:N] if int(N/SR*SR)>=N else np.r_[noise(N/SR),np.zeros(N)][:N];sw=np.linspace(0,1,N);d+=(band(rise,300,2500)*(1-sw)+band(rise,2500,13000)*sw)[:,None]*(sw**2)[:,None]*.17
  for q in range(n*4*2):
   if q>=n*4:put(clap,q/2,.10+.12*q/(n*8))
 out.append(y+d)
f=int(.03*SR);z=out[0]
for y in out[1:]:
 r=np.linspace(0,1,f)[:,None];z=np.vstack([z[:-f],z[-f:]*(1-r)+y[:f]*r,y[f:]])
e=int(2.2*SR);z[-e:]*=np.linspace(1,0,e)[:,None]**1.3;z*=.15/np.sqrt((z**2).mean());z=np.where(abs(z)>.55,np.sign(z)*(.55+.4*np.tanh((abs(z)-.55)/.4)),z);print('REMIX',Path(a[2]).name,'%.1f s'%save(a[2],z,None),'peak %.2f'%abs(z).max(),[k[0]+str(i) for k,i,_ in plan])
