import sys, re, random, subprocess, numpy as np, mido
from scipy.signal import butter, sosfilt, fftconvolve
SR=44100; rng=np.random.default_rng(11)
NOTE={'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
def n(s): m=re.match(r'([A-G][#b]?)(-?\d)',s); return 12*(int(m.group(2))+1)+NOTE[m.group(1)]
def seq(s): return [(None if a=='r' else n(a),float(d)) for a,d in (t.split(':') for t in s.split())]
def lp(x,fc,o=2): return sosfilt(butter(o,fc/(SR/2),'low',output='sos'),x)
def hp(x,fc,o=2): return sosfilt(butter(o,fc/(SR/2),'high',output='sos'),x)
T={
 'yeoun':dict(title='여운',bpm=84,keys=0,lead=0,pad=None,
   chords=[['F3','A3','C4','E4'],['E3','G3','B3','D4'],['D3','F3','A3','C4'],['C3','E3','G3','B3']],
   mel=seq('E5:1.5 C5:.5 A4:1 G4:1 G4:1.5 B4:.5 D5:1 B4:1 A4:1.5 C5:.5 F5:1 E5:.5 D5:.5 E5:3 r:1 '
           'E5:1 F5:.5 E5:.5 C5:1 A4:1 B4:1 D5:.5 E5:.5 G5:1.5 F5:.5 E5:1 D5:1 C5:1 A4:1 B4:2 C5:2')),
 'golmok':dict(title='골목',bpm=78,keys=4,lead=0,pad=None,
   chords=[['A2','G3','C4','E4'],['F2','E3','A3','C4'],['C3','G3','B3','E4'],['G2','D3','B3','E4']],
   mel=seq('C5:1 E5:1 A5:1.5 G5:.5 A5:1 G5:.5 E5:.5 C5:2 E5:1.5 D5:.5 E5:1 G5:1 D5:3 r:1 '
           'C5:.5 D5:.5 E5:1 A5:1 B5:1 C6:1.5 B5:.5 A5:1 E5:1 G5:1 E5:1 D5:1 C5:1 B4:2 A4:2')),
 'gwiga':dict(title='귀가',bpm=88,keys=0,lead=40,pad=48,
   chords=[['Eb3','G3','Bb3','D4'],['D3','F3','A3','C4'],['G2','F3','Bb3','D4'],['F2','Eb3','A3','C4']],
   mel=seq('G5:1.5 F5:.5 D5:1 Bb4:1 A4:1.5 C5:.5 F5:1 D5:1 D5:1 F5:1 Bb5:1.5 A5:.5 G5:1 F5:1 C5:2 '
           'G5:1 Bb5:1 D6:1.5 C6:.5 A5:1 F5:1 D5:1 C5:1 Bb4:1 D5:1 F5:1 G5:1 F5:4')),
}
def build(key,DUR,out):
    S=T[key]; BPM=S['bpm']; B=60/BPM; total=DUR/B
    TPB=480; ev=[]; random.seed(key)
    def add(b,m): ev.append((max(0,int(b*TPB)),m))
    def note(ch,p,b,d,v,h=8):
        add(b+random.randint(-h,h)/TPB,mido.Message('note_on',channel=ch,note=p,velocity=max(1,min(127,v+random.randint(-6,6)))))
        add(b+d,mido.Message('note_off',channel=ch,note=p,velocity=0))
    for ch,p in [(0,S['lead']),(1,S['keys']),(2,S['pad'] or 89)]: add(0,mido.Message('program_change',channel=ch,program=p))
    for ch,v,r in [(0,100,70),(1,84,80),(2,50,100)]:
        add(0,mido.Message('control_change',channel=ch,control=7,value=v)); add(0,mido.Message('control_change',channel=ch,control=91,value=r))
    intro=8; L=sum(d for _,d in S['mel']); nbar=int(total//4)
    end=intro
    while end+L<=total-6: end+=L
    for bar in range(nbar+1):
        s=bar*4
        if s>=total: break
        c=[n(x) for x in S['chords'][bar%4]]
        add(s,mido.Message('control_change',channel=1,control=64,value=0)); add(s+.02,mido.Message('control_change',channel=1,control=64,value=127))
        last = s>=end
        for i,p in enumerate(c): note(1,p,s+i*.12,3.8 if not last else 6,58 if not last else 50)
        if not last:
            for i,p in enumerate([c[1],c[2],c[3]+12 if c[3]+12<84 else c[3],c[2]]): note(1,p,s+2+i*.5,1.2,40)
        if S['pad'] and s>=intro: [note(2,p,s,4,44,0) for p in c[1:]]
    b=intro
    while b<end:
        t=b
        for p,d in S['mel']:
            if p is not None: note(0,p,t,d*.97,80 if S['lead']!=40 else 74)
            t+=d
        b+=L
    add(total+2,mido.Message('control_change',channel=1,control=64,value=0))
    mid=mido.MidiFile(ticks_per_beat=TPB); tr=mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM)))
    ev.sort(key=lambda x:(x[0],x[1].type=='note_on')); now=0
    for tt,m in ev: tr.append(m.copy(time=tt-now)); now=tt
    mid.save(key+'.mid')
    subprocess.run(['fluidsynth','-ni','-q','-g','0.7','-r',str(SR),'-F',key+'_m.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',key+'.mid'],check=True)
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',key+'_m.wav','-f','f32le','-ac','1','-ar',str(SR),'-'],capture_output=True).stdout,np.float32).astype(np.float64)
    N=int(DUR*SR); mus=np.zeros(N); mus[:min(N,len(a))]=a[:N]; mus/=np.max(np.abs(mus))+1e-9
    # 드럼 합성 (부드러운 로파이)
    dr=np.zeros(N); bass=np.zeros(N)
    def put(buf,sig,beat,g=1):
        i=int(beat*B*SR); k=min(len(sig),N-i)
        if k>0: buf[i:i+k]+=sig[:k]*g
    t=np.arange(int(.35*SR))/SR
    K=np.sin(2*np.pi*np.cumsum(45+70*np.exp(-t*25))/SR)*np.exp(-t*8); K=lp(K,900)
    ts=np.arange(int(.3*SR))/SR
    SNR=lp(hp(rng.standard_normal(len(ts)),800),5000)*np.exp(-ts*14)*.5+np.sin(2*np.pi*180*ts)*np.exp(-ts*25)*.3
    ir=rng.standard_normal(int(.9*SR))*np.exp(-np.arange(int(.9*SR))/SR*5); ir/=np.sqrt((ir**2).sum())
    SNR=SNR+.35*fftconvolve(SNR,ir)[:len(SNR)]
    th=np.arange(int(.05*SR))/SR; HT=hp(rng.standard_normal(len(th)),6000,4)*np.exp(-th*70)*.22
    for bar in range(int(total//4)+1):
        s=bar*4
        if s<intro or s>=end: continue
        for k in ([0,2.5] if bar%2==0 else [0,1.75,2.5]): put(dr,K,s+k,.95)
        put(dr,SNR,s+1,.8); put(dr,SNR,s+3,.8)
        for k in range(8): put(dr,HT,s+k*.5+(.09 if k%2 else 0),.9 if k%2==0 else .55)
        r=n(S['chords'][bar%4][0]); r=r-12 if r>=48 else r
        nn=int(3.6*B*SR); tb=np.arange(nn)/SR
        put(bass,np.sin(2*np.pi*440*2**((r-12-69)/12)*tb)*np.minimum(1,tb*60)*np.exp(-tb*.6),s,.8)
    # LP 지직 소리
    crack=np.zeros(N); idx=rng.integers(0,N,int(DUR*7)); crack[idx]=rng.uniform(.2,.6,len(idx))*rng.choice([-1,1],len(idx))
    crack=hp(crack,1500)+lp(hp(rng.standard_normal(N),800),4000)*.012
    mix=mus*.85+dr*.5+bass*.3+crack*.35
    mix=lp(mix,10000); mix=np.tanh(mix*1.2)
    mix=np.stack([mix,mix],1); mix/=np.max(np.abs(mix))+1e-9
    tmp=key+'_mix.wav'
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s16le',tmp],input=(mix*.9).astype(np.float32).tobytes(),check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-af',f'acompressor=threshold=-18dB:ratio=2:attack=15:release=150,afade=t=in:d=0.5,afade=t=out:st={DUR-3}:d=3,loudnorm=I=-15:TP=-1.5:LRA=9','-ar',str(SR),out],check=True)
if __name__=='__main__': build(sys.argv[1],float(sys.argv[2]),sys.argv[3])
