"""The panel as it will look in use, from one render of scene.py: writing, values, what glows. draft.py IN.exr OUT.png [scale 1|2]"""
import sys,os,math,re,numpy as np,cv2,OpenEXR
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_); import painted as Q; F=H_+'/fonts/'; K=int(sys.argv[3]) if len(sys.argv)>3 else 1; W,H=1500*K,960*K; S=4 if K==1 else 2; k=S*K
c=OpenEXR.File(sys.argv[1]).channels(); z=c['RGBA' if 'RGBA' in c else 'RGB'].pixels[...,:3].astype('f4').copy()
if z.shape[1]!=W: z=cv2.resize(z,(W,H),interpolation=cv2.INTER_CUBIC).clip(0)
if len(sys.argv)>6: p=OpenEXR.File(sys.argv[4]).channels(); p=p['RGBA' if 'RGBA' in p else 'RGB'].pixels[...,:3]; x,y=int(sys.argv[5]),int(sys.argv[6]); e=np.clip(np.minimum(np.minimum.outer(np.arange(p.shape[0]),np.arange(p.shape[1])*0+1e9),np.arange(p.shape[1])[None]),0,12); e=np.minimum(e,np.minimum((p.shape[0]-1-np.arange(p.shape[0]))[:,None],(p.shape[1]-1-np.arange(p.shape[1]))[None])).clip(0,12)[...,None]/12.; w=slice(y,y+p.shape[0]),slice(x,x+p.shape[1]); z[w]=z[w]*(1-e)+p*e
src=open(H_+'/scene.py').read(); KX=[106+166*i for i in range(6)]; KY,VAL,SW,HOLES,FY,SEAL=(eval(re.search(n+r'=(\[[^\]]*\]|\([^)]*\)|\d+)',src)[1]) for n in ('KY','VAL','SW','HOLES','FY','SEAL')); DX,DY=Q.DX,Q.DY; NAMES=Q.GUARDS
T,DIST,PITCH,PIV,R0,ZB=math.radians(13),34.,math.radians(12),-7.9,.80,.80; ct,s_=math.cos(T),math.sin(T)
def P(x,y,h): v=(x,y+s_*DIST,h-ct*DIST); dep=v[1]*s_-v[2]*ct; return 750+100*DIST*x/dep,480-100*DIST*(v[1]*ct+v[2]*s_)/dep
def U(px,py,h=0.): a,b=(px-750)/(100*DIST),(480-py)/(100*DIST); d=(a,s_+b*ct,-ct+b*s_); t=(h-ct*DIST)/d[2]; return a*t,-s_*DIST+d[1]*t
ss=Q.ss; LIT=np.array([1.,.17,.035]); font=lambda n,s:ImageFont.truetype(F+n+'.ttf',int(s*k)); new=lambda:Image.new('L',(W*S,H*S),0); SERIF='Kaisei-Tokumin-ExtraBold'
def put(im,x,y,t,s,sp=0,anchor='m',f=SERIF,v=255,fat=0.):
    d=ImageDraw.Draw(im); f=font(f,s); w=[d.textlength(q,font=f)+sp*k for q in t]; w[-1]-=sp*k; X=x*k-(sum(w)/2 if anchor=='m' else 0); b=f.getbbox('H'); oy=(b[1]+b[3])/2      # centred on the capitals
    for q,a in zip(t,w): d.text((X,y*k-oy),q,font=f,fill=v,stroke_width=int(fat*k),stroke_fill=v); X+=a
    return sum(w)/k
