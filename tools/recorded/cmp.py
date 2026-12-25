"""our tones against the recorded ones (work/ref.wav): overtones, air per octave, movement. Usage: cmp.py [knob=value ..]"""
import sys,os; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+'/..']
from inner import *; import live
r=48000; N=8192; w=np.blackman(N); fr=np.arange(N*2+1)*r/(N*4); BANDS=[(125,250),(250,500),(500,1000),(1000,2000),(2000,4000),(4000,8000),(8000,16000)]
def frame(x,a,m):
    s=x[int(a*r)-N//2:int(a*r)+N//2]; S=np.abs(np.fft.rfft(s*w,N*4))/w.sum()*2; f0=440*2**((m-69)/12); z=(fr>f0*.965)&(fr<f0*1.035); f0=fr[z][S[z].argmax()]; h=[S[(fr>f0*k-22)&(fr<f0*k+22)].max() if f0*k<20000 else 1e-9 for k in range(1,17)]; o=[]
    P=S**2
    for lo,hi in BANDS: d=np.abs((fr/f0+.5)%1-.5)*f0; b=(fr>=lo)&(fr<hi); o.append(10*np.log10(np.median(P[b&(d>min(60,f0*.3))])/.69*b.sum()/4*(w.sum()**2)/(w**2).sum()/N/1.0+1e-15))
    return 20*np.log10(np.array(h)+1e-9),np.array(o)
def look(x,a,b,m):
    q=[frame(x,t,m) for t in np.arange(a,b,.05)]; h=np.median([v[0] for v in q],0); o=np.median([v[1] for v in q],0); rms=10*np.log10((10**(h/10)).sum()); return rms,h-h[0],o-rms
REF={62:(8.4,9.6),67:(5.6,6.5),72:(59.15,59.7),74:(65.7,67),75:(46.6,48.5),81:(33.,33.7),86:(16.4,18.)}
if __name__=='__main__':
    kn={k:float(v) for k,v in (q.split('=') for q in sys.argv[1:])}; ref=load('/home/claude/work/ref.wav'); K=dict(room=0,life=.55,vib=.5,vibhz=4.1,wood=.4,reed=.5,air=.5,warm=.3,vol=.5); K.update(kn)
    for k,(a,b) in REF.items():
        x=live.render([(.2,'on',k,.85),(3.6,'off',k,0)],4.5,**K).mean(1); R1=look(ref,a+.1,b-.1,k+.15); O=look(x,.6,1.8,k)
        for n,q in (('real',R1),('ours',O)): print(k,n,f'{q[0]:6.1f}','H',' '.join(f'{v:4.0f}' for v in q[1][:12]),' air',q[2].round().astype(int).tolist())
