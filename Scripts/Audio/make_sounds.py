"""Turns the ElevenLabs clips and songs into game-ready sounds, and makes the train, rink and countdown sounds.

blender -b --factory-startup -P make_sounds.py -- <project folder> <Music folder>
Writes Audio/Game/*.wav (effects and engine loops) and Audio/Playlist/*.wav (your songs, levelled to the same loudness)."""
import aud,sys,glob,os,wave,json,numpy as np
from pathlib import Path
a=sys.argv[sys.argv.index('--')+1:];a.append(a[1]);a[1]=a[1]+'/Game Audio';ROOT=Path(a[0]);G=ROOT/'Audio/Game';L=ROOT/'Audio/Playlist';G.mkdir(exist_ok=True);L.mkdir(exist_ok=True);SR=44100;rng=np.random.default_rng(5);tau=2*np.pi
def find(folder,word):
 f=sorted(glob.glob(glob.escape(folder)+'/*'+glob.escape(word)+'*'));assert f,word;return f[-1]
def load(f,rate=SR):
 s=aud.Sound(f);d=np.array(s.data(),float);r=s.specs[0]
 if r!=rate:
  t=np.arange(0,len(d)-1,r/rate);i=t.astype(int);w=(t-i)[:,None];d=d[i]*(1-w)+d[i+1]*w
 return d
def save(path,d,peak=.8,rate=SR):
 d=np.asarray(d,float);d=d if d.ndim==2 else d[:,None];m=abs(d).max();d=d*(peak/m if peak else 1);assert np.isfinite(d).all()
 with wave.open(str(path),'wb') as w:w.setnchannels(d.shape[1]);w.setsampwidth(2);w.setframerate(int(rate));w.writeframes((np.clip(d,-1,1)*32767).astype('<i2').tobytes())
 return len(d)/rate
def band(x,lo,hi):
 X=np.fft.rfft(x,axis=0);f=np.fft.rfftfreq(len(x),1/SR);g=1/(1+(f/max(hi,1))**8)*(1-1/(1+(f/max(lo,1))**8) if lo else 1);return np.fft.irfft(X*(g[:,None] if x.ndim>1 else g),len(x),axis=0)
def loop(x,start,length,fade=.22):
 """Cut a steady stretch and blend its tail into its head, so it repeats without a click."""
 n=int(length*SR);f=int(fade*SR);s=int(start*SR);y=x[s:s+n+f].copy();r=np.sqrt(np.linspace(0,1,f));r=r[:,None] if y.ndim>1 else r;y[:f]=y[:f]*r+y[n:n+f]*r[::-1];return y[:n]
def level(x,win=.12):
 """Hold the loudness of a loop steady, so it does not pump as it repeats."""
 m=x if x.ndim==1 else x.mean(1);k=int(win*SR);p=np.concatenate([m[-k:],m,m[:k]])**2;c=np.convolve(p,np.ones(k)/k,'same')[k:-k];e=np.sqrt(c)+1e-5;g=np.median(e)/e;g=np.clip(g,.4,2.5);return x*(g if x.ndim==1 else g[:,None])
def steadiest(x,length,lo=0,hi=None,loud=False):
 """The stretch whose tone changes least."""
 m=x.mean(1);n=2048;h=1024;fr=np.array([abs(np.fft.rfft(m[i:i+n]*np.hanning(n)))[:400] for i in range(0,len(m)-n,h)]);e=fr.sum(1);w=int(length*SR/h);best=None
 for i in range(0,len(fr)-w):
  t=i*h/SR
  if t<lo or (hi and t+length>hi) or e[i:i+w].min()<.18*e.max():continue
  q=fr[i:i+w]/(e[i:i+w,None]+1e-9);cost=np.linalg.norm(q-q.mean(0),axis=1).mean()/(1e-9+np.linalg.norm(q.mean(0)))-(.35*e[i:i+w].mean()/e.max() if loud else 0)
  if best is None or cost<best[0]:best=(cost,t)
 return best[1]
