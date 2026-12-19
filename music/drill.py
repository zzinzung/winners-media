import random, mido, subprocess, sys, re
NOTE={'C':0,'C#':1,'Db':1,'D':2,'D#':3,'Eb':3,'E':4,'E#':5,'F':5,'F#':6,'G':7,'G#':8,'Ab':8,'A':9,'Bb':10,'B':11}
def n(s):
    m=re.match(r'([A-G][#b]?)(-?\d)',s); return 12*(int(m.group(2))+1)+NOTE[m.group(1)]
def seq(spec): return [(None if a=='r' else n(a), eval(d)) for a,d in (t.split(':') for t in spec.split())]
T='(1/3)'
P={
 'toccata':dict(title='토카타와 푸가 (바흐)',mel_prog=19,key=2,minor=True,
   mel=seq('A5:.25 G5:.25 A5:1.5 r:2 G5:.25 F5:.25 E5:.25 D5:.25 C#5:1 D5:2 r:2 '
           'A4:.25 G4:.25 A4:1.5 r:2 E4:.5 F4:.5 C#4:1 D4:2 r:6'),
   bass='D D D D A D D D'.split()),
 'swan':dict(title='백조의 호수 (차이콥스키)',mel_prog=48,key=11,minor=True,
   mel=seq('F#5:3 B4:.5 C#5:.5 D5:.5 E5:.5 F#5:2.5 D5:.5 F#5:2.5 D5:.5 F#5:2.5 B4:.5 D5:.5 B4:.5 G4:.5 D5:.5 B4:4 r:4'),
   bass='B B G G B B G B'.split()),
 'fate':dict(title='운명 교향곡 (베토벤)',mel_prog=48,key=0,minor=True,
   mel=seq('r:.5 G4:.5 G4:.5 G4:.5 Eb4:6 r:.5 F4:.5 F4:.5 F4:.5 D4:6 r:.5 G4:.5 G4:.5 G4:.5 Eb4:.5 Ab4:.5 Ab4:.5 Ab4:.5 G4:.5 Eb5:.5 Eb5:.5 Eb5:.5 C5:6'),
   bass='C C G G C F C C'.split()),
 'elise':dict(title='엘리제를 위하여 (베토벤)',mel_prog=0,key=9,minor=True,
   mel=seq(' '.join(['E5:T D#5:T E5:T B4:T D5:T C5:T','A4:2*T r:T C4:T E4:T A4:T','B4:2*T r:T E4:T G#4:T B4:T','C5:2*T r:T E4:T E5:T D#5:T',
                     'E5:T D#5:T E5:T B4:T D5:T C5:T','A4:2*T r:T C4:T E4:T A4:T','B4:2*T r:T E4:T C5:T B4:T','A4:4*T E5:T D#5:T']).replace('T','(2/3)')),
   bass='A A E A A A E A'.split()),
 'mountain':dict(title='산왕의 궁전에서 (그리그)',mel_prog=48,key=11,minor=True,
   mel=seq(' '.join(f'{a}:{float(b)*2}' for a,b in (t.split(':') for t in 'B4:.5 C#5:.5 D5:.5 E5:.5 F#5:.5 D5:.5 F#5:1 F5:.5 C#5:.5 F5:1 E5:.5 C5:.5 E5:1 B4:.5 C#5:.5 D5:.5 E5:.5 F#5:.5 D5:.5 F#5:.5 B5:.5 A5:.5 F#5:.5 D5:.5 F#5:.5 A5:2'.split()))),
   bass='B B C# C B B D F#'.split()),
}

P['turkish']=dict(title='터키행진곡 (모차르트)',mel_prog=48,key=9,minor=True,
   mel=seq('B4:.25 A4:.25 G#4:.25 A4:.25 C5:.5 r:.5 D5:.25 C5:.25 B4:.25 C5:.25 E5:.5 r:.5 F5:.25 E5:.25 D#5:.25 E5:.25 B5:.25 A5:.25 G#5:.25 A5:.25 B5:.25 A5:.25 G#5:.25 A5:.25 C6:1 A5:.5 C6:.5 B5:.5 A5:.5 G#5:.5 B5:.5 A5:3 r:2'),
   bass='A A E A A A E A'.split())
P['carmen']=dict(title='카르멘 하바네라 (비제)',mel_prog=48,key=2,minor=True,
   mel=seq(' '.join(f'{a}:{float(b)*2}' for a,b in (t.split(':') for t in 'D5:.75 C#5:.25 C5:.5 C5:.5 B4:.75 Bb4:.25 A4:.5 A4:.5 Ab4:.75 G4:.25 F4:.5 G4:.25 F4:.25 E4:2'.split()))),
   bass='D D D D A A A D'.split())
