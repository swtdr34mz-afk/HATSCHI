"""what is painted on the lacquer, in the manner of maki-e (gold and silver powder, cut gold leaf, relief): mist, Fuji, waves, a crane, the brushed ring around the moon;
   the moon's face; the twelve sword guards of the knobs. Everything drawn here, nothing taken from pictures. Panel units (1500 x 960) times S"""
import math,numpy as np,cairocffi as cairo,cv2
from scipy import ndimage as nd
S=3; W,H=1500*S,960*S; DX,DY,MR,RR=1258,300,146,186      # the moon: place, radius, radius of the ring
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,'f4')-a)/(b-a),0,1))
def field(shape,sy,sx,seed,octaves=1,gain=.5):
    r=np.random.default_rng(seed); o=np.zeros(shape,'f4'); a=1.; t=0
    for k in range(octaves):
        gy,gx=max(2,int(shape[0]/sy*2**k)+3),max(2,int(shape[1]/sx*2**k)+3); g=cv2.resize(r.normal(size=(gy,gx)).astype('f4'),(shape[1],shape[0]),interpolation=cv2.INTER_CUBIC); o+=a*g; t+=a*a; a*=gain
    return o/o.std()
class Pen:
    def __init__(p,w,h,k): p.s=cairo.ImageSurface(cairo.FORMAT_A8,w,h); p.c=cairo.Context(p.s); p.c.scale(k,k); p.c.set_source_rgba(1,1,1,1); p.c.set_line_cap(1); p.c.set_line_join(1)
    def get(p): p.s.flush(); return np.frombuffer(p.s.get_data(),'u1').reshape(p.s.get_height(),p.s.get_stride())[:,:p.s.get_width()].astype('f4')/255
def leaf(c,x,y,a,l,w,bend=0.,tip=.62):      # one feather, one leaf, one blade: from (x,y) towards the angle a
    c.save(); c.translate(x,y); c.rotate(a); c.move_to(0,0); c.curve_to(l*.25,-w*.75,l*tip,-w+bend*.5,l,bend); c.curve_to(l*tip,w*.8+bend*.6,l*.25,w*.62,0,0); c.close_path(); c.fill(); c.restore()
# ---------------------------------------------------------------- the crane
def crane(k,x,y,size,rot=0.):
    """returns masks: silver (white feathers), gold (lines, the black feathers of the real bird), red (crown); neck to the right"""
    P=[Pen(W,H,k) for _ in range(3)]
    for p in P: p.c.translate(x,y); p.c.rotate(rot); p.c.scale(size/100,size/100)
    A,B,R=(p.c for p in P); pi=math.pi
    def wing(c1,c2,root,ang,span,n,up):      # primaries, secondaries, coverts: three rows, each a little shorter
        rx,ry=root
        for row,(l0,w0,sh) in enumerate(((1.,3.1,0.),(.66,2.7,.03),(.40,2.4,.06))):
            for i in range(n):
                t=i/(n-1); bx=rx+span*.62*t*math.cos(ang); by=ry+span*.62*t*math.sin(ang)-up*4.5*math.sin(pi*t); a=ang+up*(1.62-1.40*t**1.5); l=span*l0*(.40+.42*math.sin(pi*(.18+.62*t))+.10*t); dark=row==0 and t<.60
                leaf(c2 if dark else c1,bx,by,a,l,w0*1.15,up*-1.6)
                if row<2: c2.set_line_width(.34); c2.move_to(bx,by); c2.line_to(bx+l*.86*math.cos(a),by+l*.86*math.sin(a)); (c2.stroke() if not dark else c2.new_path())
        c1.set_line_width(4.6); c1.move_to(rx,ry); c1.curve_to(rx+span*.2*math.cos(ang),ry+span*.2*math.sin(ang)-up*5,rx+span*.45*math.cos(ang),ry+span*.45*math.sin(ang)-up*5,rx+span*.66*math.cos(ang),ry+span*.66*math.sin(ang)-up*1); c1.stroke()
    wing(A,B,(-1,-4),math.radians(-122),76,16,-1); wing(A,B,(7,-2),math.radians(24),66,15,1)
    A.move_to(-22,5); A.curve_to(-14,-8,8,-9,17,-6); A.curve_to(10,5,-6,10,-22,5); A.fill()
    for i in range(7): leaf(A,-17,4,pi-.30+.10*i,15,2.0)
    for d in (0,2.2): B.set_line_width(1.1); B.move_to(-16,5+d*.6); B.curve_to(-28,9+d,-36,9+d,-47,8+d*1.5); B.stroke()
    A.set_line_width(4.); A.move_to(13,-6); A.curve_to(24,-9,29,-16,41,-17); A.stroke(); B.set_line_width(2.6); B.move_to(21,-9.4); B.curve_to(27,-13,32,-16.6,40,-17.2); B.stroke()
    A.arc(42.5,-17.6,3.3,0,2*pi); A.fill(); B.move_to(44,-19.); B.line_to(60,-16.8); B.line_to(44.4,-15.6); B.close_path(); B.fill(); R.arc(42.3,-19.6,2.5,pi,2*pi); R.fill(); B.arc(44.2,-17.9,.7,0,2*pi); B.fill()
    return [p.get() for p in P]
