import numpy as np, wave, sys
sr=44100; dur=float(sys.argv[2]); bpm=96; beat=60/bpm
t_total=int(sr*dur); out=np.zeros(t_total)
def note(f,start,length,amp):
    n=int(length*sr); t=np.arange(n)/sr
    s=(np.sin(2*np.pi*f*t)+0.35*np.sin(4*np.pi*f*t)+0.12*np.sin(6*np.pi*f*t))*np.exp(-t*4.5)*amp
    a=int(start*sr); b=min(a+n,t_total)
    if a<t_total: out[a:b]+=s[:b-a]
chords=[[261.6,329.6,392.0],[196.0,246.9,293.7],[220.0,261.6,329.6],[174.6,220.0,261.6]]
pattern=[0,2,1,2,0,2,1,2]
bar=0; t=0.0
while t<dur:
    ch=chords[bar%4]
    note(ch[0]/2,t,beat*4,0.22)
    for i,p in enumerate(pattern):
        note(ch[p]*(2 if i in(3,7) else 1),t+i*beat/2,beat*1.5,0.10)
    bar+=1; t+=beat*4
fade=int(1.2*sr); out[-fade:]*=np.linspace(1,0,fade); out[:int(.3*sr)]*=np.linspace(0,1,int(.3*sr))
out=out/np.abs(out).max()*0.9
w=wave.open(sys.argv[1],'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out*32767).astype(np.int16).tobytes())
