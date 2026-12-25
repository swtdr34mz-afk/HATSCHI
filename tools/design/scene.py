"""The panel: a shakuhachi on black lacquer painted with gold, at night under a full moon; a branch of blossoms; the knobs sit in twelve sword guards of iron.
   python3 scene.py OUTDIR PERCENT SAMPLES WHAT [x y w h [suffix]]      WHAT: look = all of it; the parts for the plugin: panel (no pointers, no loose petals, nothing lit), lit (the same with every guard and every finger hole alight),
   turnJ (panel with the caps, turned by J twenty-fourths of 72 degrees: the crest comes round five times), pointer (alone, 37 places of its way), petals (alone: six petals, each in 16 places of its tumbling)
   1 unit = 100 panel units, camera high above, tilted a little (as in WUESTENWIND and TRAUERKLOSS)"""
import sys,os,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, common as C, painted as P; from common import *
from mathutils import Matrix
from scipy import ndimage as nd
out,pct,spp,what=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; os.makedirs(out,exist_ok=True); mode=re.sub(r'\d','',what); LOOK=what=='look'; J_=int(re.sub(r'\D','',what) or 0)
s=C.reset(8); s.view_settings.view_transform='Raw'; s.view_settings.look='None'; TILT=math.radians(13); DIST=34.; fine=pct>70; pi=math.pi
def U(px,py,z=0.):      # the place in the world, at height z, that the camera sees at this point of the panel
    a,b=(px-750)/(100*DIST),(480-py)/(100*DIST); ct,st_=math.cos(TILT),math.sin(TILT); d=(a,st_+b*ct,-ct+b*st_); t=(z-ct*DIST)/d[2]; return a*t,-st_*DIST+d[1]*t
st=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# ---------------------------------------------------------------- places, also read by draft.py
KX=[106+166*i for i in range(6)]; KY=(536,772); VAL=[.55,.50,.42,.35,.55,.45,.62,.40,.0,.30,.62,.80]; SW=(714,814,966,1060)
if not LOOK: VAL=[1. if mode=='lit' else 0.]*12
HOLES=(178,334,490,722); FY=226; SEAL=(1096,820)
# ---------------------------------------------------------------- materials with short names
class M:
    def __init__(m,name): m.m=bpy.data.materials.new(name); m.m.use_nodes=True; m.nt=m.m.node_tree; m.b=m.nt.nodes['Principled BSDF']
    def n(m,k,**v):
        q=m.nt.nodes.new('ShaderNode'+k)
        for a,x in v.items(): setattr(q,a,x)
        return q
    def L(m,a,b): m.nt.links.new(a,b)
    def put(m,sock,v): (m.L(v,sock) if hasattr(v,'node') else setattr(sock,'default_value',(*v,1) if isinstance(v,tuple) and len(v)==3 and sock.type=='RGBA' else v))
    def set(m,**v):
        for a,x in v.items(): m.put(m.b.inputs[a.replace('_',' ')],x)
        return m
    def at(m,name,col=False): q=m.n('Attribute'); q.attribute_name=name; return q.outputs['Color' if col else 'Fac']
    def op(m,o,a,b=0.): q=m.n('Math',operation=o); m.put(q.inputs[0],a); m.put(q.inputs[1],b); return q.outputs[0]
    def rng(m,v,a,b,c=0.,d=1.): q=m.n('MapRange'); m.put(q.inputs[0],v); [m.put(q.inputs[i+1],x) for i,x in enumerate((a,b,c,d))]; return q.outputs[0]
    def mix(m,f,a,b,mode='MIX'): q=m.n('Mix',data_type='RGBA',blend_type=mode); m.put(q.inputs[0],f); m.put(q.inputs[6],a); m.put(q.inputs[7],b); return q.outputs[2]
    def noise(m,scale,stretch=(1,1,1),det=6,ro=.6,dist=0.,vec=None):
        mp=m.n('Mapping'); mp.inputs['Scale'].default_value=stretch; m.L(vec or m.n('TexCoord').outputs['Object'],mp.inputs[0]); q=m.n('TexNoise'); q.inputs['Scale'].default_value=scale; q.inputs['Detail'].default_value=det; q.inputs['Roughness'].default_value=ro; q.inputs['Distortion'].default_value=dist; m.L(mp.outputs[0],q.inputs['Vector']); return q.outputs['Fac']
    def bump(m,h,k=.3,d=.02,normal=None): q=m.n('Bump'); q.inputs['Strength'].default_value=k; q.inputs['Distance'].default_value=d; m.L(h,q.inputs['Height']); (m.L(normal,q.inputs['Normal']) if normal else None); return q.outputs[0]
    def ramp(m,f,cols): q=m.n('ValToRGB'); e=q.color_ramp.elements; e[0].position,e[0].color=cols[0][0],(*cols[0][1],1); e[1].position,e[1].color=cols[-1][0],(*cols[-1][1],1); [setattr(e.new(p),'color',(*c,1)) for p,c in cols[1:-1]]; m.L(f,q.inputs[0]); return q.outputs[0]
    def image(m,A,uv=('cu','cv'),inter='Linear',data=True):
        h,w=A.shape[:2]; im=bpy.data.images.new('i',w,h,float_buffer=False,is_data=data); B=np.ones((h,w,4),'f4'); B[...,:A.shape[2]]=A; im.pixels.foreach_set(B[::-1].ravel()); im.pack(); t=m.n('TexImage',image=im,extension='EXTEND',interpolation=inter); v=m.n('CombineXYZ'); m.L(m.at(uv[0]),v.inputs[0]); m.L(m.at(uv[1]),v.inputs[1]); m.L(v.outputs[0],t.inputs[0]); sp=m.n('SeparateColor'); m.L(t.outputs[0],sp.inputs[0]); return t.outputs[0],sp.outputs
GOLD=(1.,.64,.23); DEEP=(.17,.060,.013); SILVER=(.80,.80,.79); RED=(.34,.012,.006); INK=(.0045,.0030,.0034)
def attr(me,name,v): a=me.attributes.new(name,'FLOAT','POINT'); a.data.foreach_set('value',np.asarray(v,'f4').ravel())
def grid(V,m,name,wrap=False,smooth=True,keep=None,par=None,**at):      # V: rows x columns x 3
    ny,nx=V.shape[:2]; me=bpy.data.meshes.new(name); c=np.arange(nx if wrap else nx-1); i=(np.arange(ny-1)[:,None]*nx+c).ravel(); j=(np.arange(ny-1)[:,None]*nx+(c+1)%nx).ravel(); q=np.stack([i,j,j+nx,i+nx],1)
    if keep is not None: q=q[keep.ravel()[q].all(1)]
    me.vertices.add(ny*nx); me.vertices.foreach_set('co',V.reshape(-1).astype('f4')); me.loops.add(q.size); me.loops.foreach_set('vertex_index',q.ravel().astype('i4')); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype='i4')); me.update(); me.polygons.foreach_set('use_smooth',np.full(len(q),smooth)); me.materials.append(m.m if isinstance(m,M) else m)
    for k,v in at.items(): attr(me,k,v)
    return put(me,name,par)