# ---------------------------------------------------------------- the whole lacquer
def table():
    """gold cover 0..1, relief, how silvery, red"""
    y,x=np.mgrid[0:H,0:W].astype('f4'); x=(x+.5)/S; y=(y+.5)/S; r=np.random.default_rng(3); gold=np.zeros((H,W),'f4'); up=np.zeros((H,W),'f4'); silver=np.zeros((H,W),'f4'); red=np.zeros((H,W),'f4')
    grain=r.random((H,W),'f4'); grain=np.maximum(grain,nd.zoom(r.random((H//2,W//2),'f4'),2,order=0)[:H,:W]*.985); speck=lambda d:(grain>1-np.clip(d,0,1)*.62).astype('f4')      # powder, sprinkled through a tube of bamboo: the density makes the picture
    # mist: long banks, their upper edge sharp, the lower one lost
    dens=np.zeros((H,W),'f4'); n1=field((H,W),70*S,420*S,11,3); n2=field((H,W),24*S,200*S,12,3)
    for cx_,cy_,sx,th,a in ((330,104,330,24,.42),(720,366,250,20,.34),(170,392,210,22,.44),(1240,560,330,40,.30),(1060,655,260,30,.36),(480,646,300,20,.22),(60,646,190,26,.36),(900,905,330,34,.26),(300,930,420,40,.34)):
        e=np.exp(-((x-cx_)/sx)**4); d=(y-cy_)/th+.42*n1+.25*n2; dens=np.maximum(dens,a*e*np.where(d<0,np.exp(-(d/.35)**2),np.exp(-(d/1.7)**2)))
    dens*=np.clip(.75+.35*n2,0,1.3)
    # Fuji, under the moon
    px,py=1196,552; dx=x-px; s_=np.abs(dx); ridge=py+np.where(s_<16,.05*s_,.8+(s_-16)*.82-np.clip(s_-16,0,400)**2*.00092)+3.2*field((H,W),30*S,22*S,21,2)*ss(8,60,s_)*.6
    inside=ss(-.6,.6,y-ridge); depth=y-ridge; streak=field((H,W),240*S,9*S,22,3); ang=dx/np.maximum(y-py+60,20); lines=np.sin(ang*46+2.2*field((H,W),90*S,40*S,23,2)); snow=inside*ss(6,-6,depth+(y-py)*.0-(44+20*streak+12*lines)*np.clip(1.15-s_/165,0,1))*ss(215,150,s_); body=inside*np.exp(-np.maximum(depth,0)/64.)*(.40+.20*lines)*ss(800,640,y); dens=np.where(inside>.5,np.maximum(body,dens*.8),dens)
    gold=np.maximum(speck(dens),snow*(.90+.1*(grain>.2))); silver=np.maximum(silver,snow); up+=.22*snow*(.75+.25*np.clip(lines,-1,1)); edge=np.exp(-((y-ridge)/1.1)**2)*(s_<260)*ss(260,130,s_); gold=np.maximum(gold,edge); up=np.maximum(up,edge)
    # cut gold leaf, small squares and slivers, thickest in the mist
    k=Pen(W,H,S); place=nd.gaussian_filter(cv2.resize(dens,(W//6,H//6),interpolation=cv2.INTER_AREA),3); n=0
    while n<900:
        a,b=r.uniform(0,1500),r.uniform(70,960)
        if r.random()<place[min(int(b*S/6),H//6-1),min(int(a*S/6),W//6-1)]*2.2 and math.hypot(a-DX,b-DY)>RR+16:
            k.c.save(); k.c.translate(a,b); k.c.rotate(r.uniform(0,3)); l=r.uniform(1.2,3.8); q=l*(r.uniform(.8,1.2) if r.random()<.7 else r.uniform(.12,.25)); l*=1 if q>.4*l else 2.6; k.c.rectangle(-l/2,-q/2,l,q); k.c.fill(); k.c.restore(); n+=1
        elif r.random()<.02: n+=.2
    m=k.get(); gold=np.maximum(gold,m); up=np.maximum(up,.35*m)
    # the sea: rows of arcs, worn where hands lay
    k=Pen(W,H,S); c=k.c; R0=31.
    for row in range(28,-1,-1):
        yy=985-row*R0*.5
        for i in range(-1,27):
            xx=i*2*R0*.98+(row%2)*R0*.98; c.set_operator(cairo.OPERATOR_CLEAR); c.arc(xx,yy,R0,0,7); c.fill(); c.set_operator(cairo.OPERATOR_OVER)
            for q,w in ((R0-.8,1.5),(R0*.74,1.0),(R0*.49,1.0),(R0*.25,1.0)): c.set_line_width(w); c.arc(xx,yy,q,math.pi*.98,math.pi*2.02); c.stroke()
    m=k.get(); wear=np.clip(.80+.38*field((H,W),120*S,260*S,31,4),0,1); fade=ss(838,930,y-18*field((H,W),60*S,300*S,32,2))*ss(1140,960,x+40*n1)*.92+.0; m=m*(grain<(wear*fade*1.15)); gold=np.maximum(gold,m); up=np.maximum(up,.6*m)
    # the ring: one stroke of a broad brush, full at first, dry at the end
    th=np.degrees(np.arctan2(x-DX,-(y-DY))); t=((th-196)%360)/344.; rad=np.hypot(x-DX,(y-DY)); wv=RR+2.6*np.sin(np.radians(th)*2+.6)+1.6*np.sin(np.radians(th)*3+2); half=(9.8+3.4*np.cos(np.radians(th-215))+1.2*np.sin(np.radians(th)*5))*ss(0,.012,t)*(.55+.45*ss(1.,.90,t)); u=(rad-wv)/half
    b1=field((900,2400),900/46,2400/3.2,41,3); b2=field((900,2400),900/110,2400/8,42,2); pu=np.clip((u*.5+.5)*899,0,899); pt=np.clip(t*2399,0,2399); hair=cv2.remap(b1,pt.astype('f4'),pu.astype('f4'),1); hair2=cv2.remap(b2,pt.astype('f4'),pu.astype('f4'),1); dry=ss(.22,1.02,t)*1.75-1.45+.55*np.abs(u)**3; cover=(np.abs(u)<1+.10*hair2)*ss(-.12,.12,hair+.5*hair2-dry)*(t<1); gold=np.maximum(gold*(1-(np.abs(u)<1.6)*(t<1)*.8),cover); up=np.where(cover>.02,.55+.22*hair*ss(.02,.3,cover),up); silver*=1-cover
    a,b,cR=crane(S,980,392,97,math.radians(-6)); near=nd.gaussian_filter(np.maximum(a,b),3*S)>.02; gold=np.where(near,gold*.25,gold); w=np.maximum(np.maximum(a,b),cR); gold=np.maximum(gold,w); silver=np.where(w>.1,a*(1-b),silver); up=np.where(w>.05,.5*a+.95*b+.5*cR,up); red=cR
    # powder is never quite even
    gold=np.clip(gold*(.93+.05*field((H,W),8*S,8*S,51,2)),0,1); return gold,nd.gaussian_filter(up,.6*S/3),silver,red
# ---------------------------------------------------------------- the moon, as it stands over the northern half of the earth
def moon(n=1100):
    y,x=np.mgrid[0:n,0:n].astype('f4'); x=(x+.5)/n*2.04-1.02; y=1.02-(y+.5)/n*2.04; q=x*x+y*y; z=np.sqrt(np.clip(1-q,0,1)); r=np.random.default_rng(8); f=lambda s,k,o=4:field((n,n),n*s,n*s,k,o)
    wx,wy=x+.030*f(.12,1)+.012*f(.03,3,3),y+.030*f(.12,2)+.012*f(.03,4,3); at=lambda lo,la:(math.cos(math.radians(la))*math.sin(math.radians(lo)),math.sin(math.radians(la)),math.cos(math.radians(la))*math.cos(math.radians(lo))); wz=np.sqrt(np.clip(1-wx**2-wy**2,0,1)); sea=np.zeros((n,n),'f4')
    for lo,la,rr,d in ((-16,33,18,1.),(18,28,11,1.),(31,8,12.5,1.05),(59,17,7,1.),(51,-7,9.5,.85),(35,-15,5,.8),(-16,-20,10,.78),(-39,-24,6,.95),(-57,20,17,.92),(-48,4,14,.80),(-46,38,11,.85),(-23,-9,7,.75),(-31,7,7,.62),(4,13,4,.6),(2,2,4,.5),(-24,56,5,.6),(-8,57,5,.6),(8,56,5,.6),(24,55,5,.55),(84,-1,6,.6),(-36,17,10,.8)):
        a=at(lo,la); d_=np.degrees(np.arccos(np.clip(wx*a[0]+wy*a[1]+wz*a[2],-1,1))); sea=np.maximum(sea,d*ss(rr*1.13,rr*.86,d_))
    sea=np.clip(nd.gaussian_filter(sea,n*.004)*(.88+.10*f(.08,5)),0,1.05); alb=1.-.50*sea+.055*f(.05,6,5)*(1-.4*sea); hgt=np.zeros((n,n),'f4')
    def crater(cx,cy,R,depth):      # seen from the side near the rim: flattened
        k=int((R*2.2+.01)*n/2.04)+2; i,j=int((1.02-cy)/2.04*n),int((cx+1.02)/2.04*n); w=slice(max(0,i-k),i+k),slice(max(0,j-k),j+k); c=max(.2,math.sqrt(max(0,1-cx*cx-cy*cy))); a=math.atan2(cy,cx); dx,dy=x[w]-cx,y[w]-cy; u=(dx*math.cos(a)+dy*math.sin(a))/c; v=-dx*math.sin(a)+dy*math.cos(a); d=np.sqrt(u*u+v*v)/R*(1+.022*np.sin(3*np.arctan2(v,u)+cx*40)+.012*np.sin(7*np.arctan2(v,u))); hgt[w]+=depth*R*np.where(d<1,-1.+1.35*d**2.6,.35*np.exp(-(d-1)/.28)); return w,d
    c=0
    while c<2100:
        a,b=r.uniform(-1,1),r.uniform(-1,1)
        if a*a+b*b>.97: continue
        i,j=int((1.02-b)/2.04*n),int((a+1.02)/2.04*n)
        if r.random()<sea[i,j]*.86: continue
        R=min(.030,.0040*(1-r.random())**-.52); crater(a,b,R,r.uniform(.4,1.)); c+=1
    for lo,la,R,ray,k in ((-11.4,-43.3,.027,.95,15),(-20,9.7,.027,.36,14),(-38,8.1,.012,.26,12),(-47.5,23.7,.013,.20,9),(46.8,16.1,.010,.17,7),(-68,-5,.012,.16,8),(61,-9,.020,.22,9)):
        a=at(lo,la); w,d=crater(a[0],a[1],R,1.); dx,dy=x-a[0],y-a[1]; d=np.hypot(dx,dy); t=np.arctan2(dy,dx); g=np.random.default_rng(int(ray*100)); v=np.zeros_like(x)
        for _ in range(k): c0=g.uniform(-math.pi,math.pi); L_=ray*g.uniform(.45,1.); v+=np.exp(-(((t-c0+math.pi)%(2*math.pi)-math.pi)*d/(.006+.018*d))**2)*np.exp(-(d/L_)**2*1.5)*g.uniform(.5,1.)
        alb+=.22*np.clip(v,0,1.3)*(.8+.3*f(.02,9,2))*(d>R*.9)+.30*np.exp(-(d/(R*2.1))**2)
    hgt+=.0035*f(.03,10,5)*(1-.7*sea); gy,gx=np.gradient(nd.gaussian_filter(hgt,.8)); shade=np.clip(1+(-gx*.85+gy*.55)*n*.13,.62,1.45); face=np.clip(alb*shade,0.05,1.6)*(.55+.45*z**.45)
    return np.where(q<1,face,0),ss(1.0,.992,np.sqrt(q))
# ---------------------------------------------------------------- twelve sword guards, each with the picture of what its knob does
G=dict(R=.72,rim=.655,inn=.395,hole=.352)
def guard(name,n=560):
    """iron that stays, gold laid into it. The knob sits where the blade went through"""
    k=n/1.5; I,A=Pen(n,n,1),Pen(n,n,1); pi=math.pi
    for p in (I,A): p.c.translate(n/2,n/2); p.c.scale(k,k)
    c,g=I.c,A.c; r0,r1=.375,.675; r=np.random.default_rng(sum(map(ord,name))); pol=lambda R,a:(R*math.cos(a),R*math.sin(a))
    def disc(c,x,y,R): c.new_path(); c.arc(x,y,R,0,2*pi); c.fill()
    def line(c,pts,w): c.set_line_width(w); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.stroke()
    if name=='EDGE':      # grass in the wind, every blade an edge
        for i in range(30): a=i*2*pi/30+r.uniform(-.03,.03); w=r.uniform(.013,.021); q=[pol(r0+(r1-r0)*t,a+.62*t**1.5) for t in np.linspace(0,1,14)]; [line(c,[q[j],q[j+1]],w*2*(1.15-.85*j/13)) for j in range(13)]
        for i in range(0,30,5): a=i*2*pi/30+.10; line(g,[pol(r0+(r1-r0)*t,a+.62*t**1.5) for t in np.linspace(.05,.95,14)],.012)
    elif name=='AIR':      # clouds
        for i in range(6):
            a=i*pi/3; x,y=pol(.525,a); 
            for da,R,s in ((0,.525,.088),(.19,.500,.068),(-.19,.505,.070),(.34,.53,.050),(-.33,.535,.052),(.08,.585,.066)): disc(c,*pol(R,a+da),s)
            t=np.linspace(0,1,40); q=[(x+(.066-.052*u)*math.cos(a+1.2+u*8.5),y+(.066-.052*u)*math.sin(a+1.2+u*8.5)) for u in t]; line(g,q,.013); line(c,[pol(.38,a),pol(.67,a)],.05)
            line(c,[pol(.62,a+pi/6-.22),pol(.625,a+pi/6),pol(.62,a+pi/6+.22)],.018); line(c,[pol(.43,a+pi/6-.24),pol(.435,a+pi/6),pol(.43,a+pi/6+.24)],.018)
    elif name=='BAMBOO':
        for a0 in (.5,.5+2*pi/3,.5+4*pi/3):
            q=[pol(.525+.03*math.sin(3*t),a0+t) for t in np.linspace(0,2.0,40)]; line(c,q,.040)
            for j in (6,17,28,38): x,y=q[j]; a=math.atan2(y,x); line(g,[pol(math.hypot(x,y)-.026,a),pol(math.hypot(x,y)+.026,a)],.012)
        for i in range(12):
            a=i*2*pi/12+.2; x,y=pol(.39 if i%2 else .665,a); d=a+(0 if i%2 else pi)
            for o in (-.62,0,.62): leaf(c,x,y,d+o,.205,.030)
            if i%3==0: c_=g; line(g,[(x,y),(x+.15*math.cos(d),y+.15*math.sin(d))],.009)
    elif name=='WARM':      # the sun: straight and burning rays
        for i in range(12): a=i*2*pi/12; c.move_to(*pol(r0,a-.105)); c.line_to(*pol(r1,a-.012)); c.line_to(*pol(r1,a+.012)); c.line_to(*pol(r0,a+.105)); c.close_path(); c.fill(); q=[pol(r0+(r1-r0)*t,a+pi/12+.085*math.sin(t*2*pi*1.2)) for t in np.linspace(0,1,20)]; [line(c,[q[j],q[j+1]],.056*(1.1-.8*j/19)) for j in range(19)]; line(g,[pol(.40,a),pol(.62,a)],.013)
    elif name=='LIFE':      # two cranes, wing tip to beak
        for s in (0,pi):
            for i in range(15): t=i/14; a=s+.16+2.15*t; x,y=pol(.385,a); leaf(c,x,y,a+.34-.35*t,.285,.040,tip=.7); (line(g,[pol(.41,a),pol(.60,a+.10-.06*t)],.008) if i%2==0 else None)
            q=[pol(.40+.16*math.sin(t*1.35)+.02,s-.02-.66*t) for t in np.linspace(0,1,18)]; line(c,q,.040); disc(c,*q[-1],.033); e=q[-1]; a=s-.68; line(c,[e,pol(math.hypot(*e)-.035,a-.17)],.017); disc(g,e[0],e[1],.017); line(c,[pol(.40,s+2.36),pol(.67,s+2.42)],.034)
    elif name=='SNEEZE':      # blossoms, torn from the branch
        def fl(c_,x,y,R,o,hole=False):
            for j in range(5):
                a=o+j*2*pi/5; c_.save(); c_.translate(x,y); c_.rotate(a); c_.move_to(.12*R,0); c_.curve_to(.35*R,-.52*R,.90*R,-.50*R,1.*R,-.17*R); c_.line_to(.86*R,0); c_.line_to(1.*R,.17*R); c_.curve_to(.90*R,.50*R,.35*R,.52*R,.12*R,0); c_.close_path(); c_.fill(); c_.restore()
        for i in range(5):
            a=i*2*pi/5-pi/2; x,y=pol(.527,a); fl(c,x,y,.158,a); disc(g,x,y,.024); [line(g,[(x+.03*math.cos(b),y+.03*math.sin(b)),(x+.088*math.cos(b),y+.088*math.sin(b))],.007) for b in np.linspace(0,2*pi,11)[:-1]]
            for R,o,q in ((.44,.50,.3),(.60,.72,1.2),(.62,.52,2.)): leaf(c,*pol(R,a+o),a+o+q,.095,.032); 
            line(c,[pol(.38,a+pi/5),pol(.665,a+pi/5+.12)],.016)
    elif name=='VIB':      # waves that break
        for i in range(8):
            a=i*2*pi/8; t=np.linspace(0,1,34); q=[pol(.385+.235*math.sin(u*pi*.62)**1.1,a+.86*u) for u in t]; [line(c,[q[j],q[j+1]],.074*(1-.55*j/33)) for j in range(33)]; x,y=pol(.565,a+.80); h=[(x+(.052-.040*u)*math.cos(a+.2-u*7.4),y+(.052-.040*u)*math.sin(a+.2-u*7.4)) for u in t]; line(c,h,.024)
            line(g,[pol(.372+.235*math.sin(u*pi*.62)**1.1,a+.86*u-.015) for u in t[3:26]],.010); disc(c,*pol(.645,a+.60),.018); disc(c,*pol(.622,a+.42),.013); disc(g,*pol(.645,a+.60),.008)
    elif name=='RATE':      # three commas, turning
        for i in range(3):
            a=i*2*pi/3; t=np.linspace(0,1,50); q=[pol(.525+.115*u**1.2,a+1.95*u) for u in t]; [line(c,[q[j],q[j+1]],.215*(1-.90*(j/49)**.8)) for j in range(49)]; line(g,[pol(.525+.115*u**1.2,a+1.95*u) for u in t[2:40]],.012); x,y=q[0]; g.set_line_width(.012); g.new_path(); g.arc(x,y,.058,0,2*pi); g.stroke()
            line(c,[pol(.38,a+1.2),pol(.56,a+1.35)],.022); line(c,[pol(.38,a-.02),pol(.50,a)],.07)
    elif name=='SLIDE':      # running water
        for j,R in enumerate((.418,.462,.508,.556,.604,.650)): line(c,[pol(R+.017*math.sin(5*a+j*.9)+.006*math.sin(11*a+j),a) for a in np.linspace(0,2*pi,260)],.021)
        for i in range(5): a=i*2*pi/5+.4; line(c,[pol(.38+(.29)*t,a+.55*t) for t in np.linspace(0,1,16)],.030); disc(g,*pol(.53,a+.32),.020)
        line(g,[pol(.556+.017*math.sin(5*a+2.7)+.006*math.sin(11*a+3),a) for a in np.linspace(0,2*pi,260)],.009)
    elif name=='ROOM':      # pines
        for i in range(8):
            a=i*2*pi/8; x,y=pol(.44 if i%2 else .465,a)
            for o in np.linspace(-1.12,1.12,17): l=.215*(1-.22*abs(o)); line(c,[(x,y),(x+l*math.cos(a+o),y+l*math.sin(a+o))],.016)
            disc(c,x,y,.034); disc(g,x,y,.016); line(c,[pol(.37,a),(x,y)],.042); [line(g,[(x+.05*math.cos(a+o),y+.05*math.sin(a+o)),(x+.17*math.cos(a+o),y+.17*math.sin(a+o))],.007) for o in (-.7,-.28,.28,.7)]
    elif name=='SIZE':      # the mountain, the moon, and mist between them
        f=lambda R:[(-R*1.0,.0),(R*1.0,0)]; c.save(); c.arc(0,0,.665,0,2*pi); c.clip(); c.move_to(-.70,.62); c.curve_to(-.40,.56,-.22,.42,-.13,.18); c.line_to(.13,.18); c.curve_to(.22,.42,.40,.56,.70,.62); c.line_to(.70,.72); c.line_to(-.70,.72); c.close_path(); c.fill()
        for y,x0,x1 in ((.30,-.68,-.30),(.36,.34,.68),(.215,-.70,-.36),(.20,.38,.70),(.10,-.70,-.40),(.09,.42,.70),(-.02,-.7,-.38),(-.05,.38,.7),(-.16,-.7,-.42),(-.20,.36,.7),(-.32,-.60,-.26)): line(c,[(x0,y),(x1,y)],.030)
        disc(c,.0,-.525,.142); c.restore(); g.set_line_width(.013); g.new_path(); g.arc(0,-.525,.112,0,2*pi); g.stroke(); line(g,[(-.335,.47),(-.24,.42),(-.17,.475),(-.10,.42),(0,.485),(.10,.42),(.17,.475),(.24,.42),(.335,.47)],.012); line(c,[(-.42,-.40),(-.25,-.30)],.03); line(c,[(.42,-.40),(.25,-.30)],.03)
    elif name=='VOLUME':      # thunder: the meander, and the nails of a drum
        for i in range(10):
            a=i*2*pi/10; w=.245; t=lambda u,v:pol(.41+v*.24,a+(u-.5)*w*1.95); q=[t(0,0),t(1,0),t(1,1),t(.0,1),t(.0,.34),t(.66,.34),t(.66,.68),t(.33,.68)]; line(c,q,.031); disc(g,*pol(.632,a+pi/10),.0); 
            disc(c,*pol(.525,a+pi/10),.026); disc(g,*pol(.525,a+pi/10),.014)
            line(c,[pol(.375,a),t(.5,0)],.05); line(c,[pol(.665,a),t(.5,1)],.05)
    m,au=I.get(),A.get(); y,x=np.mgrid[0:n,0:n]; R=np.hypot(x-n/2+.5,y-n/2+.5)/k
    return m,au,R,k
GUARDS=('EDGE','AIR','BAMBOO','WARM','LIFE','SNEEZE','VIB','RATE','SLIDE','ROOM','SIZE','VOLUME')
if __name__=='__main__':
    import time; from PIL import Image; t=time.time(); g,u,s,r=table(); im=np.stack([g*(.95-.15*s)+r*.0,g*(.70+.12*s)*(1-r),g*(.30+.5*s)*(1-r)],-1); Image.fromarray((np.clip(im,0,1)*255).astype('u1')).resize((1500,960),Image.LANCZOS).save('/tmp/table.png'); f,a=moon(); Image.fromarray((np.clip(f*.72,0,1)*255).astype('u1')).save('/tmp/moon.png')
    q=[]
    for n in GUARDS: m,au,R,k=guard(n,380); m=np.maximum(m*(R<G['rim']+.01),((R>G['rim'])&(R<G['R']))|((R>G['hole'])&(R<G['inn']))); q.append(np.stack([m*.45+au*.5,m*.45+au*.3,m*.45],-1))
    Image.fromarray((np.clip(np.vstack([np.hstack(q[:6]),np.hstack(q[6:])]),0,1)*255).astype('u1')).save('/tmp/guards.png'); print(round(time.time()-t),'s')
