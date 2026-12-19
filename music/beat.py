import random, mido, subprocess, sys
# usage: beat.py style dur out.wav
STYLE, DUR, OUT = sys.argv[1], float(sys.argv[2]), sys.argv[3]
TPB=480; random.seed(hash(STYLE)%1000)
ev=[]
def note(ch,n,b,d,v,h=8):
    t=int(b*TPB+random.randint(-h,h)); v=max(1,min(127,v+random.randint(-6,6)))
    ev.append((max(0,t),mido.Message('note_on',channel=ch,note=n,velocity=v)))
    ev.append((int((b+d)*TPB),mido.Message('note_off',channel=ch,note=n,velocity=0)))
def cc(ch,c,v,b=0): ev.append((int(b*TPB),mido.Message('control_change',channel=ch,control=c,value=v)))
def prog(ch,p): ev.append((0,mido.Message('program_change',channel=ch,program=p)))

S={
 # 뉴스 브리핑 느낌 업비트 팝 (four-on-the-floor)
 'news': dict(bpm=116, inst=(4,38,81,48), chords=[(45,[57,60,64,67]),(41,[57,60,65,69]),(36,[55,60,64,67]),(43,[55,59,62,67])],
              lead=[69,72,76,74,72,69,67,69]),
 # 힙합 붐뱁
 'hiphop': dict(bpm=90, inst=(4,33,11,48), chords=[(38,[53,57,60,64]),(43,[55,59,62,65]),(36,[52,55,59,64]),(45,[52,57,60,64])],
              lead=[76,74,72,69,72,74,76,79]),
 # 펑키 그루브
 'funk': dict(bpm=104, inst=(7,36,61,62), chords=[(40,[55,59,62,64]),(45,[57,60,64,67]),(40,[55,59,62,64]),(47,[54,57,62,66])],
              lead=[71,74,76,79,76,74,71,69]),
}[STYLE]
BPM=S['bpm']; keys,bassp,leadp,padp=S['inst']
for ch,p in [(0,keys),(1,bassp),(2,leadp),(3,padp)]: prog(ch,p)
for ch,v,r in [(0,92,45),(1,112,10),(2,72,55),(3,58,80),(9,118,20)]: cc(ch,7,v); cc(ch,91,r)
total=DUR*BPM/60; bars=int(total//4)+2
for b in range(bars):
    s=b*4
    if s>=total: break
    bass,ch_=S['chords'][b%4]
    intro = b<1; full = b>=2; outro = s+4>=total-2
    # 드럼
    if STYLE=='news':
        for q in range(4):
            if not intro: note(9,36,s+q,.25,112,4)
            note(9,42,s+q+.5,.1,70)
            if full: note(9,42,s+q+.25,.1,38); note(9,42,s+q+.75,.1,38)
        if not intro: note(9,39,s+1,.2,100); note(9,39,s+3,.2,100); note(9,38,s+3,.2,60)
        if b%4==3: [note(9,38,s+3+k*.25,.2,60+k*12,2) for k in range(4)]
    elif STYLE=='hiphop':
        for k in [0,1.75,2.5]: 
            if not intro: note(9,36,s+k,.3,115,4)
        note(9,38,s+1,.3,105); note(9,38,s+3,.3,105)
        for k in range(8): note(9,42,s+k*.5+(0.06 if k%2 else 0),.1,72 if k%2==0 else 50,3)
        if b%2==1: note(9,46,s+3.5,.3,60)
    else:
        for k in [0,.75,2,2.5]:
            if not intro: note(9,36,s+k,.25,110,3)
        note(9,38,s+1,.2,100); note(9,38,s+3,.2,100); note(9,38,s+2.75,.1,45)
        for k in range(16): note(9,42,s+k*.25,.08,64 if k%2==0 else 36,2)
    if b%4==0 and b>0: note(9,49,s,1.5,90)
    # 베이스
    if not intro:
        if STYLE=='news': pat=[(0,0),(.5,0),(1.5,12),(2,0),(2.5,0),(3.5,7)]
        elif STYLE=='hiphop': pat=[(0,0),(1.75,0),(2.5,7),(3.25,12)]
        else: pat=[(0,0),(.75,12),(1.5,0),(2,7),(2.5,10),(3,12),(3.75,0)]
        for p,o in pat: note(1,bass+o,s+p,.35,104)
    # 건반 코드
    if STYLE=='news':
        for p in [0,1.5,2.5]: [note(0,t,s+p,.4,70) for t in ch_]
    elif STYLE=='hiphop':
        [note(0,t,s+i*.02,3.6,62) for i,t in enumerate(ch_)]
    else:
        for p in [.5,1.5,2.25,3.5]: [note(0,t,s+p,.15,76) for t in ch_]
    if full: [note(3,t,s,4,44,0) for t in ch_[:3]]
    # 리드 훅 (중간 구간)
    if 2<=b and not outro and b%2==0:
        for i,n in enumerate(S['lead']): note(2,n,s+i*.5,.45,74)
cc(0,64,0,total+2)
mid=mido.MidiFile(ticks_per_beat=TPB); tr=mido.MidiTrack(); mid.tracks.append(tr)
tr.append(mido.MetaMessage('set_tempo',tempo=mido.bpm2tempo(BPM)))
ev.sort(key=lambda x:(x[0],x[1].type=='note_on')); now=0
for t,m in ev: tr.append(m.copy(time=t-now)); now=t
mid.save(f'{STYLE}.mid')
subprocess.run(['fluidsynth','-ni','-q','-g','0.6','-r','44100','-F',f'{STYLE}_raw.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f'{STYLE}.mid'],check=True)
subprocess.run(['ffmpeg','-loglevel','error','-y','-i',f'{STYLE}_raw.wav','-af',
 f'atrim=0:{DUR},acompressor=threshold=-18dB:ratio=3:attack=5:release=80,afade=t=in:d=0.3,afade=t=out:st={DUR-2.5}:d=2.5,loudnorm=I=-15:TP=-1.5:LRA=9','-ar','44100',OUT],check=True)
