import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
SR=44100; rng=np.random.default_rng(7)
def mtof(m): return 440*2**((m-69)/12)
def lp(x,fc,o=2): return sosfilt(butter(o,min(fc,SR/2-100)/(SR/2),'low',output='sos'),x)
def hp(x,fc,o=2): return sosfilt(butter(o,fc/(SR/2),'high',output='sos'),x)
def saw(f,n,ph0=0.0):
    ph=(ph0+np.cumsum(np.full(n,f/SR)))%1.0; return 2*ph-1
def env(n,a=.005,r=.08,dec=None):
    t=np.arange(n)/SR; e=np.minimum(1,t/a) if a>0 else np.ones(n)
    if dec: e*=np.exp(-t*dec)
    rr=min(n,int(r*SR)); e[-rr:]*=np.linspace(1,0,rr); return e
def supersaw(m,dur,voices=7,spread=.22,fc=6000,a=.005,r=.12):
    n=int(dur*SR); x=np.zeros(n)
    for v in range(voices):
        det=(v-(voices-1)/2)/((voices-1)/2)*spread  # semitones
        x+=saw(mtof(m+det),n,rng.random())
    x+=0.6*np.sin(2*np.pi*mtof(m-12)*np.arange(n)/SR)
    return lp(x/voices,fc)*env(n,a,r)
def pluck(m,dur):
    n=int(dur*SR); x=saw(mtof(m),n)+saw(mtof(m+.08),n,.3)
    return lp(x*.5,3500)*env(n,.002,.05,dec=9)
def kick():
    t=np.arange(int(.3*SR))/SR; f=50+140*np.exp(-t*30); ph=2*np.pi*np.cumsum(f)/SR
    return np.tanh(1.8*np.sin(ph)*np.exp(-t*9))+rng.standard_normal(len(t))*np.exp(-t*500)*.3
def clap():
    t=np.arange(int(.25*SR))/SR; x=np.zeros(len(t))
    for d in (0,.012,.024):
        i=int(d*SR); x[i:]+=rng.standard_normal(len(t)-i)*np.exp(-np.arange(len(t)-i)/SR*(55 if d<.02 else 18))
    return hp(x,900)*.6
def hat(op=False):
    n=int((.16 if op else .04)*SR); t=np.arange(n)/SR
    return hp(rng.standard_normal(n),7000,4)*np.exp(-t*(14 if op else 90))*.35
def snare():
    t=np.arange(int(.12*SR))/SR
    return (hp(rng.standard_normal(len(t)),1500)*.5+np.sin(2*np.pi*200*t)*.4)*np.exp(-t*30)
def reverb(x,sec=1.2,wet=.25):
    n=int(sec*SR); ir=rng.standard_normal(n)*np.exp(-np.arange(n)/SR*4); ir=lp(ir,6000); ir/=np.sqrt((ir**2).sum())
    return x+wet*fftconvolve(x,ir)[:len(x)]

