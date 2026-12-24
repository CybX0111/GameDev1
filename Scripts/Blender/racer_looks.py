"""Hats, hair and icing for Santa, Pip, Crumb and Captain. Used by racer_parts.py, which adds these to each racer.
Positions are in the finished kart's metres (Santa's before his extra 1.1 size). The racer faces +X."""
from math import *
from mathutils import Vector as V
# Pip's brows keep their old slot name (Chestnut): Unreal pairs a renamed slot with the wrong pieces when it re-imports.
COLOURS=dict(Pip_Blonde=[1.,.66,.035,.10],Pip_Chestnut=[.42,.19,.035,0.],Santa_Snow=[.90,.94,1.,.10],Captain_Snow=[.90,.94,1.,.06]) # colour, then glow
HEAD=dict(Santa=((-.036,0,2.85),(.615,.70,.66)),Captain=((-.031,0,2.855),(.615,.70,.66)),Pip=((0,0,2.766),(.562,.64,.603)),Crumb=((-.192,0,2.365),(.6245,.721,.6795)))
def gone(name,c,size,mat):
 """Old pieces the new ones replace."""
 x,y,z=c;m=mat.split('_',1)[-1].split('.')[0].replace(' ','_')
 if name=='Pip':return z>3.0 and m in('Spruce','Cranberry','Honey_gold') or m=='Peach' and abs(y)>.5 or m=='Honey_gold' and abs(y)>.7 and z>2.6
 if name=='Santa':return m=='Fluff' and z>2.05 or m=='Cranberry' and z>3.1 or m=='Cream' and (z>3.12 or 2.2<z<3. and max(size)>.2)
 if name=='Crumb':return m=='Cream' and (abs(x-.194)<.02 and z>2.7 or size[1]>1.3 and size[2]>1.3)
 return False
def curve(pts,n):
 """Smooth line through the points; works for positions and for sizes."""
 out=[];k=len(pts)-1
 for i in range(n):
  t=i/(n-1)*k;j=min(int(t),k-1);f=t-j;p=[pts[max(0,min(k,j+q))] for q in (-1,0,1,2)]
  out.append(tuple(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3) for a,b,c,d in zip(*p)))
 return out
def sweep(s,path,sizes,mats,up,n=14,closed=False):
 """Tube with a colour per section and no seams between them. up: one direction, or one per point."""
 k=len(s.v);path=[V(p) for p in path];L=len(path)
 for i,p in enumerate(path):
  d=((path[(i+1)%L]-path[i-1]) if closed else (path[min(i+1,L-1)]-path[max(i-1,0)])).normalized();w=V(up[i] if isinstance(up,list) else up);u=(w-d*w.dot(d)).normalized();q=d.cross(u);a,b=sizes[i] if isinstance(sizes[i],(tuple,list)) else (sizes[i],)*2
  s.v+=[p+u*a*cos(tau*j/n)+q*b*sin(tau*j/n) for j in range(n)]
 for i in range(L-1):
  for j in range(n):s.f.append((k+i*n+j,k+i*n+(j+1)%n,k+(i+1)*n+(j+1)%n,k+(i+1)*n+j));s.m.append(mats if isinstance(mats,str) else mats[i])
 if closed:s.f+=[(k+(L-1)*n+j,k+(L-1)*n+(j+1)%n,k+(j+1)%n,k+j) for j in range(n)];s.m+=[mats]*n;return
 for r,m in ((range(n-1,-1,-1),0),(range(n),L-1)):s.f.append(tuple(k+m*n+j for j in r));s.m.append(mats if isinstance(mats,str) else mats[min(m,L-2)])
def tuft(s,pts,w,m,out,thick=.62,n=10):
 """A fat lock of hair with a soft rounded end."""
 p=curve(pts,9);r=[.5,.8,.96,1.,.98,.9,.74,.48,.12];sweep(s,p,[(w*q*thick,w*q) for q in r],m,out,n)
def skin(name,az,z,grow=0.,hang=1.):
 """A point on the head at this angle and height. Below the middle, hair hangs instead of tucking under the chin."""
 c,r=HEAD[name];h=(z-c[2])/r[2];f=sqrt(max(.12,1-h*h)) if h>0 else max(sqrt(max(0,1-h*h)),hang);return V((c[0]+(r[0]*f+grow)*cos(az),c[1]+(r[1]*f+grow)*sin(az),z))
def lock(s,name,deg,top,end,w,m,grow=.05,flick=.07,hang=.93,swirl=0.):
 a=radians(deg);pts=[skin(name,a+radians(swirl)*t*t,top+(end-top)*t,grow+.05*sin(pi*t)+flick*t**3,hang) for t in (0,.3,.6,.85,1)];tuft(s,pts,w,m,(cos(a),sin(a),0))
