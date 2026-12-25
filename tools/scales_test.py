"""scales.h: every key gives a tone of the scale, never further than it must, modes keep the octave, the root is the pipe's bottom tone"""
from live import *
bad=0
for s,T in enumerate(TONES):
    for r in range(12):
        pc={(r+t)%12 for t in T}; last=None
        for k in range(24,108):
            m=E.mp(k,1,s,r); near=min(abs(k-q) for q in range(k-7,k+8) if q%12 in pc); bad+= m%12 not in pc or abs(m-k)!=near or (last is not None and m<last); last=m
        for mode,keys in ((2,[k for k in range(24,108) if k%12 in (0,2,4,5,7,9,11)]),(3,[k for k in range(24,108) if k%12 in (1,3,6,8,10)])):
            q=[E.mp(k,mode,s,r) for k in keys]; bad+= any(v%12 not in pc for v in q) or any(b<=a for a,b in zip(q,q[1:])); 
            for k in range(24,108): bad+= k not in keys and E.mp(k,mode,s,r)!=-1
            bad+= E.mp({2:60,3:61}[mode],mode,s,r)!=62+E.pp(r) or (mode==3 and E.mp(73,3,s,r)!=74+E.pp(r))
        bad+= (62+E.pp(r))%12!=r or not -5<=E.pp(r)<=6
print('scales',NAMES,'mistakes',bad); print('D, SNAP, C4..C5:'); 
for s in range(len(TONES)): print(f'  {NAMES[s]:10s}',' '.join('C Db D Eb E F Gb G Ab A Bb B'.split()[E.mp(k,1,s,2)%12] for k in range(60,73)))
# the same melody a fifth higher with the pipe that belongs to it: the same clear and veiled tones?
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/recorded'); from cmp import look
K=dict(room=0,life=.3,vib=0,wood=.4,reed=.5,air=.5,warm=.3,vol=.5)
for r in (2,9,7):
    p=E.pp(r); print('root',r,'pipe',p,'breath at 1-2 kHz under the tone:',{t:int(round(look(render([(.1,'on',62+p+t,.85),(1.6,'off',62+p+t,0)],2,pipe=p,**K).mean(1),.5,1.5,62+p+t)[2][3])) for t in TONES[0]})