def put(me,name,par=None,loc=(0,0,0),rot=(0,0,0),scale=1.): o=bpy.data.objects.new(name,me); s.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.scale=(scale,)*3; o.parent=par; return o
# ---------------------------------------------------------------- the lacquer
def lacquer():
    g,up,sil,red=P.table(); m=M('urushi'); col,ch=m.image(np.stack([g,up,sil,red],-1)[...,:3].copy()); G_,UP,SI=ch[0],ch[1],ch[2]; _,ch2=m.image(red[::3,::3,None].repeat(3,-1)); r=np.random.default_rng(4); W_,H_=3000,1920; sc,du=np.zeros((H_,W_),'f4'),np.zeros((H_,W_),'f4')
    import cv2
    for i in range(330): x,y=r.uniform(0,W_),r.uniform(0,H_); L_=r.uniform(14,60)*(1+7*r.random()**7); a=r.normal(.2,.8); b=r.normal()*.25; pts=np.array([[x+t*L_*math.cos(a+b*t),y+t*L_*math.sin(a+b*t)] for t in np.linspace(0,1,9)]); cv2.polylines(sc,[np.round(pts*8).astype(int)],False,float(r.uniform(.1,1)**2),1,cv2.LINE_AA,3)
    for i in range(1500): cv2.circle(du,(int(r.uniform(0,W_)*8),int(r.uniform(0,H_)*8)),int(8*r.uniform(.4,1.2)),float(r.uniform(.2,1)),-1,cv2.LINE_AA,3)
    _,us=m.image(np.stack([sc,du,du],-1)); no=m.noise(3.2,det=5); fine_=m.noise(150.,det=2)
    gold=m.mix(SI,m.mix(m.rng(no,.3,.7),(1.,.60,.20),(1.,.70,.30)),SILVER); base=m.mix(us[1],m.mix(us[0],INK,(.05,.045,.045)),(.13,.12,.115)); base=m.mix(G_,base,gold); base=m.mix(ch2[0],base,(.42,.012,.008))
    h=m.op('ADD',m.op('MULTIPLY',UP,1.),m.op('MULTIPLY',m.op('MULTIPLY',fine_,G_),.10)); n=m.bump(h,.75,.030); cn=m.bump(m.op('ADD',m.op('MULTIPLY',m.noise(1.1,det=2),.30),m.op('ADD',m.op('MULTIPLY',us[0],-.05),m.op('MULTIPLY',UP,.35))),.22,.03)
    m.set(Base_Color=base,Metallic=m.op('MULTIPLY',m.op('MULTIPLY',G_,m.op('SUBTRACT',1.,m.op('MULTIPLY',SI,.80))),m.op('SUBTRACT',1.,ch2[0])),Roughness=m.mix(G_,m.ramp(no,[(.3,(.10,)*3),(.7,(.17,)*3)]),m.ramp(no,[(.3,(.26,)*3),(.7,(.40,)*3)])),Normal=n,Coat_Weight=.55,Coat_Roughness=m.rng(m.noise(1.7,det=7,ro=.66),.35,.68,.035,.15),Coat_Normal=cn,Specular_IOR_Level=.55)
    px,py=np.meshgrid(np.linspace(-120,1620,175),np.linspace(-120,1080,121)); q=np.vectorize(lambda a,b:U(a,b))(px,py); return grid(np.stack([q[0],q[1],np.zeros_like(px)],-1),m,'table',cu=px/1500,cv=1-py/960)
lacquer()
# ---------------------------------------------------------------- the moon: a shallow dome of leaf, lit from within
def moon():
    f,a=P.moon(1100 if fine else 700); m=M('moon'); col,ch=m.image(np.clip(f/1.6,0,1)[...,None].repeat(3,-1)); c=m.ramp(ch[0],[(.14,(.10,.050,.020)),(.34,(.40,.225,.095)),(.52,(.80,.55,.27)),(.68,(1.,.80,.47)),(.95,(1.,.95,.76))]); m.set(Base_Color=c,Roughness=.55,Emission_Color=c,Emission_Strength=.50,Coat_Weight=.12,Coat_Roughness=.2); r=np.linspace(0.001,1,70); t=np.linspace(0,2*pi,200,endpoint=False); R,T=np.meshgrid(r,t,indexing='ij'); cx,cy=U(P.DX,P.DY); k=P.MR/100
    V=np.stack([cx+k*R*np.cos(T),cy+k*R*np.sin(T)/math.cos(TILT)*.985,.16*np.sqrt(np.clip(1-R**2,0,1))-.004],-1); grid(V,m,'moon',True,cu=.5+R*np.cos(T)/2.04,cv=.5+R*np.sin(T)/2.04); return cx,cy
cx,cy=moon()
# ---------------------------------------------------------------- bamboo
def bamboo():
    m=M('bamboo'); v=m.n('CombineXYZ'); m.L(m.at('gx'),v.inputs[0]); m.L(m.at('gy'),v.inputs[1]); v=v.outputs[0]; f=m.noise(15,(.05,1,1),9,.72,.1,v); hair=m.noise(80,(.022,1,1),6,.75,0,v); blot=m.noise(1.5,(.55,1,1),7,.62,.3,v); spot=m.noise(7.5,(.55,1,1),5,.6,.6,v); wave=m.noise(.7,(.6,1,1),3,.5,0,v)
    c=m.ramp(m.op('ADD',m.op('MULTIPLY',f,.42),m.op('MULTIPLY',blot,.58)),[(.30,(.115,.034,.008)),(.43,(.33,.130,.028)),(.55,(.56,.265,.066)),(.72,(.76,.46,.150))]); c=m.mix(m.rng(hair,.40,.66,0,.55),c,(.42,.24,.12),'MULTIPLY'); c=m.mix(m.op('MULTIPLY',m.rng(spot,.585,.66),.82),c,(.070,.020,.006)); c=m.mix(m.op('MULTIPLY',m.rng(m.noise(30,(.5,1,1),3,.5,0,v),.66,.72),.6),c,(.05,.015,.005)); c=m.mix(m.at('dark'),c,(.030,.0085,.003)); c=m.mix(m.at('pale'),c,(.62,.40,.19))
    h=m.op('ADD',m.op('MULTIPLY',f,.5),m.op('MULTIPLY',hair,.35)); m.set(Base_Color=c,Roughness=m.op('ADD',m.rng(f,.3,.7,.24,.42),m.op('MULTIPLY',m.at('pale'),.45)),Normal=m.bump(h,.32,.022),Coat_Weight=m.op('SUBTRACT',.8,m.op('MULTIPLY',m.at('scar'),.8)),Coat_Roughness=m.rng(blot,.3,.7,.06,.19),Coat_Normal=m.bump(m.op('ADD',m.op('MULTIPLY',f,.5),wave),.12,.03)); return m