CH={'I':[0,4,7],'ii':[2,5,9],'iii':[4,7,11],'IV':[5,9,12],'V':[7,11,14],'vi':[9,12,16]}
TR={
 'hope':dict(title='희망',key=60,bpm=126,prog='I V vi IV'.split(),lead=72,hook=[
   [(4,0,.5),(7,.5,.5),(12,1,1),(11,2,.5),(7,2.5,.5),(4,3,1)],
   [(2,0,.5),(7,.5,.5),(11,1,1),(14,2,1),(11,3,1)],
   [(12,0,.5),(9,.5,.5),(12,1,1),(16,2,1.5),(14,3.5,.5)],
   [(12,0,1),(9,1,1),(7,2,1.5),(5,3.5,.5)]]),
 'sunrise':dict(title='새벽',key=65,bpm=124,prog='vi IV I V'.split(),lead=77,hook=[
   [(9,0,.75),(12,.75,.75),(16,1.5,1),(14,2.5,.5),(12,3,1)],
   [(5,0,.75),(9,.75,.75),(12,1.5,1),(14,2.5,1.5)],
   [(7,0,.75),(12,.75,.75),(16,1.5,1),(19,2.5,1.5)],
   [(14,0,.75),(16,.75,.75),(14,1.5,1),(11,2.5,.5),(7,3,1)]]),
 'rise':dict(title='도약',key=67,bpm=128,prog='IV V iii vi'.split(),lead=79,hook=[
   [(5,0,.5),(9,.5,.5),(12,1,.5),(14,1.5,.5),(12,2,1),(9,3,1)],
   [(7,0,.5),(11,.5,.5),(14,1,.5),(16,1.5,.5),(14,2,2)],
   [(4,0,.5),(7,.5,.5),(11,1,.5),(12,1.5,.5),(11,2,1),(7,3,1)],
   [(9,0,.5),(12,.5,.5),(16,1.5,1),(14,2.5,.5),(12,3,1)]]),
}
def build(key,out):
    S=TR[key]; B=60/S['bpm']; bars=20; N=int((bars*4*B+1.5)*SR)
    pad=np.zeros(N); pl=np.zeros(N); ld=np.zeros(N); bs=np.zeros(N); dr=np.zeros(N); fx=np.zeros(N)
    def put(buf,sig,beat,g=1):
        i=int(beat*B*SR); n=min(len(sig),N-i)
        if n>0: buf[i:i+n]+=sig[:n]*g
    K,C,H,OH,SN=kick(),clap(),hat(),hat(True),snare()
    INTRO,BUILD,DROP,OUT=0,4,8,16
    for bar in range(bars):
        s=bar*4; ch=CH[S['prog'][bar%4]]; root=S['key']
        sec='intro' if bar<BUILD else 'build' if bar<DROP else 'drop' if bar<OUT else 'out'
        # 패드/코드
        if sec in('intro','build','out'):
            for i in ch: put(pad,supersaw(root+i-12,4*B+.05,fc=1800 if sec!='build' else 1800+ (bar-BUILD)*900,a=.15,r=.3),s,.5)
        else:
            for k in range(8):  # 드롭: 8분 스탭 코드
                for i in ch: put(pad,supersaw(root+i,B*.45,fc=7000,a=.003,r=.05),s+k*.5,.55)
        # 플럭 아르페지오
        if sec!='drop' or True:
            arp=[ch[0],ch[1],ch[2],ch[1]+12,ch[2],ch[1],ch[0]+12,ch[2]]
            for k in range(8): put(pl,pluck(root+arp[k],B*.5),s+k*.5,.5 if sec!='drop' else .3)
        # 리드 훅
        if sec=='drop' or (sec=='build' and bar>=BUILD+2):
            g=1 if sec=='drop' else .35
            for o,b,d in S['hook'][bar%4]:
                put(ld,supersaw(S['lead']+o,d*B*.95,voices=5,spread=.15,fc=8000 if sec=='drop' else 2500,r=.06),s+b,g)
        # 베이스 (드롭: 오프비트)
        if sec=='drop':
            for k in range(4):
                n=int(B*.45*SR); x=saw(mtof(root+ch[0]-24),n)*.6+np.sin(2*np.pi*mtof(root+ch[0]-36)*np.arange(n)/SR)
                put(bs,lp(x,900)*env(n,.003,.05),s+k+.5,.9)
        # 드럼
        if sec=='intro' and bar>=2:
            for k in range(4): put(dr,H,s+k+.5,.6)
        if sec=='build':
            for k in range(4): put(dr,K,s+k,.55)
            step={0:1,1:.5,2:.25,3:.125}[bar-BUILD]
            nst=int(4/step)
            for j in range(nst): put(dr,SN,s+j*step,.25+.6*(j/nst)*( (bar-BUILD+1)/4))
        if sec=='drop':
            for k in range(4):
                put(dr,K,s+k,1.0); put(dr,OH,s+k+.5,.5)
                for q in (.25,.75): put(dr,H,s+k+q,.35)
            put(dr,C,s+1,.9); put(dr,C,s+3,.9)
            if bar==DROP: put(fx,hp(rng.standard_normal(int(2*SR)),400)*np.exp(-np.arange(int(2*SR))/SR*2)*.25,s)
        if sec=='out' and bar<OUT+2:
            for k in range(4): put(dr,K,s+k,.7*(1-(bar-OUT)*.4)); put(dr,H,s+k+.5,.4)
    # 라이저 (빌드 4마디)
    bs0=int(BUILD*4*B*SR); n=int(16*B*SR); rz=np.zeros(n)
    seg=int(.25*SR)
    for i in range(0,n,seg):
        fc=300+ (i/n)**2*9000; ch_=rng.standard_normal(min(seg,n-i))
        rz[i:i+len(ch_)]=sosfilt(butter(2,[fc/(SR/2),min(fc*1.6,SR/2-200)/(SR/2)],'band',output='sos'),ch_)
    rz*=np.linspace(0,1,n)**2*.5; fx[bs0:bs0+n]+=rz
    # 사이드체인 (드롭 구간 킥마다)
    sc=np.ones(N); d0,d1=int(DROP*4*B*SR),int(OUT*4*B*SR); bl=int(B*SR)
    shape=1-.75*np.exp(-np.arange(bl)/SR/.07)
    for i in range(d0,d1,bl): sc[i:i+bl]=shape[:min(bl,N-i)]
    music=reverb(pad*sc*.9+pl*.8,1.4,.3)+reverb(ld,1.0,.22)*.9+bs*sc*.9
    mix=music*.7+dr*.85+fx
    mix=np.stack([mix,mix],1); mix/=np.max(np.abs(mix))+1e-9
    tmp=key+'_mix.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s16le',tmp],input=(mix*.9).astype(np.float32).tobytes(),check=True)
    dur=N/SR
    subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-af',f'acompressor=threshold=-14dB:ratio=2.5:attack=10:release=120,afade=t=out:st={dur-2}:d=2,loudnorm=I=-13:TP=-1:LRA=7','-ar',str(SR),out],check=True)
    return dur
if __name__=='__main__': print(build(sys.argv[1],sys.argv[2]))