report={}
for name,word in (('ATV','atv.'),('Bike','DirtBike.'),('Kart','Small Kart.')):
 x=load(find(a[1],word));n=.9;t=steadiest(x,n+.25,loud=True);y=level(band(loop(x,t,n),35,9000));save(G/('Engine%s.wav'%name),y.mean(1),.75);report[name]=round(t,2)
x=load(find(a[1],'skirrts drift.'));save(G/'DriftLoop.wav',level(loop(x,.35,.8,.2)).mean(1),.6);save(G/'Skid.wav',x[:int(1.3*SR)].mean(1)*np.linspace(1,0,int(1.3*SR))**.7,.7)
x=load(find(a[1],'bells.'));save(G/'Pickup.wav',x[:int(1.7*SR)]*np.r_[np.ones(int(1.2*SR)),np.linspace(1,0,int(1.7*SR)-int(1.2*SR))][:,None],.7)
def T(s):return np.arange(int(s*SR))/SR
def noise(s):return rng.standard_normal(int(s*SR))
def bell(f,s,d=.35):
 t=T(s);return sum(g*np.sin(tau*f*k*t)*np.exp(-t/(d/k**.6)) for k,g in ((1,1),(2.01,.5),(2.98,.32),(4.2,.2),(5.4,.12)))
def place(out,x,at,g=1.):
 i=max(0,int(at*SR));n=min(len(x),len(out)-i);out[i:i+n]+=x[:n]*g
# Train: a warm three-note steam whistle, "choo ... choo", and a chuffing loop.
def whistle(s):
 t=T(s);env=np.minimum(1,t/.09)*np.minimum(1,(s-t)/.16);bend=1-.05*np.exp(-t/.07)-.03*np.clip((t-(s-.2))/.2,0,1);ph=np.cumsum(bend)/SR;v=1+.006*np.sin(tau*5.3*t);x=sum(g*np.sin(tau*f*h*ph*v+q) for f,q in ((311,0),(370,1),(466,2),(554,.5)) for h,g in ((1,1.),(2,.35),(3,.16),(4,.06)));return (x*.16+band(noise(s),400,3200)*.24)*env
o=np.zeros(int(3.1*SR));place(o,whistle(.55),0);place(o,whistle(1.5),.78)
for d,g in ((.19,.28),(.37,.17),(.61,.1)):o[int(d*SR):]+=g*o[:-int(d*SR)]
save(G/'ChooChoo.wav',band(o,120,6500),.8)
o=np.zeros(int(1.2*SR))
for k in range(4):
 t=T(.3);c=band(noise(.3),90,2600)*np.exp(-t/.075)*np.minimum(1,t/.012)*(1. if k%4==0 else .7);c+=.8*np.sin(tau*62*t)*np.exp(-t/.06);place(o,c,k*.3)
save(G/'Chuff.wav',o,.6)
# Rink rave: 128 bpm, four bars, built only from sounds made here.
B=60/128;n=int(round(16*B*SR));o=np.zeros((n,2));t=T(.32)
kick=np.sin(tau*(47*t+38*.045*(1-np.exp(-t/.045))))*np.exp(-t/.13);hat=band(noise(.09),6500,16000)*np.exp(-T(.09)/.022);clap=band(noise(.2),900,5200)*np.exp(-T(.2)/.055)
def put(x,beat,g,pan=0.):
 i=int(beat*B*SR)%n;idx=(i+np.arange(len(x)))%n;o[idx,0]+=x*g*(1-pan)*.8;o[idx,1]+=x*g*(1+pan)*.8
def saw(f,s,d):
 t=T(s);return band(sum(np.sin(tau*f*q*k*t)/k for q in (.996,1.004) for k in range(1,9)),40,2600)*np.exp(-t/d)*np.minimum(1,t/.004)