BAM=bamboo(); PITCH=math.radians(12.); PIV=-7.9; R0=.80; ZB=.80
YR=U(0,FY+10,1.45)[1]; F=bpy.data.objects.new('flute',None); s.collection.objects.link(F); F.location=(PIV,YR,ZB); F.rotation_euler=(0,-PITCH,math.radians(-.6)); cp,sp_=math.cos(PITCH),math.sin(PITCH)
def fx(px,h=R0):      # the place along the flute that is seen at this px
    x=0.
    for _ in range(12): z=ZB+x*sp_+h*cp; x+=((U(px,FY,z)[0]-PIV)+h*sp_-x*cp)/cp
    return x
NODES=[fx(104),fx(636),fx(806),fx(846),fx(880),fx(908)]; END=fx(934); NW=[1,1,.85,.62,.55,.5]
def radius(x):
    r=R0*(1.-.035*np.sin(pi*np.clip((x-NODES[0])/(NODES[1]-NODES[0]),0,1))-.03*np.sin(pi*np.clip((x-NODES[1])/(NODES[2]-NODES[1]),0,1))); r=r+.275*st(NODES[2]-.55,END+.05,x)**1.25; d=np.zeros_like(x)
    for n,w in zip(NODES,NW): ro=w<.9; k_=1.7 if ro else 1.; r=r+w*(.060*np.exp(-((x-n+.030)/(.058*k_))**2)+.030*np.exp(-((x-n-.075)/(.045*k_))**2)-(0. if ro else .034)*np.exp(-((x-n-.022)/.016)**2)); d=np.maximum(d,w*((.55 if ro else .90)*np.exp(-((x-n-.022)/.013)**2)+.35*np.exp(-np.abs(x-n)/.10)))
    return r,np.clip(d,0,1)
HR=.262; hx=[fx(p) for p in HOLES]
def flute():
    nx,na=(2600,620) if fine else (1100,280); X=np.linspace(fx(-60),END,nx); A=np.linspace(0,2*pi,na,endpoint=False); XX,AA=np.meshgrid(X,A); r=np.random.default_rng(6); R,D=radius(XX); oval=1+.012*np.cos(2*AA+.6)+.006*np.sin(3*AA+XX*.4); R=R*oval+.006*np.sin(XX*2.1+np.cos(AA)*2)
    pale=np.zeros_like(R); scar=np.zeros_like(R)
    for q,n in enumerate(NODES[2:]):      # where the roots were cut
        k=21+q
        for i in range(k):
            a=(i+.5*(q%2)+r.uniform(-.42,.42))*2*pi/k; b=n+r.uniform(-.075,.105); w=r.choice([.018,.026,.036,.046,.060])*r.uniform(.9,1.1); d=np.hypot(XX-b,(((AA-a+pi)%(2*pi))-pi)*R)/w; scar=np.maximum(scar,st(1.35,1.1,d)); pale=np.maximum(pale,(st(.88,.66,d))*(.45+.50*(.5+.5*np.cos(d*21)))*r.uniform(.35,.8)); D=np.maximum(D*(1-.9*(d<.95)),.78*np.exp(-((d-1.06)/.20)**2)); D=np.maximum(D,.9*np.exp(-(d/.42)**2)*r.uniform(.3,1))
    Y,Z=-R*np.sin(AA),R*np.cos(AA); lean=math.radians(5); Yh=Y; d=np.min([np.hypot(XX-h,Y+R0*math.sin(lean)) for h in hx],0); d=np.where(Z>0,d,9); e=d-HR; Z=Z-.050*np.exp(-np.clip(e,0,9)/.050)*(d<2); D=np.maximum(D,.85*np.exp(-np.clip(e,0,9)/.030)); D=np.maximum(D,.25*np.exp(-np.clip(e,0,9)/.16))
    # the bell: rim, cut face, the red bore
    o=grid(np.stack([XX,Y,Z],-1).transpose(1,0,2),BAM,'tube',True,keep=(d>=HR-.004).T,par=F,gx=(XX+20).T,gy=(AA*R0).T,dark=D.T,pale=pale.T,scar=scar.T)
    Re=R[:,-1]; t=A; face=[]; at_=[]
    for k,(q,dx,dk,pl) in enumerate(((1.,0.,.3,0),(.985,.030,.2,.3),(.95,.052,.0,.7),(.80,.060,.0,.9),(.66,.058,.05,.8),(.60,.045,.25,.6),(.585,.01,.9,.0))): rr=Re*q if q>.7 else R0*(q/.66)*.80; face.append(np.stack([np.full_like(t,END+dx),-rr*np.sin(t),rr*np.cos(t)],-1)); at_.append((dk,pl))
    fa=np.array(face); g_=np.arange(len(fa))[:,None]*.06+np.zeros_like(t); grid(fa,BAM,'face',True,par=F,gx=(np.sin(t)*2+40)[None]+g_*0,gy=np.cos(t)[None]*2+g_*4,scar=0*g_,dark=np.array([a for a,_ in at_])[:,None]+0*g_,pale=np.array([b for _,b in at_])[:,None]+0*g_)
    red=M('bore'); red.set(Base_Color=red.mix(red.noise(4),(.30,.012,.006),(.50,.030,.012)),Roughness=.22,Coat_Weight=.8,Coat_Roughness=.06); rr=R0*.71; grid(np.array([np.stack([np.full_like(t,END+.03-u),-rr*np.sin(t)*(1-.05*u),rr*np.cos(t)*(1-.05*u)],-1) for u in (0,.05,.3,.8,1.6,3.)[:5 if mode=='lit' else 6]]),red,'bore',True,par=F); wm=red
    if mode=='lit': wm=M('wells'); wm.set(Base_Color=(.40,.02,.008),Roughness=.25,Coat_Weight=.8,Coat_Roughness=.06,Emission_Color=(1.,.095,.014)); wm.set(Emission_Strength=wm.op('MULTIPLY',wm.at('gl'),.8))      # the light sits deep in the pipe
    for h in hx:
        n=120; a=np.linspace(0,2*pi,n,endpoint=False); y0=-R0*math.sin(lean); rows=[]
        for q,dz in ((1.012,.010),(.985,-.02),(.965,-.06),(.955,-.26),(.95,-.34),(.62,-.35),(.02,-.36)): y=y0+HR*q*np.sin(a); z=np.sqrt(np.clip(R0**2-y**2,0,9))-.050+dz if q>.1 else np.full_like(y,R0-.40); z=np.where(dz<-.2,R0+dz-.03,z); rows.append(np.stack([h+HR*q*np.cos(a),y,z],-1))
        grid(np.array(rows),wm,'well',True,par=F,gl=np.outer((.02,.05,.10,.42,.60,.95,1.),np.ones(n))*(1+.25*np.sin(a))[None])