def ellipsoid(s,c,r,m,yaw=0.,n=22,h=13):
 C,S=cos(yaw),sin(yaw);rows=[]
 for i in range(h+1):
  q=max(.02,sin(pi*i/h));rows.append([V(c)+V((r[0]*q*cos(tau*j/n)*C-r[1]*q*sin(tau*j/n)*S,r[0]*q*cos(tau*j/n)*S+r[1]*q*sin(tau*j/n)*C,r[2]*cos(pi*i/h))) for j in range(n)])
 s.rings(rows,m)
def hat(s,pts,radii,colours,bands):
 """One smooth floppy cap, from the brim up and over to the tip, so nothing cuts through anything."""
 n=bands*4+1;p=curve([(0 if len(q)<3 else q[2],q[0],q[1]) for q in pts],n);r=[q[0] for q in curve([(q,) for q in radii],n)];sweep(s,p,r,[colours[i//4%len(colours)] for i in range(n-1)],(1,0,0),36)
def looks(name,s):
 (cx,cy,cz),R=HEAD[name]
 if name=='Pip':
  hat(s,[(0,3.10),(0,3.27),(0,3.47),(-.05,3.66),(-.17,3.82),(-.35,3.89),(-.54,3.83),(-.69,3.66),(-.77,3.45)],[.555,.56,.50,.415,.325,.245,.18,.13,.09],('Cranberry','Spruce'),12)
  ellipsoid(s,(0,-.785,3.36),(.15,.15,.15),'Honey_gold')
  turn=[tau*i/48 for i in range(48)]
  sweep(s,[(.545*cos(q),.6*sin(q),3.155) for q in turn],[.115]*48,'Cream',[(cos(q),sin(q),0) for q in turn],16,True)
  ellipsoid(s,(cx-.055,0,cz+.02),(.565,.645,.60),'Blonde')
  for k in range(10):lock(s,name,108+k*16,2.98,2.36+.10*abs(k-4.5)/4.5+.03*(k%2),.165,'Blonde',.03,.10)
  for k in range(9):lock(s,name,116+k*16,3.08,2.62+.05*(k%2),.15,'Blonde',.075,.09)
  for w in (-1,1):
   lock(s,name,w*66,3.08,2.66,.085,'Blonde',.02,.03,.97);lock(s,name,w*80,3.08,2.56,.10,'Blonde',.02,.05,.97)
   for d,e in ((52,2.90),(40,2.965)):lock(s,name,w*d,3.10,e,.075,'Blonde',.025,.02,1.,w*7)
   # Long upswept ears with a pink inside.
   ear=curve([(0,w*.50,2.77),(-.02,w*.72,2.83),(-.05,w*.95,2.95),(-.09,w*1.17,3.13)],14);z=[(.095*q,.20*q) for q in [1,1,.99,.96,.92,.86,.78,.69,.59,.48,.36,.25,.14,.03]];sweep(s,ear,z,'Peach',(1,0,0),18)
   sweep(s,[(p[0]+.052*(1-i/11)+.016,p[1],p[2]) for i,p in enumerate(ear[3:12])],[(.045*(1-i/9.5),.115*(1-i/9.5)) for i in range(9)],'Blush',(1,0,0),14)
   ellipsoid(s,(.03,w*.80,2.665),(.062,)*3,'Honey_gold')
 if name=='Captain':
  ellipsoid(s,(cx-.05,0,cz-.01),(.615,.69,.65),'Snow')
  # The rolled curls carry on round the back of his head.
  for j,(z,half,tall) in enumerate(((2.987,.335,.15),(2.798,.345,.152),(2.609,.335,.15))):
   for d in (137,180,223):a=radians(d);p=skin(name,a,z,-.055,.95);ellipsoid(s,p,(.185,half,tall),'Snow',a)
  for d in (118,149,180,211,242):a=radians(d);p=skin(name,a,2.435,-.075,.90);ellipsoid(s,p,(.15,.235,.125),'Snow',a)
  for w in (-1,1):
   for z in (2.609,2.798,2.987):ellipsoid(s,(-.053,w*.634,z),(.306,.19,.156),'Snow')
 if name=='Crumb':
  def ice(points,r):
   p=[];up=[]
   for az,el in points:d=V((cos(az)*cos(el),sin(az)*cos(el),sin(el)));p.append(V((cx,cy,cz))+V((d.x*R[0],d.y*R[1],d.z*R[2])));up.append(d)
   k=len(p);sweep(s,p,[r*min(1,.35+min(i,k-1-i)*.3) for i in range(k)],'Cream',up,12)
  wave=lambda mid,half,el,amp,waves,n:[(radians(mid-half+2*half*i/(n-1)),radians(el+amp*sin(tau*waves*i/(n-1)))) for i in range(n)]
  ice(wave(0,58,46,6.5,3.5,85),.045);ice(wave(180,62,44,7,4.5,101),.045)
  ice([(radians(180+(2+22*i/79)*cos(tau*2.4*i/79)*1.05),radians(2+(2+22*i/79)*sin(tau*2.4*i/79))) for i in range(80)],.045)
  turn=[tau*i/72 for i in range(72)];sweep(s,[(cx,cy+.728*cos(q),cz+.687*sin(q)) for q in turn],[.036]*72,'Cream',[(0,cos(q),sin(q)) for q in turn],12,True)
 if name=='Santa':
  hat(s,[(0,3.18,cx),(0,3.36,cx),(0,3.58,cx),(-.06,3.80,cx),(-.20,3.97,cx),(-.40,4.03,cx),(-.61,3.95,cx),(-.78,3.75,cx),(-.87,3.52,cx)],[.60,.605,.54,.45,.355,.27,.20,.15,.10],('Cranberry',),12)
  import random;g=random.Random(4)
  for row,(z,r,c) in enumerate(((3.205,.60,20),(3.31,.585,20))):
   for i in range(c):a=tau*(i+.5*row)/c;q=.145+g.uniform(-.012,.018);ellipsoid(s,(cx+r*cos(a),r*1.05*sin(a),z+g.uniform(-.02,.02)),(q,q,q*.92),'Snow',0,14,9)
  pom=V((cx,-.885,3.42));ellipsoid(s,pom,(.17,)*3,'Snow')
  for i in range(22):z=1-2*(i+.5)/22;q=i*2.39996;f=sqrt(1-z*z);ellipsoid(s,pom+V((f*cos(q),f*sin(q),z))*.115,(.095,)*3,'Snow',0,12,8)
  # Hair: soft base, then rows of fat locks from the bottom up.
  ellipsoid(s,(cx-.06,0,cz),(.62,.705,.665),'Snow');ellipsoid(s,(cx-.13,0,2.42),(.50,.62,.42),'Snow')
  for row,(top,end,grow,count,arc) in enumerate(((2.55,1.88,.02,11,88),(2.86,2.16,.07,12,94),(3.15,2.48,.10,13,100))):
   for i in range(count):
    d=(i/(count-1)-.5)*2*arc;lock(s,name,180+d,top,end+.16*(d/arc)**2+.035*(i%2),.185,'Snow',grow,.10,.96,2*(-1)**i)
  # Beard: the same idea on the front, longest in the middle.
  ellipsoid(s,(.25,0,2.40),(.43,.60,.42),'Snow')
  for row,(top,end,grow,count,arc) in enumerate(((2.50,1.80,.02,9,64),(2.70,2.06,.085,8,70))):
   for i in range(count):
    d=(i/(count-1)-.5)*2*arc;a=radians(d);e=end+.30*(d/arc)**2+g.uniform(-.03,.05);b=radians(g.uniform(-7,7));p=curve([tuple(skin(name,a*(1-.22*t*t)+b*t*t,top+(e-top)*t,grow+.08*sin(pi*t)+.05*sin(5*t+i)*t,.97)) for t in (0,.3,.6,.85,1)],12)
    q=[.6,.85,1.,1.06,1.06,1.,.9,.77,.61,.43,.24,.05];sweep(s,p,[(.17*k*.7,.17*k) for k in q],'Snow',(cos(a),sin(a),0),12)
  for w in (-1,1):
   for d,e in ((76,2.52),(88,2.42)):lock(s,name,w*d,3.12,e,.12,'Snow',.05,.03,1.)
   # Big curled moustache.
   m=curve([(.66,w*.015,2.70),(.80,w*.13,2.665),(.80,w*.29,2.60),(.72,w*.46,2.60),(.60,w*.62,2.70),(.545,w*.685,2.81)],17);sweep(s,m,[(.075*q,.10*q) for q in (.6,.85,1.,1.12,1.2,1.24,1.22,1.17,1.09,1.,.9,.79,.67,.54,.4,.25,.08)],'Snow',(1,0,0),16)
   for k in range(2):tuft(s,[(.60+.02*k,w*(.12+.02*k),3.03+.05*k),(.63,w*.22,3.075+.05*k),(.585,w*.33,3.075+.05*k),(.52,w*.42,3.03+.04*k)],.045,'Snow',(1,0,0),.9,8)
 return s
