"""The plugin's pictures from the renders of scene.py: assets.py DIR ../../res/gui     (DIR = the .exr files of all jobs in jobs.txt)
panel.jpg 200 % at rest with everything that is written, lit.jpg the same with everything alight, turns.jpg every cap in 24 places over 72 degrees (its blossom comes round five times),
pointer.png the red stone in 37 places, petals.png six petals in 16 places of their tumbling; src/Keys.h = where things are"""
import sys,os,math,re,numpy as np,cv2,OpenEXR
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
D,OUT=sys.argv[1],sys.argv[2]; H_=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H_); import painted as Q; F=H_+'/fonts/'; K=2; W,H=1500*K,960*K; S=2; k=S*K; os.makedirs(OUT,exist_ok=True)
rd=lambda f:OpenEXR.File(D+'/'+f+'.exr').channels()['RGBA'].pixels.astype('f4')
jobs=[l.split() for l in open(H_+'/jobs.txt') if l.strip()]
def join(what,w,h):      # the tiles overlap: soft seams
    A=np.zeros((h,w,3),'f4'); N=np.zeros((h,w,1),'f4')
    for name,pct,spp,wh,x,y,cw,ch in jobs:
        if wh!=what: continue
        t=rd(wh+'_'+name)[...,:3]; th,tw=t.shape[:2]; X,Y=int(x)*K,int(y)*K; r=lambda n,a,b:np.minimum(np.clip((np.arange(n)+1)/(20*K),0,1) if a else 1,np.clip((n-np.arange(n))/(20*K),0,1) if b else 1)*np.ones(n); m=(r(th,Y>0,Y+th<h-2)[:,None]*r(tw,X>0,X+tw<w-2)[None])[...,None].astype('f4')+1e-4; th,tw=min(th,h-Y),min(tw,w-X); A[Y:Y+th,X:X+tw]+=(t*m)[:th,:tw]; N[Y:Y+th,X:X+tw]+=m[:th,:tw]
    assert (N>0).all(),(what,'holes'); return A/N
src=open(H_+'/scene.py').read(); KX=[106+166*i for i in range(6)]; KY,SW,HOLES,FY,SEAL=(eval(re.search(n+r'=(\([^)]*\)|\d+)',src)[1]) for n in ('KY','SW','HOLES','FY','SEAL')); DX,DY=Q.DX,Q.DY; NAMES=Q.GUARDS
T,DIST,PITCH,PIV,R0,ZB=math.radians(13),34.,math.radians(12),-7.9,.80,.80; ct,s_=math.cos(T),math.sin(T)
def P(x,y,h): v=(x,y+s_*DIST,h-ct*DIST); dep=v[1]*s_-v[2]*ct; return 750+100*DIST*x/dep,480-100*DIST*(v[1]*ct+v[2]*s_)/dep
def U(px,py,h=0.): a,b=(px-750)/(100*DIST),(480-py)/(100*DIST); d=(a,s_+b*ct,-ct+b*s_); t=(h-ct*DIST)/d[2]; return a*t,-s_*DIST+d[1]*t
ss=Q.ss; LIT=np.array([1.,.17,.035],'f4'); SERIF='Kaisei-Tokumin-ExtraBold'; font=lambda n,s:ImageFont.truetype(F+n+'.ttf',int(s*k)); new=lambda:Image.new('L',(W*S,H*S),0)
def put(im,x,y,t,s,sp=0,anchor='m',f=SERIF,v=255):
    d=ImageDraw.Draw(im); f=font(f,s); w=[d.textlength(q,font=f)+sp*k for q in t]; w[-1]-=sp*k; X=x*k-(sum(w)/2 if anchor=='m' else 0); b=f.getbbox('H'); oy=(b[1]+b[3])/2      # centred on the capitals
    for q,a in zip(t,w): d.text((X,y*k-oy),q,font=f,fill=v); X+=a