P['mozart40']=dict(title='교향곡 40번 (모차르트)',mel_prog=48,key=7,minor=True,
   mel=seq('Eb5:.5 D5:.5 D5:1 Eb5:.5 D5:.5 D5:1 Eb5:.5 D5:.5 D5:.5 Bb5:1.5 Bb5:.5 A5:.5 G5:1 G5:.5 F5:.5 Eb5:1 Eb5:.5 D5:.5 C5:1 C5:2 r:1'),
   bass='G G G G C C D G'.split())
P['funeral']=dict(title='장송행진곡 (쇼팽)',mel_prog=48,key=10,minor=True,
   mel=seq('Bb4:2 Bb4:1.5 Bb4:.5 Bb4:2 Db5:1.5 C5:.5 C5:1.5 Bb4:.5 Bb4:1.5 A4:.5 Bb4:4'),
   bass='Bb Bb Bb Bb Bb F F Bb'.split())

P['valkyrie']=dict(title='발퀴레의 기행 (바그너)',mel_prog=61,key=11,minor=True,
   mel=seq('F#4:.25 B4:.75 F#4:.25 B4:.5 D5:2.25 B4:.25 D5:.75 B4:.25 D5:.5 F#5:2.25 D5:.25 F#5:.75 D5:.25 F#5:.5 A5:2.25 A4:.25 D5:.75 A4:.25 D5:.5 F#5:2.25'),
   bass='B B D D F# F# D D'.split())
P['diesirae']=dict(title='진노의 날 (그레고리오 성가)',mel_prog=52,key=2,minor=True,
   mel=seq('F4:1 E4:1 F4:1 D4:1 E4:1 C4:1 D4:1 D4:1 F4:1 F4:1 G4:1 F4:1 E4:1 D4:1 C4:1 E4:.5 r:.5'),
   bass='D D A A D D A D'.split())
P['fugue']=dict(title='소푸가 G단조 (바흐)',mel_prog=19,key=7,minor=True,
   mel=seq('G4:1 D5:1 Bb4:1.5 A4:.5 G4:.5 Bb4:.5 A4:.5 G4:.5 F#4:.5 A4:.5 D4:1 G4:.5 D4:.5 A4:.5 D4:.5 Bb4:.5 A4:.25 G4:.25 A4:.5 D4:.5 G4:2 r:2'),
   bass='G G D D G G D G'.split())

P['joy']=dict(title='환희의 송가 (베토벤)',mel_prog=61,key=2,minor=False,
   mel=seq('F#4:1 F#4:1 G4:1 A4:1 A4:1 G4:1 F#4:1 E4:1 D4:1 D4:1 E4:1 F#4:1 F#4:1.5 E4:.5 E4:2 '
           'F#4:1 F#4:1 G4:1 A4:1 A4:1 G4:1 F#4:1 E4:1 D4:1 D4:1 E4:1 F#4:1 E4:1.5 D4:.5 D4:2'),
   bass='D A D A D A D D'.split())
P['jingle']=dict(title='징글벨 (캐럴)',mel_prog=9,key=0,minor=False,
   mel=seq('E5:1 E5:1 E5:2 E5:1 E5:1 E5:2 E5:1 G5:1 C5:1.5 D5:.5 E5:4 F5:1 F5:1 F5:1.5 F5:.5 F5:1 E5:1 E5:1 E5:.5 E5:.5 E5:1 D5:1 D5:1 E5:1 D5:2 G5:2'),
   bass='C C C C F C D G'.split())
P['spring']=dict(title='사계 중 봄 (비발디)',mel_prog=40,key=4,minor=False,
   mel=seq('G#5:.5 G#5:.5 G#5:.5 F#5:.25 E5:.25 B5:1.5 B5:.25 A5:.25 '*2+'G#5:.5 A5:.5 B5:.5 A5:.5 G#5:.5 F#5:.5 E5:1 E5:2 r:1.5 E5:.5'),
   bass='E E E E E B E E'.split())
P['canon']=dict(title='캐논 (파헬벨)',mel_prog=0,key=2,minor=False,
   mel=seq('F#5:4 E5:4 D5:4 C#5:4 B4:4 A4:4 B4:4 C#5:4'),
   bass='D A Bm F#m G D G A'.split())

