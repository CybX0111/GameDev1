"""The opening video: plays once when the game starts, then fades into the character select. Any button skips it.
To change it, replace Content/Movies/Intro.mp4 and the sound /Game/Spirit/Intro/IntroSound."""
import unreal as u
from pathlib import Path
FILE=Path(__file__).resolve().parent.parent/'Movies'/'Intro.mp4';ROOT='/Game/Spirit/Intro/'
class Intro:
 def __init__(self,session):
  self.s=session;self.age=self.show=0.;self.sound=None;self.state='wait';self.player=u.load_asset(ROOT+'MP_Intro');mat=u.load_asset(ROOT+'M_Intro');self.screen=u.load_asset(ROOT+'MT_Intro')
  if not FILE.exists() or not self.player or not mat or not self.screen or not session.lens:raise RuntimeError('Intro video files are missing')
  self.mat=u.MaterialLibrary.create_dynamic_material_instance(session.w,mat);self.show=1.
  self.screen.set_media_player(self.player) # the saved link is not kept between runs
  self.player.close();self.player.open_file(str(FILE));self.fit();session.lens.add_or_update_blendable(self.mat,1.)
  if session.audio:session.audio.line_up() # load the first song now, while the screen is black
 def music(self):
  """The playlist comes in underneath as the video's own sound fades, so there is never a silent gap."""
  return self.state=='fade' or self.state=='play' and self.age>4.1
 def fit(self):
  """Fill the window without stretching; a window that is not 16:9 trims the edges."""
  w,h=self.s.pc.get_viewport_size();k=max(1,w)/max(1,h)/(16/9);self.mat.set_vector_parameter_value('Fit',u.LinearColor(min(1,k),min(1,1/k),0,0));self.mat.set_scalar_parameter_value('Show',self.show)
 def tick(self,dt,skip,ready):
  """Returns False once the video is over and gone."""
  self.age+=dt
  if self.state=='wait': # black until the track pieces are loaded, so the video does not stutter
   if skip or self.age>6:self.leave()
   elif self.player.is_ready() and self.age>.3 and (ready or self.age>3):
    self.player.play();self.state='play';self.age=0.;clip=u.load_asset(ROOT+'IntroSound')
    if clip:self.sound=u.GameplayStatics.spawn_sound2d(self.s.w,clip,.9,1.,0.,None,False,True)
  elif self.state=='play':
   if skip or self.age>6.35 or (self.age>1 and not self.player.is_playing()):self.leave()
  if self.state=='fade':
   self.show=max(0.,self.show-dt/.45)
   if self.show<=0:self.close();return False
  self.fit();return True
 def leave(self):
  self.state='fade'
  if self.player.is_playing():self.player.pause()
  if self.sound:self.sound.fade_out(.4,0.)
 def close(self):
  if self.player:self.player.close()
  try:self.s.lens.remove_blendable(self.mat)
  except Exception:pass
