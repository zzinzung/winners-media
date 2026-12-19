import sys, random, subprocess, numpy as np, mido
sys.argv_saved=sys.argv; sys.argv=['x']
from drill import P, NOTE
sys.argv=sys.argv_saved
import os
HARD=os.environ.get('HARD')=='1'
SR=44100; G_O,G_D,G_B=(0.7,1.25,0.6) if HARD else (0.5,1.15,0.5); BPM=145 if HARD else 144; BEAT=60/BPM
def rootn(bn): return NOTE[bn.rstrip('m')]
def isminor(S,bn): return bn.endswith('m') or S.get('minor',True)
def mtof(m): return 440*2**((m-69)/12)

def orch_midi(S, total, start, path):
    TPB=480; ev=[]; random.seed(1)
    def add(b,m): ev.append((max(0,int(b*TPB)),m))
    def note(ch,p,b,d,v):
        add(b+random.randint(-3,3)/TPB,mido.Message('note_on',channel=ch,note=p,velocity=v)); add(b+d,mido.Message('note_off',channel=ch,note=p,velocity=0))
    lead=S['mel_prog']; lead2=49 if lead==48 else 48
    for ch,p in [(0,lead),(1,lead2),(2,52),(3,42),(4,0),(5,61)]: add(0,mido.Message('program_change',channel=ch,program=p))
    for ch,v,r in [(0,108,70),(1,70,80),(2,62,100),(3,74,70),(4,60,60),(5,110,40)]:
        add(0,mido.Message('control_change',channel=ch,control=7,value=v)); add(0,mido.Message('control_change',channel=ch,control=91,value=r))
    L=sum(d for _,d in S['mel']); nb=len(S['bass']); slot=L/nb
    b=start; segs=[]
    # 인트로: 첫 프레이즈 절반을 조용히
    t=0
    for p,d in S['mel']:
        if t>=start: break
        if p is not None: note(0,p,t,d*.95,60); 
        t+=d
    while b+L<=total-4:
        t=b
        for p,d in S['mel']:
            if p is not None:
                note(0,p,t,d*.95,96); note(1,p-12 if lead!=0 else p+12,t,d*.95,64)
                if lead==0: note(4,p-12,t,d*.95,40)
            t+=d
        b+=L
    end=b
    bar=0
    while bar*4<total:
        s=bar*4
        bn=S['bass'][int(((s-start)%L)//slot)%nb] if s>=start else S['bass'][0]
        base=48+((rootn(bn)-48)%12); minor=[0,3,7] if isminor(S,bn) else [0,4,7]
        for i in minor: note(2,base+i,s,4,52 if s>=start else 40)
        note(3,base-12,s,4,70)
        if HARD and s>=start and s<end:
            for hb in (0,2.5):
                for i in minor: note(5,base-12+i,s+hb,.35,118)
        bar+=1
    mid=mido.MidiFile(ticks_per_beat=TPB); tr=mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM)))
    ev.sort(key=lambda x:(x[0],x[1].type=='note_on')); now=0
    for tt,m in ev: tr.append(m.copy(time=tt-now)); now=tt
    mid.save(path); return end

rng=np.random.default_rng(3)
def kick():
    t=np.arange(int(.28*SR))/SR; f=48+110*np.exp(-t*38); ph=2*np.pi*np.cumsum(f)/SR
    click=rng.standard_normal(len(t))*np.exp(-t*400)*0.5
    return np.tanh(2.6*np.sin(ph)*np.exp(-t*12)+click)*1.0
def snare():
    t=np.arange(int(.22*SR))/SR; nz=rng.standard_normal(len(t)); nz=np.diff(nz,prepend=0)
    s=nz*np.exp(-t*20)*0.45+np.sin(2*np.pi*185*t)*np.exp(-t*32)*0.6
    clap=np.zeros(len(t))
    for d in (0,.011,.022):
        i=int(d*SR); n=len(t)-i; clap[i:]+=np.diff(rng.standard_normal(n),prepend=0)*np.exp(-np.arange(n)/SR*60)*0.35
    return (s+clap)*0.8
def hat(open_=False):
    n=int((.18 if open_ else .045)*SR); t=np.arange(n)/SR
    x=rng.standard_normal(n); x=np.diff(np.diff(x,prepend=0),prepend=0)
    return x*np.exp(-t*(18 if open_ else 95))*0.18
def place(buf,sig,b,g=1.0):
    i=int(b*BEAT*SR)
    if i>=len(buf): return
    n=min(len(sig),len(buf)-i); buf[i:i+n]+=sig[:n]*g

