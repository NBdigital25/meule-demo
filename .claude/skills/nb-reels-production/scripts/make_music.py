# Musique originale synthétisée (aucun échantillon externe) : libre d'usage commercial pour NB Digital.
# usage : python3 make_music.py out.wav duree_s bpm style(chaud|froid) [repères de transitions en secondes, séparés par des virgules]
import numpy as np, sys, wave
out=sys.argv[1];D=float(sys.argv[2]);BPM=float(sys.argv[3]);style=sys.argv[4];marks=[float(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 and sys.argv[5] else []
SR=48000;N=int(D*SR);t=np.arange(N)/SR;L=np.zeros(N);R=np.zeros(N);beat=60/BPM
rng=np.random.default_rng(7)
def env(n,a,d):e=np.ones(n);ai=int(a*SR);e[:ai]=np.linspace(0,1,ai) if ai>0 else 1;e*=np.exp(-np.arange(n)/SR/d);return e
def add(sig,start,gl=1,gr=1):
    s=int(start*SR)
    if s<0:sig=sig[-s:];s=0
    e=min(N,s+len(sig))
    if s>=N or e<=s:return
    L[s:e]+=sig[:e-s]*gl;R[s:e]+=sig[:e-s]*gr
def kick():n=int(.45*SR);tt=np.arange(n)/SR;f=48+120*np.exp(-tt*28);return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.002,.16)*0.9
def snap():n=int(.25*SR);x=rng.standard_normal(n);x=np.convolve(x,np.ones(6)/6,'same');return x*env(n,.001,.05)*0.28
def hat():n=int(.08*SR);x=rng.standard_normal(n);x=np.diff(np.r_[0,x]);return x*env(n,.001,.018)*0.12
def note(fq,dur,kind='pad',amp=.1):
    n=int(dur*SR);tt=np.arange(n)/SR
    if kind=='pad':
        s=sum(np.sin(2*np.pi*fq*k*(1+.003*np.sin(tt*.7+k))*tt)/k**1.6 for k in range(1,7))
        e=np.minimum(1,tt/.8)*np.minimum(1,(dur-tt)/.9);return s*e*amp
    if kind=='bass':
        s=np.tanh(2.2*np.sin(2*np.pi*fq*tt))*0.6+np.sin(2*np.pi*fq/2*tt)*.4;return s*env(n,.005,.35)*amp
    if kind=='pluck':
        s=sum(np.sin(2*np.pi*fq*k*tt)*np.exp(-tt*(6+k*3))/k for k in range(1,6));return s*amp
m2f=lambda m:440*2**((m-69)/12)
if style=='chaud': prog=[(57,[57,60,64]),(53,[53,57,60]),(48,[52,55,60]),(55,[55,59,62])]   # La m, Fa, Do, Sol
else: prog=[(50,[50,57,62,65]),(46,[46,53,58,62]),(53,[53,60,64,69]),(48,[48,55,60,64])]    # Ré m(add9), Sib, Fa, Do : plus froid
bar=beat*4;nb=int(D/bar)+1
for b in range(nb):
    root,ch=prog[b%4];t0=b*bar
    for m in ch: add(note(m2f(m+12),bar+.9,'pad',.035),t0,.9,1.1)
    for q in range(4):
        tb=t0+q*beat
        if tb>D-.3:break
        intro=tb<bar*1   # première mesure : sans percussion lourde, le temps de l'accroche
        if not intro or q==3: add(kick()*(0.6 if intro else 1),tb)
        add(note(m2f(root-12),beat*.9,'bass',.16),tb)
        if q in(1,3) and not intro: add(snap(),tb,.8,1.2)
        for h in (0,.5): add(hat(),tb+h*beat,1.15,.85)
    if style=='froid':
        for k,m in enumerate([ch[-1]+12,ch[-2]+12,ch[-1]+24,ch[1]+12]): add(note(m2f(m),.8,'pluck',.05),t0+k*beat+beat*.5,1.2,.8)
# montées de bruit (grésillement / souffle) avant chaque transition, puis impact
for mk in marks:
    n=int(1.2*SR);x=rng.standard_normal(n);tt=np.arange(n)/SR;x=np.convolve(x,np.ones(3)/3,'same')*(tt/1.2)**2*.25
    add(x,mk-1.2,1,1);add(kick()*1.1,mk);add(note(m2f(81 if style=='chaud' else 86),1.2,'pluck',.12),mk)
# fondu de fin, normalisation, légère saturation douce
fo=int(1.8*SR);L[-fo:]*=np.linspace(1,0,fo);R[-fo:]*=np.linspace(1,0,fo)
mx=max(np.abs(L).max(),np.abs(R).max());L=np.tanh(L/mx*1.2)*.89;R=np.tanh(R/mx*1.2)*.89
data=(np.stack([L,R],1)*32767).astype('<i2')
w=wave.open(out,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes(data.tobytes());w.close();print('ok',out,D)