flute()
def binding(x0,x1,w=.036):      # silk, wound around the pipe
    m=M('silk'); tw=m.op('FRACT',m.op('ADD',m.op('MULTIPLY',m.at('ga'),46.),m.op('MULTIPLY',m.at('gb'),1.))); m.set(Base_Color=m.mix(m.op('ABSOLUTE',m.op('SUBTRACT',tw,.5)),(.40,.010,.008),(.090,.003,.003)),Roughness=.42,Sheen_Weight=.6,Normal=m.bump(m.op('SINE',m.op('MULTIPLY',tw,6.283)),.5,.012)); n=int((x1-x0)/(w*1.92)); r=np.random.default_rng(3)
    for i in range(n):
        xx=x0+(i+.5)*(x1-x0)/n; rr=float(radius(np.array([xx]))[0][0])+w*.75; a=np.linspace(0,2*pi,220,endpoint=False); b=np.linspace(0,2*pi,12,endpoint=False); AA,B=np.meshgrid(a,b); w_=w*r.uniform(.96,1.04); q=rr+w_*np.cos(B); V=np.stack([xx+w_*np.sin(B)+r.normal(0,.0015)+.002*np.sin(AA*2+i),-q*np.sin(AA),q*np.cos(AA)],-1); V=np.concatenate([V,V[:1]]); grid(V,m,'silk',True,par=F,ga=np.concatenate([AA,AA[:1]])/(2*pi)*3,gb=np.concatenate([B,B[:1]*0+2*pi])/(2*pi)*1.)
binding(fx(16),fx(82))
# ---------------------------------------------------------------- the sword guards, and the knobs where the blades went
IRON=M('iron'); a_=IRON.at('gd'); lo=IRON.at('lo'); IRON.set(Base_Color=IRON.mix(lo,IRON.mix(a_,IRON.ramp(IRON.noise(5.5,det=8,ro=.7),[(.30,(.17,.14,.125)),(.55,(.33,.285,.26)),(.75,(.46,.35,.27))]),IRON.mix(IRON.at('cav'),GOLD,DEEP)),(.0015,.001,.001)),Metallic=IRON.rng(lo,0,1,1.,0.),Roughness=IRON.mix(a_,IRON.ramp(IRON.noise(9,det=8,ro=.7),[(.3,(.36,)*3),(.7,(.58,)*3)]),(.22,.22,.22)),Normal=IRON.bump(IRON.op('ADD',IRON.noise(26,det=5,ro=.65),IRON.op('MULTIPLY',IRON.noise(8,det=2),1.2)),.30,.012),Specular_IOR_Level=.5,Emission_Color=(1.,.105,.018),Emission_Strength=IRON.op('MULTIPLY',IRON.at('lit'),IRON.rng(IRON.noise(7,det=3),.3,.7,2.5,5.0)))
def tsuba(k,px,py):
    n=560 if fine else 300; m,au,R,kk=P.guard(P.GUARDS[k],n); g=P.G; rim=(R>g['rim'])&(R<g['R']); inn=(R>g['hole'])&(R<g['inn']); full=np.clip(np.maximum(m*((R>g['hole'])&(R<g['rim']+.02)),np.maximum(rim,inn)),0,1); d=nd.distance_transform_edt(full>.5)/kk; e=np.clip(d/.018,0,1); h=.105*np.sqrt(np.clip(1-(1-e)**2,0,1)); r=np.random.default_rng(k+60)
    q=np.clip(1-((R-(g['rim']+g['R'])/2)/((g['R']-g['rim'])/2))**2,0,1); h=np.where(R>g['rim'],np.where(R<g['R'],.095+.055*np.sqrt(q),0),h); q=np.clip(1-((R-(g['hole']+g['inn'])/2)/((g['inn']-g['hole'])/2))**2,0,1); h=np.where(inn,.10+.030*np.sqrt(q),h); body=(R>g['inn'])&(R<g['rim']); dome=.030*np.sin(pi*np.clip((R-g['inn'])/(g['rim']-g['inn']),0,1)); h=h+np.where(body&(full>.5),dome*e,0)
    gd=np.where(full>.5,np.clip(au*1.2,0,1),0); gd=np.maximum(gd,(np.abs(R-(g['inn']-.012))<.0095)*1.); h=h+.012*nd.gaussian_filter(gd,1.); h=h+.004*P.field(h.shape,n/14,n/14,k+5,3)*(full>.5); h=nd.gaussian_filter(h,.8 if fine else .6); sm=nd.gaussian_filter(h,n/60); cav=np.clip((sm-h)*22,0,1); lo_=np.clip(1-h/.030,0,1); y,x=np.mgrid[0:n,0:n]; X=(x-n/2+.5)/kk; Y=-(y-n/2+.5)/kk; z=np.where(h<.012,-.0,h); lit=(lo_>.55)*st(.0,-.006,(np.degrees(np.arctan2(X,Y))+135)/270-VAL[k])*(np.abs(np.degrees(np.arctan2(X,Y)))<=135)*st(.735,.70,R)*(.62+.38*st(.66,.36,R))*(1 if VAL[k]>.004 else 0)
    ax,ay=U(px,py,.10); o=grid(np.stack([X,Y,z+.004],-1),IRON,'tsuba',keep=(R<g['R']+.006)&(R>g['hole']-.05),gd=gd,cav=cav,lo=lo_,lit=lit); o.location=(ax,ay,0); o.rotation_euler=(r.normal(0,.004),r.normal(0,.004),r.normal(0,.012)); return ax,ay