down=lambda im:cv2.resize(np.asarray(im),(W,H),interpolation=cv2.INTER_AREA).astype('f4')/255
G=lambda a,s:cv2.GaussianBlur(a,(0,0),s) if s<12 else cv2.resize(cv2.GaussianBlur(cv2.resize(a,(a.shape[1]//4,a.shape[0]//4),interpolation=cv2.INTER_AREA),(0,0),s/4),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)
sh=lambda m,dy,dx:cv2.warpAffine(m,np.float32([[1,0,dx],[0,1,dy]]),(m.shape[1],m.shape[0]))
rg=np.random.default_rng(2); fib=Q.field((H,W),5*K,5*K,3,3).astype('f4'); yy,xx=np.mgrid[0:H,0:W].astype('f4'); xx=(xx+.5)/K; yy=(yy+.5)/K; grain=rg.normal(size=(H,W,1)).astype('f4')*.0035
aces=lambda z:np.clip((z*(2.51*z+.03))/(z*(2.43*z+.59)+.14),0,1)**(1/2.2)
def bloom(z): b=np.minimum(np.maximum(z-.55,0),4.); small=cv2.resize(b,(W//(4*K),H//(4*K)),interpolation=cv2.INTER_AREA); return cv2.resize(sum(w*cv2.GaussianBlur(small,(0,0),q) for q,w in ((2.5,.10),(8,.07),(26,.075))).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC)
def vig(z,x0=0,y0=0): h,w=z.shape[:2]; Y,X=np.mgrid[0:h,0:w].astype('f4'); ux,uy=((X+.5)/K+x0)/1500-.5,((Y+.5)/K+y0)/960-.5; return 1-.40*ss(.42,.95,np.sqrt(ux**2*1.1+uy**2*1.05)*1.35)[...,None]
grade=lambda z,x0=0,y0=0,v=True:aces(1.06*np.maximum(z*(vig(z,x0,y0) if v else 1),0)**1.04)
save=lambda im,n,q:Image.fromarray((np.clip(im,0,1)*255+.5).astype('u1')).save(OUT+'/'+n,quality=q,subsampling=0)
z=join('panel',W,H); more=np.maximum(join('lit',W,H)-z,0)
# ---- gold, laid into the lacquer: it takes the light of the place where it is
g=new(); tag=Image.open(H_+'/../../res/swtdr34mz-tag.png').convert('RGBA'); a=tag.split()[3]; hh=int(28*k); a=a.resize((int(a.width*hh/a.height),hh),Image.LANCZOS); g.paste(255,(int(40*k),int(22*k)),a)
for x,t in zip(SW,('SCALE','BLACK KEYS','SPLIT','MPE')): put(g,x+17,36,t,15.5,.7,'l')
for i,t in enumerate(NAMES): put(g,KX[i%6],KY[i//6]-92,t,17,1.4)
put(g,SEAL[0],SEAL[1]+66,'HAKUSHON!',13.5,1.0)
def inlay(z,m,col,gain=1.5,floor=.42):
    lum=G(z.max(-1),14*K); L=(floor+.9*lum/(lum+.22))[...,None]; edge=np.clip(sh(m,-1.0*K,-.8*K)-m,0,1)[...,None]; z=z*(1-.6*edge); return z*(1-m[...,None])+m[...,None]*col*(1+.10*fib[...,None])*L*gain
z=inlay(z,down(g),np.array([.92,.62,.27],'f4'))
# ---- the name: one brush, red lacquer
n=new(); put(n,548,37,'HATSCHI',53,2.6,f='Protest-Revolution'); m=down(n); hl=np.clip(m-sh(m,1.1*K,.7*K),0,1); z=inlay(z,m,np.array([.86,.034,.014],'f4'),1.5,.75); z=z+hl[...,None]*np.array([.55,.16,.08],'f4')*.55+G(m,9*K)[...,None]*np.array([.10,.008,.002],'f4')
# ---- cut into the bamboo; the pipe that is played glows
def onpipe(px,h=R0,up=10):
    x=0.
    for _ in range(12): zz=ZB+x*math.sin(PITCH)+h*math.cos(PITCH); x+=((U(px,FY,zz)[0]-PIV)+h*math.sin(PITCH)-x*math.cos(PITCH))/math.cos(PITCH)
    zz=ZB+x*math.sin(PITCH)+h*math.cos(PITCH); return P(PIV+x*math.cos(PITCH)-h*math.sin(PITCH),U(0,FY+up,1.45)[1],zz)
add=np.zeros((H,W),'f4'); white=np.zeros((H,W),'f4'); PIPES=[((HOLES[2]+636)/2+6,'SHAKU'),((HOLES[1]+HOLES[2])/2,'LONG'),((HOLES[0]+HOLES[1])/2,'BASS')]; WHERE=[]
for px,t in PIPES:
    b=new(); x,y=onpipe(px); WHERE.append((x,y+2)); lay=Image.new('L',(int(150*k),int(50*k)),0); put(lay,75,25,t,20,2.0); lay=lay.rotate(1.6,Image.BICUBIC); b.paste(lay,(int((x-75)*k),int((y-25+2)*k))); m=np.clip(down(b)*(1.12+.12*fib),0,1); halo=(G(m,3.*K)*.95)[...,None]; z=z*(1-halo*np.array([.55,.68,.78],'f4')); lum=G(z.max(-1),14*K)[...,None]; z=z*(1-m[...,None])+m[...,None]*np.array([.62,.36,.145],'f4')*(.45+.9*lum/(lum+.2))*(1+.15*fib[...,None]);      # cut in and filled with pale gold
    add+=.70*m*(.8+.25*fib)+.42*G(m,3.*K)+.30*G(m,8*K); white+=.16*m
still=grade(z)+grain; save(still,'panel.jpg',90)
# ---- everything alight: lantern red, one colour everywhere
def bead(x,y,r,v):
    q0=slice(int(max(0,y-60)*K),int((y+60)*K)),slice(int(max(0,x-60)*K),int((x+60)*K)); q=np.hypot(xx[q0]-x,yy[q0]-y); add[q0]+=v*(1.15*np.exp(-(q/(r*.9))**4)*(.5+.5*np.clip((yy[q0]-y)/r*.5+.6,0,1.2))+.26*np.exp(-q/(r*1.25))); white[q0]+=v*.50*np.exp(-(q/(r*.46))**2)
for x in SW: bead(x,35,7.4,.95)
RING=[(DX+Q.RR*math.sin(math.radians(30*n)),DY-Q.RR*math.cos(math.radians(30*n))) for n in range(12)]
for x,y in RING: bead(x,y,8.6,1.35)
HX=[(181,227),(336.5,218),(492,210),(723.5,196.5)]      # (measured on the render)
for x,y in HX:      # the light comes from the depth of the pipe: a deep edge above on the left, bright below; and it falls out on the cane around the hole
    d=np.hypot(xx-x,yy-y); e=np.hypot((xx-x-6)/1.0,(yy-y-7)/1.05); inn=1-ss(27,30.5,d); more*=(1-inn*(1-(.10+1.15*ss(27,5,e))))[...,None]; add+=.30*np.exp(-np.maximum(d-28,0)/7.5)*ss(27,31,d)*(1-ss(45,60,d))
l=z+more+add[...,None]*LIT*1.45+white[...,None]*np.array([1.,.62,.40],'f4'); l=l+np.maximum(bloom(l)-bloom(z),0)
save(grade(l)+grain,'lit.jpg',90)
# ---- the caps, 24 places, each in a cell of 84 around its knob
C_=84
def cells(q):
    o=[]
    for r,(n,y0) in enumerate((('t',490),('u',726))): im=rd('turn%d_%s%d'%(q,n,q))[...,:3]; im=grade(im,60,y0); o+=[im[int((KY[r]-y0-C_/2)*K):][:C_*K,int((x-60-C_/2)*K):int((x-60+C_/2)*K)] for x in KX]
    return np.hstack(o)
at_=np.vstack([cells(q) for q in range(24)]); Image.fromarray((np.clip(at_,0,1)*255+.5).astype('u1')).save(OUT+'/turns.jpg',quality=86,subsampling=2,optimize=True); print('turns',at_.shape)
# ---- the pointer: 37 places of its way, 7.5 degrees apart, each in a cell of 84 around the axis (at the height of the stone)
ZP=.275; AX=[P(*U(x,y),ZP) for y in KY for x in KX]; ax=AX[2]; ce=[]
def cut(a): return np.dstack([a[...,:3]*a[...,3:],a[...,3]])
for q in range(37):
    p=rd('pointer%d_pt'%q); a=np.clip(p[...,3],0,1); c=grade(p[...,:3]/np.maximum(a,1e-3)[...,None],v=False); X,Y=(ax[0]-C_/2-396)*K,(ax[1]-C_/2-494)*K; ce.append(cv2.warpAffine(np.dstack([c*a[...,None],a]).astype('f4'),np.float32([[1,0,-X],[0,1,-Y]]),(C_*K,C_*K),flags=cv2.INTER_LINEAR))
o=np.hstack(ce); o[...,:3]/=np.maximum(o[...,3:],1e-3); Image.fromarray((np.clip(o,0,1)*255+.5).astype('u1'),'RGBA').save(OUT+'/pointer.png')
p=rd('petals_pe'); a=np.clip(p[...,3],0,1); c=grade(p[...,:3]/np.maximum(a,1e-3)[...,None]*1.15,v=False); Image.fromarray((np.clip(np.dstack([c,a]),0,1)*255+.5).astype('u1'),'RGBA').save(OUT+'/petals.png'); print('petals',p.shape)
hole=HX; f=lambda v:', '.join('%.1ff'%q for q in v)
open(H_+'/../../src/Keys.h','w').write('''/* made by tools/design/assets.py: where things are on the panel */
#pragma once
static constexpr float KNOB_X[6] = { %s }, KNOB_Y[2] = { %s }, AXIS_X[12] = { %s }, AXIS_Y[12] = { %s }, MOON_X = %.1ff, MOON_Y = %.1ff, RING_R = %.1ff, SEAL_X = %.1ff, SEAL_Y = %.1ff,
    BEAD_X[4] = { %s }, BEAD_Y = 35.0f, HOLE_X[4] = { %s }, HOLE_Y[4] = { %s }, PIPE_X[3] = { %s }, PIPE_Y[3] = { %s };
'''%(f(KX),f(KY),f(a for a,b in AX),f(b for a,b in AX),DX,DY,Q.RR,*SEAL,f(SW),f(a for a,b in hole),f(b for a,b in hole),f(a for a,b in WHERE),f(b for a,b in WHERE))); print(open(H_+'/../../src/Keys.h').read())
