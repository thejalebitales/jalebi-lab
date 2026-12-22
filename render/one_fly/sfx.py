import numpy as np, wave
SR=44100; N=int(15*SR); y=np.zeros(N)
rng=np.random.default_rng(3)
def add(t,sig,g=1.0):
    i=int(t*SR); sig=sig*g; n=min(len(sig),N-i)
    if n>0: y[i:i+n]+=sig[:n]
def env(n,a=0.005,d=0.1): 
    t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def noise(dur,d): n=int(dur*SR); return rng.standard_normal(n)*env(n,0.003,d)
def thud(dur=0.25,f=90): n=int(dur*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*f*t*np.exp(-t*8))*env(n,0.002,0.08)+0.3*noise(dur,0.03)
def clink(f=1800): n=int(0.5*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*2.76*t))*env(n,0.001,0.12)*0.5
def whoosh(dur=0.25):
    n=int(dur*SR); x=rng.standard_normal(n); k=np.ones(40)/40; x=np.convolve(x,k,'same')*np.hanning(n); return x*3
def crash(): 
    n=int(0.9*SR); return (rng.standard_normal(n)*env(n,0.002,0.18)*1.2 + np.sin(2*np.pi*70*np.arange(n)/SR)*env(n,0.002,0.2))
f2t=lambda f:(f-1)/30.0
# fly buzz: amplitude envelope
t=np.arange(N)/SR; amp=np.zeros(N)
for a,b,g in [(0.2,4.4,0.5),(4.6,4.9,0.15),(5.0,9.0,0.4),(9.2,12.0,0.45),(12.0,13.2,0.35),(13.2,15,0.0)]:
    amp[int(a*SR):int(b*SR)]=g
buzz=(np.sin(2*np.pi*(190+25*np.sin(2*np.pi*3*t))*t)+0.5*np.sin(2*np.pi*380*t))*0.04*amp
# mute while fly rests on mug / monitor
for a,b in [(f2t(134),f2t(148)),(f2t(213),f2t(228))]: buzz[int(a*SR):int(b*SR)]*=0.05
y+=buzz
# typing ticks 0..1.6s
for k in np.arange(0.2,1.6,0.11): add(k,noise(0.02,0.006),0.15)
for f in (78,): add(f2t(f)-0.08,whoosh(0.22),0.12); add(f2t(f)+0.02,thud(0.12,200),0.15)
add(f2t(88),thud(0.15,260),0.2)
add(f2t(148)-0.1,whoosh(0.2),0.15); add(f2t(150),thud(0.2,120),0.35); add(f2t(150),clink(2100),0.4)
add(f2t(176),clink(1500),0.45); add(f2t(180),clink(1900),0.25); add(f2t(185),clink(2300),0.12)
add(f2t(228)-0.1,whoosh(0.25),0.2); add(f2t(232),thud(0.25,110),0.35)
add(f2t(246),thud(0.2,80),0.25); add(f2t(262),crash(),0.7); add(f2t(264),clink(900),0.3)
for f in range(290,366,16): add(f2t(f),thud(0.12,70),0.18)
for f in range(293,366,16): add(f2t(f),thud(0.12,60),0.12)
add(f2t(400),thud(0.3,60),0.1)
# silence-beat room tone slight
y+=rng.standard_normal(N)*0.003
y/= max(1e-6,np.abs(y).max())*1.05
w=wave.open(__import__('sys').argv[1] if len(__import__('sys').argv)>1 else 'sfx.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32000).astype(np.int16).tobytes()); w.close()
print('ok')