down=lambda im:np.asarray(im.resize((W,H),Image.LANCZOS)).astype('f4')/255
rg=np.random.default_rng(2); fib=Q.field((H,W),5*K,5*K,3,3); yy,xx=np.mgrid[0:H,0:W].astype('f4'); xx=(xx+.5)/K; yy=(yy+.5)/K
# ---- gold, laid into the lacquer: it takes the light of the place where it is
g=new(); tag=Image.open(H_+'/../../res/swtdr34mz-tag.png').convert('RGBA'); a=tag.split()[3]; hh=int(28*k); a=a.resize((int(a.width*hh/a.height),hh),Image.LANCZOS); g.paste(255,(int(40*k),int(22*k)),a)
for x,t in zip(SW,('SCALE','BLACK KEYS','SPLIT','MPE')): put(g,x+17,36,t,15.5,.7,'l')
for i,t in enumerate(NAMES): put(g,KX[i%6],KY[i//6]-92,t,17,1.4)
put(g,SEAL[0],SEAL[1]+66,'HAKUSHON!',13.5,1.0)
d=ImageDraw.Draw(g)
for x in (330,366): d.ellipse([(x-13)*k,(36-13)*k,(x+13)*k,(36+13)*k],outline=235,width=int(1.7*k))
put(g,330,36,'?',18); X,Y=366-7.6,36-6.4; q=lambda p:[((X+u*.95)*k,(Y+v*.95)*k) for u,v in p]; d.polygon(q([(1.2,3.6),(11.8,3.6),(11.8,8.4),(11,10.8),(9.6,11.9),(8,12.2),(5,12.2),(3.4,11.9),(2,10.8),(1.2,8.4)]),fill=235); d.rounded_rectangle([*q([(.4,2.2)])[0],*q([(12.6,4)])[0]],.7*k,fill=235); d.arc([*q([(9.6,4.4)])[0],*q([(15.2,8.6)])[0]],-95,95,fill=235,width=int(1.5*k))
def inlay(z,m,col,gain=1.5,floor=.42):
    lum=nd.gaussian_filter(z.max(-1),14*K); L=(floor+.9*lum/(lum+.22))[...,None]; edge=np.clip(nd.shift(m,(-1.0*K,-.8*K),order=1)-m,0,1)[...,None]; z=z*(1-.6*edge); return z*(1-m[...,None])+m[...,None]*col*(1+.10*fib[...,None])*L*gain
z=inlay(z,down(g),np.array([.92,.62,.27]))
# ---- the name: one brush, red lacquer
n=new(); put(n,548,37,'HATSCHI',53,2.6,f='Protest-Revolution'); m=down(n); hl=np.clip(m-nd.shift(m,(1.1*K,.7*K),order=1),0,1); z=inlay(z,m,np.array([.86,.034,.014]),1.5,.75); z=z+hl[...,None]*np.array([.55,.16,.08])*.55+nd.gaussian_filter(m,9*K)[...,None]*np.array([.10,.008,.002])
# ---- burnt into the bamboo; the pipe that is played glows
def onpipe(px,h=R0):
    x=0.
    for _ in range(12): zz=ZB+x*math.sin(PITCH)+h*math.cos(PITCH); x+=((U(px,FY,zz)[0]-PIV)+h*math.sin(PITCH)-x*math.cos(PITCH))/math.cos(PITCH)
    zz=ZB+x*math.sin(PITCH)+h*math.cos(PITCH); return P(PIV+x*math.cos(PITCH)-h*math.sin(PITCH),U(0,FY+10,1.45)[1],zz)
PIPES=[((HOLES[0]+HOLES[1])/2,'BASS',.55),((HOLES[1]+HOLES[2])/2,'LONG',.55),((HOLES[2]+636)/2+6,'SHAKU',1.)]; add=np.zeros((H,W),'f4'); white=np.zeros((H,W),'f4')
for px,t,on in PIPES:
    b=new(); x,y=onpipe(px); lay=Image.new('L',(int(150*k),int(50*k)),0); put(lay,75,25,t,20,2.0); lay=lay.rotate(1.6,Image.BICUBIC); b.paste(lay,(int((x-75)*k),int((y-25+2)*k))); m=np.clip(down(b)*(1.12+.12*fib),0,1); halo=(nd.gaussian_filter(m,3.*K)*.95)[...,None]; z*=(1-.96*m[...,None])*(1-halo*np.array([.45,.62,.75])); add+=on*(.70*m*(.8+.25*fib)+.42*nd.gaussian_filter(m,3.*K)+.30*nd.gaussian_filter(m,8*K)); white+=.16*on*m
# ---- what glows: lantern red, one colour everywhere
def bead(x,y,r,v):
    global add,white; q=np.hypot(xx-x,yy-y); s=q<r*6; add[s]+=v*(1.15*np.exp(-(q[s]/(r*.9))**4)*(.5+.5*np.clip((yy[s]-y)/r*.5+.6,0,1.2))+.26*np.exp(-q[s]/(r*1.25))); white[s]+=v*.50*np.exp(-((q[s])/(r*.46))**2)
for x,on in zip(SW,(1,0,1,1)): bead(x,35,7.4,.95 if on else 0)
SC=[0,1,5,7,8]; ROOT=2; tones=[(ROOT+t)%12 for t in SC]; TN=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']; onring=lambda n,R:(DX+R*math.sin(math.radians(30*n)),DY-R*math.cos(math.radians(30*n)))
for t in tones: bead(*onring(t,Q.RR),6.2 if t!=9 else 8.6,.85 if t!=9 else 1.35)      # an A sounds
t_=new(); put(t_,1292,36.5,'INIT',22,2.4); put(t_,1429,36,'SAVE',14.5,1.); d=ImageDraw.Draw(t_); [d.polygon([((x-s*5)*k,29*k),((x-s*5)*k,43*k),((x+s*6)*k,36*k)],fill=255) for x,s in ((1194,-1),(1390,1))]
t=down(t_); add+=1.0*t+.30*nd.gaussian_filter(t,3*K)+.42*nd.gaussian_filter(t,8*K); white+=.30*t
# ---- ink on the moon
ink=new(); dim=new(); put(ink,DX,DY-10,'MIYAKO',37,2.2,fat=.4); put(ink,DX,DY+27,'ON D',18,2.0,fat=.35)
for i,t in enumerate(TN): put(ink if i in tones else dim,*onring(i,120),t,19 if i in tones else 17,.6,fat=.35 if i in tones else .25)
z=z+add[...,None]*LIT*1.45+white[...,None]*np.array([1.,.62,.40])
# ---- the eye: what is bright spreads a little
b=np.minimum(np.maximum(z-.55,0),4.); small=cv2.resize(b,(W//(4*K),H//(4*K)),interpolation=cv2.INTER_AREA); bl=sum(w*cv2.GaussianBlur(small,(0,0),s_) for s_,w in ((2.5,.10),(8,.07),(26,.075))); z=z+cv2.resize(bl,(W,H),interpolation=cv2.INTER_CUBIC)
m=down(ink)*(.965+.03*fib); m=np.clip(m,0,1)[...,None]; z=z*(1-m)+m*np.array([.016,.005,.005]); m=(down(dim)*.62)[...,None]; z=z*(1-m)+m*np.array([.16,.085,.045])
rr=new(); d=ImageDraw.Draw(rr); x,y=onring(ROOT,120); d.ellipse([(x-15)*k,(y-15)*k,(x+15)*k,(y+15)*k],outline=255,width=int(2.2*k)); m=down(rr)[...,None]*.9; z=z*(1-m)+m*np.array([.62,.02,.01])
ux,uy=xx/1500-.5,yy/960-.5; vig=1-.40*ss(.42,.95,np.sqrt(ux**2*1.1+uy**2*1.05)*1.35); aces=lambda z:np.clip((z*(2.51*z+.03))/(z*(2.43*z+.59)+.14),0,1)**(1/2.2); im=aces(1.06*np.maximum(z*vig[...,None],0)**1.04)
Image.fromarray((np.clip(im+rg.normal(size=(H,W,1))*.0035,0,1)*255+.5).astype('u1')).save(sys.argv[2])
