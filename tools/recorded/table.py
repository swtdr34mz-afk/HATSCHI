import re; src=open('an2.py').read().split('held=')[0]; exec(src)
def tab(segs):
    H=[]
    for a,b,m in segs:
        for q in np.arange(a+.05,b-.04,.03):
            i=np.argmin(np.abs(t-q)); mm=p[i] if abs(p[i]-m)<.9 else m; s=x[int(q*r)-N//2:int(q*r)+N//2]; S=np.abs(np.fft.rfft(s*w,N*4))/w.sum()*2; f0=440*2**((mm-69)/12); z=(fr>f0*.965)&(fr<f0*1.035); f0=fr[z][S[z].argmax()]; h=[];n=[]
            for k in range(1,49):
                if f0*k>15000: h.append(1e-9);n.append(1e-9);continue
                z=(fr>f0*k-20)&(fr<f0*k+20); h.append(S[z].max()); u=((fr>f0*(k+.35))&(fr<f0*(k+.65))); n.append(np.sqrt((S[u]**2).mean()))
            H.append(np.r_[20*np.log10(np.array(h)),20*np.log10(np.array(n))])
    H=np.median(H,0); h,n=H[:48],H[48:]; return np.where(h-n<9,n-6,h),n
L={62:[(8.3,9.6,62)],65:[(6.82,7.05,65.3)],67:[(5.55,6.5,67.2)],69:[(7.5,7.95,69.2)],72:[(59.1,59.75,72.5)],74:[(65.7,67,74.1),(37.7,39.5,74.1)],75:[(46.7,48.3,75.1)],77:[(25.45,25.82,77.4)],79:[(68.35,68.85,79.2)],81:[(33.,33.7,81.4),(14.95,15.75,81.4)],84:[(18.35,18.9,84.2)],86:[(16.4,18.0,86.3)]}
S_={62:[(10.,11.4,62)],72:[(54.8,56.6,72.4)],74:[(40,42.6,74.1)],75:[(48.6,50.4,74.4)],81:[(20.6,22.8,81.1)]}
norm=lambda v:v-10*np.log10((10**(v/10)).sum())
def tidy(v,k):
    f=440*2**((k-69)/12)*np.arange(1,49); v=norm(v); last=max(i for i in range(48) if v[i]>-72 and f[i]<9000)
    for i in range(1,48):       # no holes, no ghosts: the far overtones fall by 12 dB an octave from where the last sure one stood
        if v[i]<-72 or i>last: v[i]=min(v[i-1]-1.2,-40-14*np.log2(max(f[i],2000)/2000))
    sm=np.convolve(np.pad(v,2,'edge'),[1,2,3,2,1],'valid')/9; u=np.clip((np.arange(48)-7)/6,0,1); return np.maximum(norm(v*(1-u)+sm*u),-95)
lo,so={},{}
for k in L: lo[k]=tidy(tab(L[k])[0],k)
for k in S_: so[k]=tidy(tab(S_[k])[0],k)
d=np.mean([np.clip(so[k]-lo[k],-22,3) for k in so],0); d=np.convolve(np.pad(d,2,'edge'),[1,2,3,2,1],'valid')/9; print('soft minus loud',d[:16].round(0))
rows=[]
for k in sorted(L):
    a=lo[k]; b=so[k] if k in so else norm(a+d); rows.append((k,b,a)); print(k,'loud',a[:14].round().astype(int).tolist(),'soft',b[:10].round().astype(int).tolist())
fm=lambda v:'{'+','.join('%.1ff'%q for q in v)+'}'
import os; os.makedirs('/home/claude/hatschi/dsp',exist_ok=True)
open('/home/claude/hatschi/dsp/measured.inc','w').write('/* Measured on a recording of a real shakuhachi (1.8, in D), written by tools/recorded/table.py. Overtones in dB under the whole tone, blown softly and strongly */\nstruct Anchor { int key; float lv[2][48]; };\nstatic const Anchor PIPES[] = {\n'+',\n'.join('{%d,{%s,%s}}'%(k,fm(b),fm(a)) for k,b,a in rows)+'\n};\nstatic constexpr int NPIPES = %d;\n'%len(rows))