def render808(notes,length):
    """notes: (start_beat, dur_beat, midi, glide_from or None)"""
    out=np.zeros(length)
    for st,du,m,gf in notes:
        n=int(du*BEAT*SR); i=int(st*BEAT*SR)
        if i>=length: continue
        n=min(n,length-i); t=np.arange(n)/SR
        f=np.full(n,mtof(m))
        if gf is not None:
            g=int(.09*SR); f[:g]=mtof(gf)+(mtof(m)-mtof(gf))*np.linspace(0,1,g)[:min(g,n)] if g<=n else f[:g]
        ph=2*np.pi*np.cumsum(f)/SR
        env=np.exp(-t*(1.0 if HARD else 1.6))*np.minimum(1,t*400)
        rel=np.ones(n); r=int(.03*SR); rel[-r:]=np.linspace(1,0,r)
        out[i:i+n]+=np.tanh((4.2 if HARD else 2.6)*np.sin(ph)*env)*rel*0.75
    return out

def build(key,DUR,out):
    S=P[key]; total=DUR*BPM/60; start=8.0
    end=orch_midi(S,total,start,key+'_o.mid')
    subprocess.run(['fluidsynth','-ni','-q','-g','0.7','-r',str(SR),'-F',key+'_o.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',key+'_o.mid'],check=True)
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',key+'_o.wav','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).reshape(-1,2).astype(np.float64)
    N=int(DUR*SR)
    orch=np.zeros((N,2)); orch[:min(N,len(a))]=a[:N]
    dr=np.zeros(N); K,Sn,H,OH=kick(),snare(),hat(),hat(True)
    L=sum(d for _,d in S['mel']); nb=len(S['bass']); slot=L/nb
    notes=[]; bar=0
    while bar*4<total:
        s=bar*4; drop=s>=start; outro=s>=end
        # hats (intro에도)
        if not outro:
            for k in range(8):
                hb=s+k*.5
                if (bar%2==1 and k==5) or (bar%4==3 and k==6):
                    for j in range(3): place(dr,H,hb+j/6,0.9)
                elif bar%4==2 and k==3:
                    place(dr,H,hb,1); place(dr,H,hb+.25,0.7)
                else: place(dr,H,hb,1.0 if k%2==0 else 0.6)
            if bar%2==0 and drop: place(dr,OH,s+3.5,0.8)
        if HARD and not drop:
            for hb in (0,2): place(dr,K,s+hb,0.8); place(dr,K,s+hb+.3,0.55)
        if drop and not outro:
            place(dr,Sn,s+2,1.0)
            if bar%2==1: place(dr,Sn,s+3.75,0.55)
            for k in ([0,.75,2.5] if bar%2==0 else [0,1.75,3.25]): place(dr,K,s+k,1.0)
            place(dr,Sn,s+2,0.35); place(dr,H,s+1.25,0.9); place(dr,H,s+3.25,0.9); place(dr,H,s+2.75,0.7)
            if bar%4==3:
                for j in range(4): place(dr,Sn,s+3+j*.25,0.35+j*.15)
            if bar%8==7: place(dr,K,s+3.5,0.9)
            bn=S['bass'][int(((s-start)%L)//slot)%nb]; m=24+rootn(bn)
            if m<28: m+=12
            if bar%2==0: notes+= [(s,1.4,m,None),(s+1.5,.9,m,None),(s+2.5,1.4,m,None)]
            else: notes+= [(s,1.2,m,None),(s+1.25,.6,m+12,m),(s+1.75,.7,m,m+12),(s+2.5,.7,m,None),(s+3.25,.7,m+7,m)]
        elif outro and s<end+4:
            bn=S['bass'][0]; m=24+rootn(bn); m+= 12 if m<28 else 0
            notes.append((s,3.5,m,None)); place(dr,K,s,0.9)
        bar+=1
    b8=render808(notes,N)
    # 사이드체인 느낌: 킥/808 시작에 오케스트라 살짝 눌러줌
    duck=np.ones(N)
    for st,du,m,g in notes:
        i=int(st*BEAT*SR); n=min(int(.18*SR),N-i)
        if n>0: duck[i:i+n]=np.minimum(duck[i:i+n],0.6+0.4*np.linspace(0,1,n))
    orch=orch/(np.max(np.abs(orch))+1e-9)
    mix=orch*duck[:,None]*G_O*(1.0 if S.get('minor',True) else 1.7)+np.stack([dr,dr],1)*G_D+np.stack([b8,b8],1)*G_B
    mix/=np.max(np.abs(mix))+1e-9
    tmp=key+'_mix.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s16le',tmp],input=(mix*0.9).astype(np.float32).tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-af',f'acompressor=threshold=-14dB:ratio=2.5:attack=8:release=100,afade=t=out:st={DUR-2.5}:d=2.5,loudnorm=I=-13:TP=-1:LRA=7','-ar',str(SR),out],check=True)
if __name__=='__main__': build(sys.argv[1],float(sys.argv[2]),sys.argv[3])
