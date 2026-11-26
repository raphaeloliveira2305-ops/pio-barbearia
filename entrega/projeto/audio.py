import numpy as np, wave, sys, os
SR=48000; D=30.0; N=int(SR*D)
A=sys.argv[1]
def load(p):
    w=wave.open(p); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768
    if w.getnchannels()==2: x=x.reshape(-1,2).mean(1)
    t=np.arange(int(len(x)*SR/sr))*sr/SR
    return np.interp(t,np.arange(len(x)),x)
def norm(x,peak=0.7):
    return x/np.max(np.abs(x))*peak
def bp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X[(f<lo)|(f>hi)]=0; return np.fft.irfft(X,len(x))
rng=np.random.default_rng(7)
out=np.zeros(N)
def put(x,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(x)); out[i:j]+=x[:j-i]*g
# voices
l5=load(f'{A}/l5.wav'); l5=np.concatenate([l5[:int(4.66*SR)], l5[int(5.36*SR):int(6.40*SR)]])
V={'l1':(load(f'{A}/l1.wav'),0.00),'l2':(load(f'{A}/l2.wav'),3.30),'l3':(load(f'{A}/l3.wav'),9.00),
   'l4':(load(f'{A}/l4.wav'),20.95),'l5':(l5,24.30)}
for k,(x,t) in V.items():
    fade=np.ones(len(x)); n=int(0.01*SR); fade[-n:]=np.linspace(1,0,n)
    put(norm(x,0.72)*fade,t)
def env(n,a,d):
    t=np.arange(n)/SR; return (1-np.exp(-t/a))*np.exp(-t/d)
# send whoosh/pop
def send():
    n=int(0.18*SR); t=np.arange(n)/SR; f=500+2200*t/0.18
    s=np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.004,0.05)
    return s*0.35
def pop():
    n=int(0.12*SR); t=np.arange(n)/SR; f=900-300*t/0.12
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.002,0.03)*0.3
def click():
    n=int(0.05*SR); return bp(rng.standard_normal(n),1500,6000)*env(n,0.0005,0.006)*0.5
def paper(dur,dens=40,g=0.25):
    n=int(dur*SR); x=np.zeros(n)
    for _ in range(int(dens*dur)):
        i=rng.integers(0,n-2000); m=rng.integers(300,1800)
        x[i:i+m]+=rng.standard_normal(m)*env(m,0.0008,m/SR/4)*rng.uniform(0.3,1)
    x=bp(x,900,9000); sh=np.sin(np.linspace(0,np.pi,n))**0.6
    return x/np.max(np.abs(x))*g*sh
def scribble(dur):
    n=int(dur*SR); t=np.arange(n)/SR
    am=0.5+0.5*np.sin(2*np.pi*7*t+2*np.sin(2*np.pi*1.3*t)); am=np.clip(am,0,1)**2
    x=bp(rng.standard_normal(n),2500,8000)*am
    return x/np.max(np.abs(x))*0.10*np.minimum(1,np.minimum(t/0.05,(dur-t)/0.05))
def knock():
    n=int(0.25*SR); t=np.arange(n)/SR
    body=np.sin(2*np.pi*110*t)*np.exp(-t/0.05)+0.6*np.sin(2*np.pi*230*t)*np.exp(-t/0.03)
    tr=bp(rng.standard_normal(n),200,2500)*np.exp(-t/0.008)
    x=body+tr*0.8; return x/np.max(np.abs(x))*0.55
def creak(dur):
    n=int(dur*SR); t=np.arange(n)/SR
    f=180+60*np.sin(2*np.pi*0.7*t)
    pulses=(np.sin(2*np.pi*np.cumsum(f)/SR)>0.92).astype(float)
    x=bp(pulses+0.2*rng.standard_normal(n),300,3000)
    return x/np.max(np.abs(x))*0.06*np.sin(np.pi*t/dur)
def chair(dur):
    n=int(dur*SR); t=np.arange(n)/SR
    f=95+25*np.sin(2*np.pi*2.1*t)
    ph=np.cumsum(f)/SR; saw=2*(ph%1)-1
    grit=bp(rng.standard_normal(n),250,1800)
    am=(0.6+0.4*np.abs(np.sin(2*np.pi*5*t)))
    x=bp(saw,80,1500)*0.6+grit*0.7; x=x*am
    x=x/np.max(np.abs(x))*0.32
    sh=np.minimum(1,np.minimum(t/0.04,(dur-t)/0.12)); return x*sh
def clink():
    n=int(0.5*SR); t=np.arange(n)/SR
    x=sum(a*np.sin(2*np.pi*f*t)*np.exp(-t/d) for f,a,d in [(2350,1,0.18),(3710,0.5,0.1),(5200,0.3,0.06)])
    return x/np.max(np.abs(x))*0.12
def cabinet():
    n=int(0.12*SR); t=np.arange(n)/SR
    x=bp(rng.standard_normal(n),300,3000)*np.exp(-t/0.015)+np.sin(2*np.pi*160*t)*np.exp(-t/0.03)
    return x/np.max(np.abs(x))*0.2
# placement (must match video timeline)
put(send(),1.92)
put(click(),3.05)          # cut / tap
put(pop(),3.6); put(pop(),5.25)
put(click(),7.0)           # screen off
put(send(),8.55)
put(pop(),10.35)
put(paper(0.9,50,0.28),12.45)
put(paper(0.6,40,0.22),16.25)  # notes into envelope
put(paper(0.4,30,0.18),17.0)
put(scribble(1.05),17.7)
for k in (19.35,19.62,19.89): put(knock(),k)
put(creak(0.6),20.15)
put(chair(0.75),20.35)
put(cabinet(),22.75); put(clink(),23.25)
put(clink()*0.6,25.0)
# room tones: cool room 0-8 & 8-16 (low hum), warm kitchen 20-30
def tone(dur,lo,hi,g):
    n=int(dur*SR); x=bp(rng.standard_normal(n),lo,hi); x=x/np.max(np.abs(x))*g
    t=np.arange(n)/SR; return x*np.minimum(1,np.minimum(t/0.3,(dur-t)/0.3))
put(tone(19.2,60,400,0.012),0.0)
put(tone(10.0,100,2500,0.016),20.05)
out=np.clip(out,-0.98,0.98)
st=np.stack([out,out],1)
w=wave.open(sys.argv[2],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st*32767).astype(np.int16).tobytes()); w.close()
print('ok', len(l5)/SR)
