import random, mido, subprocess, sys, re
NOTE={'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'E#':5,'F':5,'F#':6,'Gb':6,'G':7,'G#':8,'Ab':8,'A':9,'A#':10,'Bb':10,'B':11}
def n(s):
    m=re.match(r'([A-G][#b]?)(-?\d)',s); return 12*(int(m.group(2))+1)+NOTE[m.group(1)]
def chord(name):
    m=re.match(r'([A-G][#b]?)(m?)(7?)',name); r=NOTE[m.group(1)]
    iv=[0,3,7] if m.group(2) else [0,4,7]
    if m.group(3): iv=iv+[10]
    return r,iv
def seq(spec):  # "E5:1 D#5:1 r:1" -> [(pitch|None, dur)]
    out=[]
    for tok in spec.split():
        a,d=tok.split(':'); out.append((None if a=='r' else n(a), eval(d)))
    return out

T=1/3  # triplet unit
P={}
P['elise']=dict(title='엘리제를 위하여 (베토벤)',style='lofi3',bpm=82,mel_prog=0,keys=4,pad=89,
  mel=seq(' '.join(['E5:T D#5:T E5:T B4:T D5:T C5:T','A4:2*T r:T C4:T E4:T A4:T','B4:2*T r:T E4:T G#4:T B4:T','C5:2*T r:T E4:T E5:T D#5:T',
                    'E5:T D#5:T E5:T B4:T D5:T C5:T','A4:2*T r:T C4:T E4:T A4:T','B4:2*T r:T E4:T C5:T B4:T','A4:4*T E5:T D#5:T']).replace('T','(1/3)')),
  chords='Am Am E Am Am Am E Am'.split(), mel_shift=0)
P['spring']=dict(title='사계 중 봄 (비발디)',style='pop',bpm=118,mel_prog=40,keys=0,pad=48,
  mel=seq('G#5:.5 G#5:.5 G#5:.5 F#5:.25 E5:.25 B5:1.5 B5:.25 A5:.25 '*2+'G#5:.5 A5:.5 B5:.5 A5:.5 G#5:.5 F#5:.5 E5:1 E5:2 r:1.5 E5:.5'),
  chords='E E E E E B E E'.split(), mel_shift=0)
P['turkish']=dict(title='터키행진곡 (모차르트)',style='funk',bpm=108,mel_prog=0,keys=7,pad=61,
  mel=seq('B4:.25 A4:.25 G#4:.25 A4:.25 C5:.5 r:.5 D5:.25 C5:.25 B4:.25 C5:.25 E5:.5 r:.5 F5:.25 E5:.25 D#5:.25 E5:.25 B5:.25 A5:.25 G#5:.25 A5:.25 B5:.25 A5:.25 G#5:.25 A5:.25 C6:1 A5:.5 C6:.5 B5:.5 A5:.5 G#5:.5 B5:.5 A5:3'),
  chords='Am E Am Am Am E E Am'.split()[:7], mel_shift=0)
P['fate']=dict(title='운명 교향곡 (베토벤)',style='trap',bpm=88,mel_prog=48,keys=0,pad=48,
  mel=seq('r:.5 G4:.5 G4:.5 G4:.5 Eb4:2 r:.5 F4:.5 F4:.5 F4:.5 D4:2 r:.5 G4:.5 G4:.5 G4:.5 Eb4:.5 Ab4:.5 Ab4:.5 Ab4:.5 G4:.5 Eb5:.5 Eb5:.5 Eb5:.5 C5:2'),
  chords='Cm Cm G G Cm Fm Cm Cm'.split(), mel_shift=12)
P['canon']=dict(title='캐논 (파헬벨)',style='lofi',bpm=78,mel_prog=0,keys=4,pad=48,
  mel=seq('F#5:2 E5:2 D5:2 C#5:2 B4:2 A4:2 B4:2 C#5:2 D5:2 C#5:2 B4:2 A4:2 G4:2 F#4:2 G4:2 E4:2'),
  chords='D A Bm F#m G D G A'.split()*2, mel_shift=0)
P['mountain']=dict(title='산왕의 궁전에서 (그리그)',style='house',bpm=124,mel_prog=80,keys=0,pad=50,
  mel=seq('B3:.5 C#4:.5 D4:.5 E4:.5 F#4:.5 D4:.5 F#4:1 F4:.5 C#4:.5 F4:1 E4:.5 C4:.5 E4:1 B3:.5 C#4:.5 D4:.5 E4:.5 F#4:.5 D4:.5 F#4:.5 B4:.5 A4:.5 F#4:.5 D4:.5 F#4:.5 A4:2'),
  chords='Bm Bm C# C Bm Bm D F#'.split(), mel_shift=12)

def build(key,DUR,out):
    S=P[key]; random.seed(key); TPB=480; ev=[]
    def note(ch,p,b,d,v,h=6):
        t=int(b*TPB+random.randint(-h,h)); v=max(1,min(127,v+random.randint(-5,5)))
        ev.append((max(0,t),mido.Message('note_on',channel=ch,note=p,velocity=v)))
        ev.append((int((b+d)*TPB),mido.Message('note_off',channel=ch,note=p,velocity=0)))
    def cc(ch,c,v): ev.append((0,mido.Message('control_change',channel=ch,control=c,value=v)))
    for ch,p in [(0,S['mel_prog']),(1,{'lofi':33,'lofi3':33,'pop':38,'funk':36,'trap':38,'house':38}[S['style']]),(2,S['keys']),(3,S['pad'])]:
        ev.append((0,mido.Message('program_change',channel=ch,program=p)))
    for ch,v,r in [(0,104,50),(1,108,8),(2,70,45),(3,52,80),(9,112,18)]: cc(ch,7,v); cc(ch,91,r)
    BPM=S['bpm']; total=DUR*BPM/60
    L=sum(d for _,d in S['mel']); nslot=len(S['chords'])
    # 4-beat intro
    start=4.0
    def chord_at(b):
        if b<start: return S['chords'][0]
        return S['chords'][int(((b-start)%L)//2)%nslot]
    # melody loops
    b=start; loop=0
    while b+L<=total-2:
        t=b
        for p,d in S['mel']:
            if p is not None: note(0,p+S['mel_shift'],t,d*0.95,88+(6 if loop else 0))
            t+=d
        b+=L; loop+=1
    end=b  # outro after this
    st=S['style']
    bar=0
    while bar*4<total:
        s=bar*4; outro=s>=end
        # drums
        if not outro or s<end+4:
            if st in('lofi','lofi3'):
                for k in [0,2.5] if bar%2==0 else [0,1.75,2.5]: note(9,36,s+k,.3,100)
                note(9,38,s+1,.3,88); note(9,38,s+3,.3,88)
                if st=='lofi3':
                    for k in range(12): note(9,42,s+k/3,.1,60 if k%3==0 else 38,3)
                else:
                    for k in range(8): note(9,42,s+k*.5+(.07 if k%2 else 0),.1,62 if k%2==0 else 40,3)
            elif st=='pop':
                for q in range(4): note(9,36,s+q,.25,110,3); note(9,42,s+q+.5,.1,66)
                note(9,39,s+1,.2,96); note(9,39,s+3,.2,96)
            elif st=='funk':
                for k in [0,.75,2,2.5]: note(9,36,s+k,.25,108,3)
                note(9,38,s+1,.2,98); note(9,38,s+3,.2,98); note(9,38,s+2.75,.1,42)
                for k in range(16): note(9,42,s+k*.25,.08,60 if k%2==0 else 34,2)
            elif st=='trap':
                note(9,36,s,.5,115); note(9,36,s+1.75,.3,100); note(9,36,s+2.5,.3,95)
                note(9,38,s+2,.3,105); note(9,39,s+2,.3,80)
                for k in range(16):
                    if bar%2 and k>=12: [note(9,42,s+k*.25+j/12,.05,50) for j in range(3)]
                    else: note(9,42,s+k*.25,.06,58 if k%2==0 else 36,2)
            else:  # house
                for q in range(4): note(9,36,s+q,.25,112,2); note(9,46,s+q+.5,.2,58)
                note(9,39,s+1,.2,90); note(9,39,s+3,.2,90)
                for k in range(16): note(9,42,s+k*.25,.06,40,2)
            if bar%4==0 and bar>0: note(9,49,s,1,84)
        # bass + keys per 2-beat chord
        for h in (0,2):
            if outro and h==2: break
            r,iv=chord(chord_at(s+h)); root=36+r if r<7 else 24+r
            if outro:
                note(1,root,s,4,90); [note(2,60+((r+i)%12),s,4,60) for i in iv]; [note(3,48+((r+i)%12),s,4,50,0) for i in iv]; break
            if st in('pop','house'): [note(1,root+(12 if k%2 else 0),s+h+k*.5,.4,100) for k in range(4)]
            elif st=='funk': [note(1,root+o,s+h+p,.22,104) for p,o in [(0,0),(.75,12),(1.25,0),(1.5,7)]]
            elif st=='trap': note(1,root,s+h,1.8 if h==0 else .9,108)
            else: note(1,root,s+h,1.2,100); note(1,root+7,s+h+1.5,.4,80)
            ks=[55+((r+i-55)%12) for i in iv]
            if st in('lofi','lofi3','trap'): [note(2,k,s+h+j*.03,1.9,54) for j,k in enumerate(ks)]
            elif st=='funk': [note(2,k,s+h+p,.15,66) for p in (.5,1.5) for k in ks]
            else: [note(2,k,s+h+p,.3,58) for p in (.5,1.5) for k in ks]
            if s>=start: [note(3,k-12,s+h,2,40,0) for k in ks[:3]]
        bar+=1
    mid=mido.MidiFile(ticks_per_beat=TPB); tr=mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM)))
    ev.sort(key=lambda x:(x[0],x[1].type=='note_on')); now=0
    for t,m in ev: tr.append(m.copy(time=t-now)); now=t
    mid.save(key+'.mid')
    subprocess.run(['fluidsynth','-ni','-q','-g','0.6','-r','44100','-F',key+'_raw.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',key+'.mid'],check=True)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',key+'_raw.wav','-af',
      f'atrim=0:{DUR},acompressor=threshold=-18dB:ratio=3:attack=5:release=80,afade=t=in:d=0.2,afade=t=out:st={DUR-2.5}:d=2.5,loudnorm=I=-15:TP=-1.5:LRA=9','-ar','44100',out],check=True)
if __name__=='__main__':
    build(sys.argv[1],float(sys.argv[2]),sys.argv[3])