CAPM=M('cap'); STILL=bpy.data.objects.new('still',None); s.collection.objects.link(STILL); tc_=CAPM.n('TexCoord'); tc_.object=STILL; tv=tc_.outputs['Object']; gd,cv_=CAPM.at('gd'),CAPM.at('cav'); CAPM.set(Base_Color=CAPM.mix(gd,CAPM.mix(CAPM.rng(CAPM.noise(5,det=6,vec=tv),.5,.8,0,.35),INK,(.030,.012,.010)),CAPM.mix(cv_,GOLD,DEEP)),Metallic=gd,Roughness=CAPM.mix(gd,(.13,.13,.13),(.24,.24,.24)),Coat_Weight=.6,Coat_Roughness=CAPM.rng(CAPM.noise(3,det=7,ro=.7,vec=tv),.35,.7,.03,.20))
CR=.312
def capmesh():      # a dome of black lacquer; on it, in gold, the crest of the blossom; it comes round five times
    N,Mr=(1200,200) if fine else (500,90); t=np.arange(N)/N*2*pi; r=np.linspace(.003,1,Mr); R,T=np.meshgrid(r,t,indexing='ij'); per=lambda n,o=0:(((T+o)*n/(2*pi)+.5)%1-.5)*2; g=np.zeros_like(R); h=np.zeros_like(R); a=per(5); u=(R-.10)/.50; w=np.clip(np.sin(pi*np.clip(u,0,1)**.62*.86+.10),0,1)*.96; notch=(R>.60-.10*(1-np.abs(a)*4))&(np.abs(a)<.25); e=np.where((u>0)&(u<1)&~notch,1-(a/np.maximum(w,.05))**2,0); pet=(e>0); line=pet&(e<.30); vein=pet&(np.abs(per(25))<.16)&(R>.22)&(R<.44); g=np.where(line|vein,1.,g); h=np.where(pet,.018*np.sqrt(np.clip(e,0,1)),h); h=np.where(line,h+.012,h); dot=np.hypot(R-.47,per(25)*pi/25*.47)<.020; g=np.where(dot&pet,1,g); c=R<.085; g=np.where(c,1,g); h=np.where(c,.034*np.sqrt(np.clip(1-(R/.085)**2,0,1)),h); q=np.clip(1-((R-.90)/.035)**2,0,1); g=np.where(q>0,1,g); h=np.where(q>0,.020*np.sqrt(q),h)
    s_=(.8,.8) if fine else .5; h=nd.gaussian_filter(h,s_,mode=('nearest','wrap')); g=nd.gaussian_filter(g,.6,mode=('nearest','wrap')); cav=np.clip((nd.gaussian_filter(h,(3,5),mode=('nearest','wrap'))-h)*110,0,.9); Z=.235+.075*(1-R**2.4)+h*.8; V=np.stack([R*CR*np.cos(T),R*CR*np.sin(T),Z],-1); sk=[np.stack([CR*q*np.cos(t),CR*q*np.sin(t),np.full(N,z)],-1) for q,z in ((1.02,.222),(1.03,.20),(1.03,.02),(1.03,-.1))]; f=lambda A,x:np.concatenate([A,np.full((4,N),x)]); o=grid(np.concatenate([V,np.array(sk)]),CAPM,'cap',True,gd=f(g,0.),cav=f(cav,0.)); me=o.data; bpy.data.objects.remove(o); return me
CAP=capmesh(); PT=M('coral'); PT.set(Base_Color=(.62,.020,.008),Roughness=.16,Coat_Weight=1.,Coat_Roughness=.03,Emission_Color=(1.,.05,.015),Emission_Strength=1.4); GM=M('gold'); GM.set(Base_Color=GOLD,Metallic=1.,Roughness=GM.rng(GM.noise(12),.3,.7,.16,.32))
def bead(w,l,h,m,n=28):      # a drop, laid along y
    a=np.linspace(0,2*pi,n,endpoint=False); b=np.linspace(0,pi/2,9); rows=[np.stack([w*math.cos(q)*np.sin(a),l*math.cos(q)*np.cos(a),np.full(n,h*math.sin(q))],-1) for q in b]; o=grid(np.array(rows),m,'bead',True); me=o.data; bpy.data.objects.remove(o); return me
P1,P2=bead(.026,.088,.030,PT),bead(.040,.103,.018,GM)
for k in range(12):
    px,py=KX[k%6],KY[k//6]; ax,ay=tsuba(k,px,py); 
    o=put(CAP,'cap',loc=(ax,ay,0),rot=(0,0,math.radians(135-270*VAL[k]) if LOOK else -math.radians(3.*J_))); o.hide_render=mode=='pointer'
    if not LOOK and mode!='pointer': continue
    for me,z in ((P2,.262),(P1,.272)): q=put(me,'pt',o,(0,.212,z)); q.rotation_euler=(-.16,0,0)
# ---------------------------------------------------------------- small things: lamps, frame, seal
LAMP=M('lamp'); LAMP.set(Base_Color=(.42,.012,.006),Roughness=.10,Coat_Weight=1.,Coat_Roughness=.02)
def torus(R,r,m,loc): a=np.linspace(0,2*pi,56,endpoint=False); b=np.linspace(0,2*pi,13); A,B=np.meshgrid(a,b); o=grid(np.stack([(R+r*np.cos(B))*np.cos(A),(R+r*np.cos(B))*np.sin(A),r*np.sin(B)],-1),m,'ring',True); o.location=loc
for x in SW: a,b=U(x,36); q=put(bead(.075,.075,.055,LAMP),'lamp',loc=(a,b,.004)); torus(.088,.013,GM,(a,b,.006))
BL=M('glass'); BL.set(Base_Color=(.003,.002,.002),Roughness=.07,Coat_Weight=1.)
a,b=U(1172,55),U(1466,17); link(cube(b[0]-a[0]+.05,b[1]-a[1]+.05,.10,GM.m,.03),'bz',None,((a[0]+b[0])/2,(a[1]+b[1])/2,-.022)); link(cube(b[0]-a[0]-.004,b[1]-a[1]-.004,.10,BL.m,.028),'gl',None,((a[0]+b[0])/2,(a[1]+b[1])/2,-.014))
def seal():      # a seal of red lacquer: he who presses it sneezes. hakushon!
    from PIL import Image
    n=520 if fine else 280; w=.50; im=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'seal.png')).convert('L')
    A=np.asarray(im.resize((n,n),Image.LANCZOS)).astype('f4')/255; A=np.clip(A*(1.0+.10*P.field(A.shape,n/30,n/30,3,3)),0,1); y,x=np.mgrid[0:n,0:n]; X=(x-n/2+.5)/n*w*2; Y=-(y-n/2+.5)/n*w*2; q=np.maximum(np.abs(X),np.abs(Y))/w; c=.10; dx,dy=np.maximum(np.abs(X)-(w-c),0),np.maximum(np.abs(Y)-(w-c),0); out_=np.hypot(dx,dy)/c; edge=np.sqrt(np.clip(1-np.maximum(out_-.45,0)**2/.3025,0,1)); h=.20*np.where(out_<1,.35+.65*edge,0)-.030*A*(out_<.9)
    m=M('seal'); gd=m.at('gd'); cav=m.at('cav'); m.set(Base_Color=m.mix(gd,m.mix(cav,m.ramp(m.noise(4,det=7),[(.3,(.33,.010,.006)),(.7,(.56,.026,.012))]),(.05,.002,.002)),(1.,.80,.48)),Metallic=m.op('MULTIPLY',gd,.35),Roughness=m.mix(gd,(.20,.20,.20),(.30,.30,.30)),Coat_Weight=.8,Coat_Roughness=m.rng(m.noise(5,det=7,ro=.7),.35,.7,.04,.20),Normal=m.bump(m.noise(30,det=4),.10,.01))
    ax,ay=U(*SEAL,.18); cav=np.clip((nd.gaussian_filter(h,n/70)-h)*30,0,1)*(1-A); o=grid(np.stack([X,Y,h],-1),m,'seal',keep=out_<.995,gd=np.where(A>.5,1.,0.),cav=cav); o.location=(ax,ay,.0); o.rotation_euler=(0,0,math.radians(2.2))