note=lambda m:440*2**((m-69)/12)
for b in range(16):
 put(kick,b,1.05);put(hat,b+.5,.34,.3 if b%2 else -.3)
 if b%2:put(clap,b,.5)
 root=(45,41,48,43)[b//4]
 for k in (.25,.5,.75):put(saw(note(root),.2,.12),b+k,.23)
 chord=((57,60,64),(57,60,65),(55,60,64),(55,59,62))[b//4]
 for k in range(4):put(bell(note(chord[(b+k)%3]+12*(1+(k==3))),.5,.16),b+k/4,.11,(-.5,.5,-.2,.2)[k])
save(G/'RaveLoop.wav',np.tanh(o*.85),.7)
# Race sounds.
save(G/'Beep.wav',bell(660,.42,.12),.55);save(G/'Go.wav',bell(1320,.95,.3)+.6*bell(990,.95,.3),.65)
t=T(1.2);w=noise(1.2);f=np.linspace(0,1,len(t));save(G/'Boost.wav',(band(w,300,1500)*(1-f)+band(w,900,6500)*f*(1-f)*2.2)*np.minimum(1,t/.03)*np.exp(-t/.5)+.5*np.sin(tau*(90*t+130*t*t))*np.exp(-t/.4),.75)
t=T(.4);save(G/'Bump.wav',np.sin(tau*(58*t+3*np.exp(-t/.03)))*np.exp(-t/.09)+.5*band(noise(.4),200,2200)*np.exp(-t/.035),.7)
for k,m in enumerate((76,81,88)):save(G/('Spark%d.wav'%(k+1)),np.r_[bell(note(m),.07,.1),bell(note(m+7),.5,.18)],.5)
o=np.zeros(int(.9*SR))
for k,m in enumerate((72,69,64,57)):place(o,bell(note(m),.4,.12),k*.12)
save(G/'Spin.wav',o,.6)
o=np.zeros(int(2.6*SR))
for k,m in enumerate((67,72,76,79,84,79,84,91)):place(o,bell(note(m),1.2,.4),k*.15,.8)
save(G/'Finish.wav',o,.75)
o=np.zeros(int(4*SR))
for k in range(26):place(o,bell(rng.choice([2093,2349,2637,3136])*rng.uniform(.995,1.005),.3,.06),k*.15+rng.uniform(-.01,.01),(.9 if k%2 else .55))
save(G/'SleighBells.wav',o*np.minimum(1,np.minimum(T(4)/.5,(4-T(4))/.9)),.5)
# Songs: same loudness for every track, then a soft limit so none clip.
songs={}
# Songs in "Game Music Mix" win; otherwise the ones in Playlists and the Music folder. Commercial releases stay out of the game.
found=[f for d in (a[2]+'/Game Music Mix',a[2]+'/Playlists',a[2],str(ROOT/'playlist music fold')) for f in sorted(glob.glob(d+'/*')) if f.lower().endswith(('.mp3','.wav','.flac','.ogg')) and 'caramell' not in f.lower()]
import re
SONGS=[(f,re.sub(r'(ElevenLabs_audio_elevenlabs-music-v[\d-]+_|_\d{4}-\d\d-\d\dT[\d_]+|-$)','',Path(f).stem).replace('_',' ').strip(' -')) for f in found]
for f,name in SONGS:
 x=load(f);g=.13/np.sqrt((x**2).mean());y=x*g;y=np.where(abs(y)>.6,np.sign(y)*(.6+.35*np.tanh((abs(y)-.6)/.35)),y);k=int(.02*SR);y[:k]*=np.linspace(0,1,k)[:,None];k=int(1.5*SR);y[-k:]*=np.linspace(1,0,k)[:,None];songs[name]=round(save(L/(re.sub('[^A-Za-z0-9]','',name.title())+'.wav'),y,None),1)
print('ENGINES cut at',report);print('SONGS',songs)
for f in sorted(G.glob('*.wav')):
 with wave.open(str(f)) as w:d=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,w.getnchannels())/32768
 m=d.mean(1);print('SND',f.name,'%.2fs'%(len(m)/SR),'peak %.2f'%abs(d).max(),'rms %.3f'%np.sqrt((m**2).mean()),'seam %.3f'%abs(m[0]-m[-1]),'usual step %.3f'%np.percentile(abs(np.diff(m)),99))
