"""the eight scales one after the other, the same little melody each time, root D. The sound is that of demo.py. Usage: demo_scales.py OUT.wav"""
from demo import *
def melody(T):
    d=lambda i:62+12*(i//5)+T[i%5]
    return [[(.95,d(0),.84),(.38,d(1),.76),(.38,d(2),.78),(1.0,d(3),.86),(.34,d(4),.80),(1.15,d(5),.90),(.32,d(4),.80),(.32,d(3),.76),(.36,d(2),.74),(.55,d(1),.74),(1.75,d(0),.82)],(.75,)]
if __name__=='__main__':
    ev=[]; t=.3; at=[]
    for n,T in zip(NAMES,TONES): at.append((n,round(t,1))); e,t=line(melody(T),t,.012); ev+=e
    # the tones a finger may brush are those of the scale: one stretch of sound per scale
    x=[]; a=0
    for i,T in enumerate(TONES):
        b=at[i+1][1]-.05 if i+1<len(TONES) else t+1.5; part=[(q[0]-at[i][1]+.3,)+q[1:] for q in ev if at[i][1]-.01<=q[0]<(at[i+1][1]-.01 if i+1<len(TONES) else 1e9)]; dur=(t-.3)/len(TONES)+2
        x.append((at[i][1]-.3,render(part,dur,scale=[(2+s)%12 for s in T],**K)))
    n=int((t+2)*48000); y=np.zeros((n,2)); 
    for s,q in x: i=int(round(s*48000)); q=q[:n-i]; y[i:i+len(q)]+=q
    print(' '.join(f'{int(s//60)}:{int(s%60):02d} {n}' for n,s in at),'end',round(t,1),'peak',np.abs(y).max().round(2)); wavfile.write(sys.argv[1],48000,(y/np.abs(y).max()*.8*32767).astype('i2'))