seal()
# ---------------------------------------------------------------- the blossoms
def petal_mat():
    m=M('petal'); u,v,rn=m.at('pu'),m.at('pv'),m.n('ObjectInfo').outputs['Random']; vein=m.op('POWER',m.op('ABSOLUTE',m.op('SINE',m.op('MULTIPLY',v,24.))),9.); c=m.ramp(u,[(.0,(.55,.020,.075)),(.13,(.80,.17,.30)),(.36,(.91,.48,.60)),(.75,(.95,.70,.79)),(1.,(.90,.46,.60))]); c=m.mix(m.op('MULTIPLY',vein,m.rng(u,.1,.95,.42,.10)),c,(.80,.22,.32)); c=m.mix(m.op('MULTIPLY',rn,.42),c,(.97,.86,.91)); nt=m.nt
    m.set(Base_Color=c,Roughness=.46,Specular_IOR_Level=.35,Sheen_Weight=.15,Normal=m.bump(m.op('ADD',m.op('MULTIPLY',vein,.8),m.noise(18,det=3)),.22,.012)); t=m.n('BsdfTranslucent'); m.L(c,t.inputs['Color']); mx=m.n('MixShader'); mx.inputs[0].default_value=.40; m.L(m.b.outputs[0],mx.inputs[1]); m.L(t.outputs[0],mx.inputs[2]); m.L(mx.outputs[0],nt.nodes['Material Output'].inputs[0]); return m
PETM=petal_mat()
def petal(seed,cup=.5):
    r=np.random.default_rng(seed); nu,nv=(34,27) if fine else (22,17); u=1-np.cos(np.linspace(0,pi/2,nu)*.0+np.linspace(0,1,nu)*pi/2)**1.35; v=np.linspace(-1,1,nv); UU,VV=np.meshgrid(u,v,indexing='ij'); w=.485*np.clip(UU,0,1)**.62*np.sqrt(np.clip(1-UU**5.5,0,1))*(1.10-.10*UU)+.035*(1-UU)**2; q=UU**7; Y=UU-q*(.135*np.exp(-(VV/.20)**2)+.0*VV)+q*.03*np.cos(VV*9+seed); X=w*VV; a,b,c=r.uniform(.7,1.3),r.uniform(-1,1),r.uniform(0,6)
    Z=cup*(.95*(w*VV)**2*a+.20*UU**2-.13*UU**5)+.020*np.sin(VV*4+c)*UU**2+.014*np.sin(UU*10+VV*3+c)*UU+.035*b*VV*UU**2-.020*np.exp(-(VV/.10)**2)*UU*(1-UU)
    o=grid(np.stack([X,Y,Z],-1),PETM,'petal',pu=UU,pv=VV); me=o.data; bpy.data.objects.remove(o); return me
PETS=[petal(i,q) for i,q in enumerate((.55,.7,.4,.85,.5,.65))]
FIL=M('filament'); FIL.set(Base_Color=(.93,.62,.62),Roughness=.5,Subsurface_Weight=.2); ANT=M('anther'); ANT.set(Base_Color=(.85,.50,.07),Roughness=.6); CAL=M('calyx'); CAL.set(Base_Color=(.20,.022,.020),Roughness=.45); STEM=M('stem'); STEM.set(Base_Color=(.17,.10,.030),Roughness=.5)
def tube(pts,rad,m,name='t',n=10,par=None,**kw):
    p=np.asarray(pts,float); d=np.gradient(p,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); a=np.linspace(0,2*pi,n,endpoint=False); up=np.array([0,0,1.]) if abs(d[0][2])<.9 else np.array([1.,0,0]); rows=[]
    for q,t,r_ in zip(p,d,np.broadcast_to(rad,(len(p),))): x=np.cross(up,t); x/=np.linalg.norm(x); y=np.cross(t,x); up=y; rows.append(q+r_*(np.cos(a)[:,None]*x+np.sin(a)[:,None]*y))
    return grid(np.array(rows),m,name,True,par=par,**kw)
_ico=None
def ball(m,r):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r); me=bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free(); me.materials.append(m.m); [setattr(p,'use_smooth',True) for p in me.polygons]; return me
ANTH=ball(ANT,.030)
def blossom(loc,aim,R,open_=1.,seed=0,roll=0.):
    r=np.random.default_rng(seed+500); e=bpy.data.objects.new('fl',None); s.collection.objects.link(e); e.location=loc; e.scale=(R,)*3; e.rotation_mode='QUATERNION'; e.rotation_quaternion=Vector(aim).to_track_quat('Z','Y')@Matrix.Rotation(roll,4,'Z').to_quaternion()
    for i in range(5): q=put(PETS[r.integers(len(PETS))],'petal',e,(0,0,.012*i)); q.rotation_euler=Matrix.Rotation(i*2*pi/5+r.normal(0,.05),4,'Z').to_euler(); q.rotation_euler=(Matrix.Rotation(i*2*pi/5+r.normal(0,.05),4,'Z')@Matrix.Translation((0,.05,0))@Matrix.Rotation(math.radians(9+70*(1-open_)+r.normal(0,5)),4,'X')@Matrix.Rotation(r.normal(0,.07),4,'Y')).to_euler(); q.scale=(r.uniform(.94,1.07),)*3
    if open_>.45:
        for i in range(24): a=r.uniform(0,2*pi); l=r.uniform(.30,.56); t=np.linspace(0,1,7)[:,None]; sp=r.uniform(.25,.75); d=np.array([math.cos(a)*sp,math.sin(a)*sp,1.]); p=t*d*l/np.linalg.norm(d)+t**2*np.array([math.cos(a),math.sin(a),0])*.06; tube(p,.0085,FIL,par=e,n=6); put(ANTH,'an',e,tuple(p[-1]),(r.uniform(0,3),r.uniform(0,3),0))
        tube(np.linspace(0,1,6)[:,None]*np.array([.02,.01,.46]),.014,FIL,par=e,n=6)
    put(link(lathe([(.001,-.36),(.055,-.34),(.085,-.22),(.095,-.10),(.080,.0),(.15,.03),(.02,.05)],CAL.m,20),'cal',None).data,'calyx',e); return e
