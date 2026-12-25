import sys,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.io import wavfile; from scipy.signal import stft
f=sys.argv[1]; r,x=wavfile.read(f); x=x.astype(float); x=x if x.ndim==1 else x.mean(1); x/=np.abs(x).max(); t0,t1=map(float,sys.argv[3:5]); rows=int(sys.argv[5]); top=float(sys.argv[6]) if len(sys.argv)>6 else 8000
d=(t1-t0)/rows; fig,ax=plt.subplots(rows,1,figsize=(17,4.6*rows))
for i,a in enumerate(np.atleast_1d(ax)):
    s=x[int((t0+i*d)*r):int((t0+i*d+d)*r)]; q,t,Z=stft(s,r,nperseg=2048,noverlap=2048-384,nfft=4096); L=20*np.log10(np.abs(Z)+1e-7); m=q<top; a.imshow(L[m],origin='lower',aspect='auto',extent=(t0+i*d,t0+i*d+d,0,top/1000),vmin=-85,vmax=-20,cmap='magma'); a.set_xticks(np.arange(np.ceil(t0+i*d),t0+i*d+d,1 if d>6 else .25))
plt.tight_layout(); plt.savefig(sys.argv[2],dpi=62)
