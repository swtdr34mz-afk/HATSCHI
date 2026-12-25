"""the listening example, on the plugin's own core: three single tones, a slow line bound (one sneeze on the wheel), the same line with small gaps between the
keys, a quick run, the long flute. Usage: demo.py OUT.wav"""
from live import *
def line(ph,t,over):
    ev=[]
    for p in ph:
        if not isinstance(p,list): t+=p[0]; continue
        for i,(d,k,v) in enumerate(p): ev+=[(t,'on',k,v),(t+d+(over if i<len(p)-1 else 0),'off',k,0)]; t+=d
    return ev,t
def push(t,a,up=.46,hold=.12,down=.44):        # the wheel, as a hand moves it
    q=np.arange(0,up+hold+down+.02,.012); return [(t+x,'wheel',float(a*np.clip(min(x/up,(up+hold+down-x)/down),0,1)),0) for x in q]
single=[[(3.4,62,.86)],(.9,),[(.13,67,.7),(3.4,69,.86)],(.9,),[(3.6,74,.80)],(1.2,)]
tune=[[(.16,67,.72),(2.3,69,.88),(.42,70,.80),(.42,69,.78),(1.9,67,.76)],(.65,),[(.15,72,.7),(2.7,74,.90),(.5,75,.82),(.35,74,.76),(.5,72,.74),(.16,70,.66),(2.2,69,.72)],(.65,),[(.45,67,.72),(.6,63,.74),(3.2,62,.82)],(1.1,)]
run=[[(.19,62,.7),(.19,63,.7),(.19,67,.78),(.19,69,.8),(.19,70,.8),(.19,74,.88),(.19,75,.86),(.19,74,.84),(.19,70,.78),(.19,69,.76),(.19,67,.74),(.19,63,.72),(2.4,62,.8)],(1.,)]
low=[[(.15,60,.7),(2.6,62,.85),(.45,58,.76),(3.8,57,.84)],(1.4,)]
K=dict(room=.30,size=.62,slide=0,life=.55,vib=.62,vibhz=4.2,wood=.42,reed=.55,air=.5,warm=.35,vol=.42)
if __name__=='__main__':
    ev,t=line(single,.4,0); m=[.4,t]; t0=t
    e,t=line(tune,t,.015); ev+=e+push(t0+.16+2.3+.42+.42+1.9+.65+.15+1.0,1.); m.append(t)
    for ph,over in ((tune,-.045),(run,.012)): e,t=line(ph,t,over); ev+=e; m.append(t)
    ev.append((t-.05,'inst',1,0)); e,t=line(low,t,.015); ev+=e
    x=render(ev,t+1.6,**K); print('parts begin at',np.round(m,1),'end',round(t,1),'peak',np.abs(x).max().round(3),'nan',np.isnan(x).any()); wavfile.write(sys.argv[1],48000,(x/np.abs(x).max()*.8*32767).astype('i2'))