BARK=M('bark'); v=BARK.n('CombineXYZ'); BARK.L(BARK.at('gx'),v.inputs[0]); BARK.L(BARK.at('gy'),v.inputs[1]); v=v.outputs[0]; f=BARK.noise(7,(1.4,.5,1),9,.7,.4,v); len_=BARK.rng(BARK.noise(9,(2.6,.45,1),3,.5,0,v),.60,.68); BARK.set(Base_Color=BARK.mix(len_,BARK.ramp(f,[(.3,(.014,.0075,.0055)),(.55,(.058,.030,.021)),(.78,(.15,.085,.058))]),(.27,.16,.105)),Roughness=.62,Normal=BARK.bump(BARK.op('ADD',BARK.op('MULTIPLY',f,1.),BARK.op('MULTIPLY',len_,.45)),.8,.05))
def branch(P_,r0,r1,seed,bumps=()):      # P_: points (px, py, height)
    q=np.array([(*U(a,b,h),h) for a,b,h in P_]); t=np.linspace(0,len(q)-1,160); from scipy.interpolate import CubicSpline; p=CubicSpline(np.arange(len(q)),q)(t); r=np.random.default_rng(seed); rad=np.interp(t,(0,len(q)-1),(r0,r1))*(1+.06*np.sin(t*7+seed)+.05*np.sin(t*17)); 
    for b in bumps: rad=rad*(1+.42*np.exp(-((t-b)/.055)**2))
    n=36; L_=np.cumsum(np.r_[0,np.linalg.norm(np.diff(p,axis=0),axis=1)]); a=np.linspace(0,1,n,endpoint=False); o=tube(p,rad,BARK,'branch',n,gx=np.repeat(L_[:,None]+seed*7,n,1),gy=np.repeat(np.sin(a*2*pi)[None],160,0)*rad[:,None]*3); return lambda k:p[int(np.clip(k/(len(q)-1),0,1)*159)]
def stem(a,b,sag=.1): t=np.linspace(0,1,9)[:,None]; a,b=np.asarray(a),np.asarray(b); tube(a*(1-t)+b*t+np.array([0,0,1.])*sag*np.sin(pi*t),.021,STEM,n=8)
B1=branch([(1580,905,.55),(1450,826,.72),(1346,800,.80),(1262,742,.74),(1190,716,.60)],.125,.035,1,(1.,2.02,3.)); B2=branch([(1400,812,.76),(1376,742,.92),(1318,694,.98),(1296,652,.90)],.060,.024,2,(1.,)); B3=branch([(1500,858,.66),(1452,900,.50),(1386,930,.40)],.060,.026,3,(1.,))
FL=[((1444,706,1.45),(.10,.18,1),.56,1.,B2,.5),((1344,662,1.25),(-.28,.30,1),.52,1.,B2,2.2),((1392,800,1.50),(-.15,-.30,1),.60,1.,B1,1.6),((1252,690,1.10),(-.35,.25,1),.50,1.,B1,3.1),((1484,778,1.25),(.45,.1,1),.54,1.,B1,.8),((1302,848,1.05),(-.20,-.55,1),.50,1.,B1,2.3),((1444,902,1.0),(.0,-.35,1),.55,1.,B3,1.),((1348,936,.70),(-.3,-.35,1),.46,.92,B3,2.),((1190,762,.86),(-.55,-.25,.9),.42,.75,B1,3.8),((1420,610,1.12),(.35,.45,.8),.38,.62,B2,2.6),((1176,680,.86),(-.5,.5,.75),.36,.45,B1,4.)]
for i,((a,b,h),aim,R,op_,br,k) in enumerate(FL): x,y=U(a,b,h); v=Vector(aim).normalized(); blossom((x,y,h),aim,R,op_,i,i*1.3); stem(br(k),(x-v.x*.30*R,y-v.y*.30*R,h-v.z*.32*R),.04)
def bud(px,py,h,aim,R,br,k,seed): x,y=U(px,py,h); v=Vector(aim).normalized(); blossom((x,y,h),aim,R,.10,seed,seed); stem(br(k),(x-v.x*.3*R,y-v.y*.3*R,h-v.z*.3*R),.05)
for i,q in enumerate(((1306,598,1.0,(-.4,.9,.35),.27,B2,3.),(1146,722,.72,(-1,.1,.35),.26,B1,4.),(1228,800,.80,(-.5,-.8,.3),.28,B1,3.),(1500,700,1.15,(.5,.8,.4),.30,B1,1.))): bud(*q,40+i)
def lying():      # petals the wind took
    r=np.random.default_rng(77); done=[]; bad=lambda x,y:any(math.hypot(x-a,y-b)<92 for a in KX for b in KY) or 120<y<345 and x<985 or math.hypot(x-P.DX,y-P.DY)<215 or y<70 or math.hypot(x-SEAL[0],y-SEAL[1])<74 or x>1170 and y>600 or any(abs(x-a)<78 and abs(y-b+96)<24 for a in KX for b in KY)
    want=((60,392,.23),(300,404,.20),(455,96,.19),(888,100,.20),(1010,470,.24),(1038,646,.25),(1130,566,.24),(1448,520,.23),(1012,884,.24),(604,928,.22),(188,922,.21),(1184,914,.25),(1026,120,.19),(690,398,.20),(22,650,.24),(1462,120,.20),(356,654,.17),(858,926,.18))
    for i,(x,y,R) in enumerate(want): q=put(PETS[i%6],'petal',None); a,b=U(x,y); q.location=(a,b,.035); q.scale=(R,)*3; q.rotation_euler=(r.uniform(-.10,.22),r.uniform(-.25,.25),r.uniform(0,6.28))
    for x,h,R,rot in ((150,1.75,.20,(.5,.2,1.)),(790,2.02,.22,(.3,-.3,4.))): a,b=U(x,FY-24,h+.02); q=put(PETS[2],'petal',None,(a,b,h),rot,R)      # and two on the bamboo