def build(key,DUR,out):
    S=P[key]; random.seed(key); TPB=480; ev=[]; BPM=142
    def add(t,m): ev.append((max(0,int(t*TPB)),m))
    def note(ch,p,b,d,v,h=4):
        t=b+random.randint(-h,h)/TPB; v=max(1,min(127,v+random.randint(-4,4)))
        add(t,mido.Message('note_on',channel=ch,note=p,velocity=v)); add(b+d,mido.Message('note_off',channel=ch,note=p,velocity=0))
    def cc(ch,c,v,b=0): add(b,mido.Message('control_change',channel=ch,control=c,value=v))
    for ch,p in [(0,S['mel_prog']),(1,38),(2,0),(3,52),(4,48)]: add(0,mido.Message('program_change',channel=ch,program=p))
    for ch,v,r in [(0,100,60),(1,127,0),(2,64,55),(3,58,90),(4,70,70),(9,118,15)]: cc(ch,7,v); cc(ch,91,r)
    # 808 pitch-bend range 12 semitones
    for c,v in [(101,0),(100,0),(6,12),(38,0)]: cc(1,c,v)
    total=DUR*BPM/60; L=sum(d for _,d in S['mel']); nb=len(S['bass']); slot=L/nb
    start=8.0
    b=start; loop=0
    while b+L<=total-4:
        t=b
        for p,d in S['mel']:
            if p is not None:
                note(0,p,t,d*0.92,92); 
                if S['mel_prog']!=48: note(4,p-12,t,d*0.92,50)
            t+=d
        b+=L; loop+=1
    end=b
    bar=0
    while bar*4<total:
        s=bar*4; intro=s<start; outro=s>=end
        # 드릴 드럼
        if not outro or s<end+4:
            if not intro:
                pat=[0,2.5] if bar%2==0 else [0,1.75,3.5]
                for k in pat: note(9,36,s+k,.3,112,2)
                note(9,40,s+2,.25,108,2)
                if bar%2==1: note(9,40,s+3.75,.2,84,2)
            # 하이햇: 8분 + 셋잇단 롤
            for k in range(8):
                hb=s+k*.5
                if (bar%2==1 and k==5) or (bar%4==3 and k==7):
                    for j in range(3): note(9,42,hb+j/6,.05,70,1)
                else: note(9,42,hb,.06,82 if k%2==0 else 58,2)
            if bar%2==0: note(9,42,s+1.25,.05,52,1)
            if bar%8==0 and bar>0: note(9,49,s,1,80)
        # 808 슬라이드
        r=S['key']
        root=lambda nm:24+NOTE[nm] if NOTE[nm]<7 else 12+NOTE[nm]+12
        bn=S['bass'][int(((s-start)%L)//slot)%nb] if s>=start else S['bass'][0]
        bp=root(bn)
        if not intro or bar>=1:
            if outro: note(1,bp,s,4,110); break_out=True
            else:
                note(1,bp,s,1.4,118,0)
                add(s,mido.Message('pitchwheel',channel=1,pitch=0))
                # 슬라이드: 2.5박에서 옥타브 위로 미끄러졌다 돌아옴
                note(1,bp,s+2.5,1.3,110,0)
                if bar%2==1:
                    for i in range(8): add(s+2.5+i*.03,mido.Message('pitchwheel',channel=1,pitch=int(8191*(i+1)/8*(1/1))))
                    add(s+3.6,mido.Message('pitchwheel',channel=1,pitch=0))
        # 어두운 패드 (콰이어 + 피아노 저음)
        if s<end+4:
            minor=[0,3,7]; base=48+((NOTE[bn]-48)%12)
            for i in minor: note(3,base+i,s,4,46 if not intro else 36,0)
            note(2,base-12,s,2,52)
        bar+=1
    mid=mido.MidiFile(ticks_per_beat=TPB); tr=mido.MidiTrack(); mid.tracks.append(tr)
    tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM)))
    ev.sort(key=lambda x:(x[0],x[1].type=='note_on')); now=0
    for t,m in ev: tr.append(m.copy(time=t-now)); now=t
    mid.save(key+'.mid')
    subprocess.run(['fluidsynth','-ni','-q','-g','0.6','-r','44100','-F',key+'_raw.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',key+'.mid'],check=True)
    subprocess.run(['ffmpeg','-loglevel','error','-y','-i',key+'_raw.wav','-af',
      f'atrim=0:{DUR},bass=g=4:f=80,acompressor=threshold=-16dB:ratio=3:attack=5:release=90,afade=t=in:d=0.2,afade=t=out:st={DUR-2.5}:d=2.5,loudnorm=I=-14:TP=-1.2:LRA=8','-ar','44100',out],check=True)
if __name__=='__main__': build(sys.argv[1],float(sys.argv[2]),sys.argv[3])
