import sys; sys.path.insert(0,'/home/claude/painel-trafego/tools/reel_animado/v2')
import numpy as np
from scipy.io import wavfile
import som_estilos as s
SR=s.SR; bpm=124; b=60/bpm; bar=4*b
INTRO=2; MEL0=INTRO*bar
D=26.0; N=int(D*SR)
mus=np.zeros((N,2)); drm=np.zeros((N,2)); fx=np.zeros((N,2))
A=s.add; rng=np.random.default_rng(31)
# melody (Auld Lang Syne, tradicional) em beats, começa com anacruse no último tempo da intro
mel=[(67,1),(72,1.5),(72,.5),(72,1),(76,1),(74,1.5),(72,.5),(74,1),(76,1),(72,1.5),(72,.5),(76,1),(79,1),(81,3),(81,1),
     (79,1.5),(76,.5),(76,1),(72,1),(74,1.5),(72,.5),(74,1),(76,1),(72,1.5),(69,.5),(69,1),(67,1),(72,4)]
t=MEL0-b
for m,d in mel:
    A(mus,t,s.bell(m+12,min(1.2,d*b+.4)),.30,-.2); A(mus,t,s.pluck(m,d*b*.95),.22,.2); A(mus,t,s.piano([m],d*b+.3),.18)
    t+=d*b
END=t  # fim da melodia
# acordes por compasso (C maior)
C=[60,64,67];G=[59,62,67];F=[60,65,69];Am=[60,64,69]
prog=[C,G]+[C,G,C,F,C,G,F,C]+[F,G,C]
roots={tuple(C):36,tuple(G):43,tuple(F):41,tuple(Am):45}
nb=int(np.ceil(D/bar))
for i in range(min(nb,len(prog))):
    t0=i*bar; ch=prog[i]
    A(mus,t0,s.pad([n+12 for n in ch],bar),.10)
    for k in range(8):  # piano house nos contratempos
        if k%2==1 or (i>=INTRO and k in (0,)):
            A(mus,t0+k*b/2,s.piano([n+12 for n in ch],b*.45),.22 if i>=INTRO else .14)
    if i>=1:
        for k in range(4): A(mus,t0+k*b+b/2,s.bassnote(roots[tuple(ch)],b*.45,'saw'),.40)
# bateria
for k in range(int(D/b)+1):
    tb=k*b; i=int(tb//bar)
    full = i>=INTRO-1 and tb<D-1.0
    if full: A(drm,tb,s.kick(),.9)
    if (k%4 in (1,3)) and i>=INTRO-1: A(drm,tb,s.clap(),.5)
    if i>=INTRO-1: A(drm,tb+b/2,s.hat(.05,True),.22)
    for q in range(4):  # guizos (sleigh bells) em semicolcheias
        A(drm,tb+q*b/4,s.shaker()*1.2+s.hat(.02)[:3969]*.5,.32 if q%2 else .18,.3)
# pump (sidechain) na música
env=np.ones(N); tt=np.arange(N)/SR; ph=(tt%b)/b
pump=1-.45*np.exp(-ph*9)
st=int((INTRO-1)*bar*SR); env[st:]=pump[st:]
mus*=env[:,None]
# fx: contagem/riser na intro, foguetes e crepitar no fim
A(fx,0.0,s.fx('riser',INTRO*bar-.1),.25)
def crackle(t0,n=60):
    for j in range(n):
        tc=t0+rng.uniform(0,1.4); l=int(.015*SR); x=s.hp(rng.standard_normal(l),3000)*np.exp(-np.arange(l)/SR*300)
        A(fx,tc,x,rng.uniform(.08,.2),rng.uniform(-.8,.8))
for t0 in [MEL0-.05, END, END+bar*.5, END+bar, END+bar*1.5, END+bar*2]:
    A(fx,t0-.8,s.fx('whoosh',None),.12,rng.uniform(-.5,.5)); A(fx,t0,s.fx('bass_drop',None),.35); crackle(t0+.05)
A(fx,END+2*bar,s.bell(84,2.5),.25); A(fx,END+2*bar,s.bell(91,2.5),.2)
# acorde final aberto
A(mus,END+2*bar,s.piano([48,60,64,67,72,76],3.0),.5)
mix=mus*.8+drm*.7+fx
fo=int(SR*1.5); mix[-fo:]*=np.linspace(1,0,fo)[:,None]
mix/=np.max(np.abs(mix))*1.08
wavfile.write('festa.wav',SR,(mix*32767).astype(np.int16)); print('END',END)