if LOOK: lying()
# ---------------------------------------------------------------- light: the moon (white-gold, from its place on the panel and from the sky), a red lantern far to the left, a dim sky in the lacquer
def glow(name,loc,aim,sx,sy,col,e,camera=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); em=nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(*col,1); em.inputs[1].default_value=e; o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(em.outputs[0],o.inputs[0]); me=bpy.data.meshes.new(name); me.from_pydata([(-sx/2,-sy/2,0),(sx/2,-sy/2,0),(sx/2,sy/2,0),(-sx/2,sy/2,0)],[],[(3,2,1,0)]); me.materials.append(m); q=put(me,name,None,loc); q.rotation_euler=(Vector(aim)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); q.visible_camera=camera; return q
area((11.8,14.5,12.),(-.5,-.2,.4),3.,3.,2300,(1.,.90,.74)); area((cx,cy,2.6),(cx-9,cy-2.2,-.6),2.2,2.2,95,(1.,.76,.44),False)
area((-13.2,5.5,8.5),(-2.,0.,.4),4.5,4.5,560,(.46,.62,1.)); PG=bpy.data.collections.new('petals'); [PG.objects.link(o) for o in s.objects if o.type=='MESH' and o.name.split('.')[0]=='petal']
for at,to,p,col in (((8.5,3.,11.),(6.,-2.6,.6),330,(1.,.93,.92)),((2.,-9.,8.),(5.5,-2.6,.6),170,(1.,.80,.84))): l=area(at,to,3.,3.,p,col,False); l.light_linking.receiver_collection=PG
glow('lantern',(-10.6,-5.6,3.6),(0,0,.6),1.6,2.6,(1.,.16,.05),26.); glow('lantern2',(11.6,-6.4,3.2),(3,-2,.6),1.4,2.2,(1.,.24,.07),18.)
FG=bpy.data.collections.new('forged'); [FG.objects.link(o) for o in s.objects if o.type=='MESH' and o.name.split('.')[0] in ('tsuba','cap','pt','seal')]
for at,to,sx,sy,p,col in (((-5.,7.5,10.),(-2.5,-1.6,0.),15,4.2,1500,(1.,.88,.72)),((3.,-10.,7.),(-2.5,-1.6,0.),13,2.6,330,(1,.56,.34))): l=area(at,to,sx,sy,p,col); l.light_linking.receiver_collection=FG
sk=bpy.data.materials.new('sky'); sk.use_nodes=True; nt=sk.node_tree; nt.nodes.clear(); em=nt.nodes.new('ShaderNodeEmission'); tc=nt.nodes.new('ShaderNodeTexCoord'); gr=nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value=(.62,-.25,0); mp.inputs['Scale'].default_value=(.13,.20,1); no=nt.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=.22; no.inputs['Detail'].default_value=4; mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mv=nt.nodes.new('ShaderNodeMath'); mv.operation='MULTIPLY'; mv.inputs[1].default_value=2.6; o_=nt.nodes.new('ShaderNodeOutputMaterial'); L=nt.links.new; L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],gr.inputs[0]); L(tc.outputs['Object'],no.inputs['Vector']); L(gr.outputs['Fac'],mu.inputs[0]); L(no.outputs['Fac'],mu.inputs[1]); L(mu.outputs[0],mv.inputs[0]); em.inputs[0].default_value=(.42,.60,1.,1); L(mv.outputs[0],em.inputs[1]); L(em.outputs[0],o_.inputs[0])
me=bpy.data.meshes.new('sky'); me.from_pydata([(-16,-14,0),(16,-14,0),(16,14,0),(-16,14,0)],[],[(0,1,2,3)]); me.materials.append(sk); q=put(me,'sky',None,(0,7.5,17.)); q.visible_camera=False; q.visible_diffuse=False; q.visible_shadow=False
world((.020,.030,.055),.5)
# ---------------------------------------------------------------- camera
cam=bpy.data.cameras.new('c'); cam.sensor_width=36; cam.lens=36*DIST/15.; co=bpy.data.objects.new('c',cam); s.collection.objects.link(co); s.camera=co; co.location=(0,-math.sin(TILT)*DIST,math.cos(TILT)*DIST); co.rotation_euler=(TILT,0,0); cam.dof.use_dof=True; cam.dof.focus_distance=DIST-.7; cam.dof.aperture_fstop=2.4
r=s.render; r.resolution_x=1500; r.resolution_y=960; r.resolution_percentage=pct; s.cycles.max_bounces=7; s.cycles.glossy_bounces=4; s.cycles.diffuse_bounces=3; s.cycles.transmission_bounces=4; s.cycles.blur_glossy=.4; s.cycles.sample_clamp_indirect=6; s.cycles.use_adaptive_sampling=True; s.cycles.adaptive_threshold=.012; s.cycles.denoising_prefilter='ACCURATE'; s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'; suf=''
if len(sys.argv)>8: x,y,w,h=map(float,sys.argv[5:9]); r.use_border=True; r.use_crop_to_border=True; r.border_min_x=x/1500; r.border_max_x=(x+w)/1500; r.border_min_y=1-(y+h)/960; r.border_max_y=1-y/960; suf=sys.argv[9] if len(sys.argv)>9 else ''
r.image_settings.color_mode='RGBA'; r.image_settings.file_format='OPEN_EXR'; r.image_settings.color_depth='16'
only=lambda names: [setattr(o,'hide_render',True) for o in s.objects if o.type=='MESH' and o.name.split('.')[0] not in names+('lantern','lantern2','sky')]
if mode=='pointer':
    r.film_transparent=True; only(('pt',)); K0=[o for o in s.objects if o.name.split('.')[0]=='cap'][2]; [setattr(o,'hide_render',True) for o in s.objects if o.name.split('.')[0]=='pt' and o.parent is not K0]
    for q in range(37): K0.rotation_euler[2]=math.radians(135-7.5*q); go(out+'/pointer%d%s.exr'%(q,suf),spp)
    sys.exit()
if mode=='petals':
    r.film_transparent=True; only(()); cam.dof.use_dof=False
    for a in range(6):
        for b in range(16):
            x,y=U(45+90*b,45+90*a,.6); q=put(PETS[a],'petal',None,(x,y,.6),scale=.25); PG.objects.link(q); q.rotation_euler=(Matrix.Rotation(b*2*pi/16,4,'X')@Matrix.Rotation(.12*math.sin(a*2.1),4,'Y')@Matrix.Translation((0,-.52,0))).to_euler(); q.location=Vector((x,y,.6))+Matrix.Rotation(b*2*pi/16,3,'X')@Vector((0,-.13,0))
go(out+'/%s%s.exr'%(what,suf),spp)
