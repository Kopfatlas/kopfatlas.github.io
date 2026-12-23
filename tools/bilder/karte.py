# Landkarte mit Insel in Kopfform (Startseite, Teilen-Bild) und gefaltete Karte (Übersicht). Aufruf: python3 karte.py <Ausgabeordner>
import sys; from lib import *
from pathlib import Path
O=Path(sys.argv[1] if len(sys.argv)>1 else '../../assets/bilder'); s=2
KOPF=[(.27,.99),(.255,.86),(.17,.74),(.055,.58),(.03,.40),(.09,.20),(.26,.05),(.48,0),(.69,.045),(.83,.17),(.875,.30),(.868,.385),(.885,.45),(.985,.565),(.965,.60),(.89,.612),(.918,.655),(.922,.685),(.878,.705),(.908,.735),(.900,.768),(.866,.795),(.893,.845),(.868,.905),(.78,.925),(.665,.90),(.625,.93),(.63,1.0),(.45,1.03)]
def karte(W,H,kx,ky,kh,weg,ziel,seed=11,inseln=(),nah=34):
    w,h=W*s,H*s; Y,X=np.mgrid[0:h,0:w].astype(np.float32)/s; sk=lambda p:(kx+p[0]*kh*.92,ky+p[1]*kh)
    P=spline([sk(p) for p in KOPF+KOPF[:1]],14); m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.int32(P*s*16)],255,cv2.LINE_AA,4)
    for x,y,a,b in inseln:
        q=[(x+math.cos(t)*a*(1+.22*math.sin(3*t+x)),y+math.sin(t)*b*(1+.22*math.cos(2*t+y))) for t in np.linspace(0,6.283,60)]; cv2.fillPoly(m,[np.int32(np.array(q)*s*16)],255,cv2.LINE_AA,4)
    m=(blur(m.astype(np.float32),1.5)>127).astype(np.uint8); di=cv2.distanceTransform(m,cv2.DIST_L2,5)/s; da=cv2.distanceTransform(1-m,cv2.DIST_L2,5)/s; d=blur(di-da,1.2)
    n=noise(w,h,300,4,seed); n=(n-n.min())/(n.max()-n.min())
    d=d+(noise(w,h,26,3,seed+3)-.5)*7                                  # Küste leicht bewegt, Profil bleibt erkennbar
    z=np.where(d>0,.337+.26*(1-np.exp(-d/34))+(n-.46)*.62*ss(4,60,d),.337-.30*(1-np.exp(d/70))+(n-.5)*.05*ss(5,60,-d))
    # kleiner Bergsee (nicht größer: wirkt sonst wie ein Loch im Kopf)
    lx,ly=sk((.21,.47)); z=np.where(d>12,np.maximum(z,.385),z); vx,vy=(X-lx)*.85+(Y-ly)*.52,(Y-ly)*.85-(X-lx)*.52; r=np.hypot(vx/(kh*.072),vy/(kh*.030))+(noise(w,h,70,3,seed+5)-.5)*.9; z=np.where(d>0,z*ss(.75,1.5,r)+.20*(1-ss(.75,1.5,r)),z); z=blur(z.astype(np.float32),1.4)
    land,wal,hoch,meer,tief=map(hx,('#f7e9c6','#bfd89c','#eab78a','#a9dbe3','#62afc6'))
    t=ss(.40,.55,z)[...,None]; im=wal*(1-t)+land*t; t=ss(.60,.80,z)[...,None]; im=im*(1-t)+hoch*t
    sand=(1-ss(.337,.362,z))[...,None]; im=im*(1-sand)+hx('#fbeecb')*sand
    u=ss(.05,.33,z)[...,None]; sea=tief*(1-u)+meer*u; a=ss(.334,.340,z)[...,None]; im=sea*(1-a)+im*a
    b3=blur(z,3); gx=cv2.Sobel(b3,cv2.CV_32F,1,0); gy=cv2.Sobel(b3,cv2.CV_32F,0,1); im*=(1-np.clip((gx+gy)*11,-.12,.13))[...,None]
    gm=np.sqrt(gx*gx+gy*gy)/8+1e-6; st=.045; f=np.abs(((z/st)%1)-.5); ln=1-ss(0,1.3,(.5-f)*st/gm); L=(z>.337); col=np.where(L[...,None],hx('#9a6b35'),hx('#ffffff')); al=np.where(L,.34,.40)[...,None]; im=im*(1-ln[...,None]*al)+col*ln[...,None]*al
    e_=(1-ss(1.8,3.6,np.abs(z-.337)/gm))[...,None]; im=im*(1-e_)+hx('#2b7488')*e_
    im*=(1-.20*blur(((d<0)&(d>-9)).astype(np.float32),7)*(~L))[...,None]   # Küstenschatten
    S,c=surf(W,H); c.set_source_rgba(1,1,1,.34); c.set_line_width(1.1)          # Gradnetz
    for q in range(-1,W//110+2): c.move_to(q*110+40,0); c.curve_to(q*110+48,H*.33,q*110+48,H*.66,q*110+40,H); c.stroke()
    for q in range(H//110+2): c.move_to(0,q*110+20); c.curve_to(W*.33,q*110+30,W*.66,q*110+30,W,q*110+20); c.stroke()
    G,a=arr(S); a=a*np.where(L,.28,1)[...,None]; im=im*(1-a)+a
    im*=(.98+.04*noise(w,h,5,2,3))[...,None]
    S,c=surf(W,H); c.set_line_cap(1); c.set_line_join(1); PF=spline([p if p[0]>3 or p[1]>3 else sk(p) for p in weg],24)
    poly(c,PF); c.set_source_rgba(1,1,1,.9); c.set_line_width(12); c.stroke(); poly(c,PF); c.set_source_rgb(*rgb('#cc4a2e')); c.set_line_width(6.6); c.set_dash([1,16]); c.stroke(); c.set_dash([])
    r=random.Random(seed); zA=lambda x,y:z[int(np.clip(y*s,0,h-1)),int(np.clip(x*s,0,w-1))]; dA=lambda x,y:d[int(np.clip(y*s,0,h-1)),int(np.clip(x*s,0,w-1))]; frei=lambda x,y:np.min(np.hypot(PF[:,0]-x,PF[:,1]-y))
    zx,zy=sk(ziel); B=[]; Q=kh/500
    for _ in range(6000):
        x,y=r.uniform(20,W-20),r.uniform(40,H-14)
        if zA(x,y)>.60 and dA(x,y)>40*Q and math.hypot(x-lx,(y-ly-10*Q)*1.2)>88*Q and frei(x,y)>50*Q and math.hypot(x-zx,y-zy)>62*Q and all(math.hypot(x-p,y-q)>58*Q for p,q in B) and len(B)<9: B.append((x,y))
    T=[]
    for _ in range(9000):
        x,y=r.uniform(10,W-10),r.uniform(24,H-6); v=zA(x,y)
        if .375<v<.56 and math.hypot(x-lx,(y-ly)*1.2)>46*Q and dA(x,y)>11*Q and frei(x,y)>17*Q+8 and math.hypot(x-zx,y-zy)>40*Q and all(abs(x-p)>46*Q or not(-52*Q<y-q<16*Q) for p,q in B) and all(math.hypot(x-p,y-q)>15*Q for p,q in T) and len(T)<120 and n[int(y*s)][int(x*s)]<.56: T.append((x,y))
    for x,y,k in sorted([(x,y,0) for x,y in T]+[(x,y,1) for x,y in B],key=lambda p:p[1]):
        if k:
            g=r.uniform(.85,1.2)*Q; c.set_source_rgba(.25,.15,.2,.18); c.save(); c.translate(x+12*g,y+1); c.scale(1,.16); c.arc(0,0,40*g,0,7); c.restore(); c.fill()
            A,Bp,C=(x-34*g,y),(x,y-52*g),(x+36*g,y); poly(c,[A,Bp,C],1); c.set_source_rgb(*rgb('#8f6d8b')); c.fill(); poly(c,[Bp,C,(x+6*g,y)],1); c.set_source_rgb(*rgb('#6a4f73')); c.fill(); poly(c,[Bp,(x-13*g,y-32*g),(x-4*g,y-37*g),(x+3*g,y-29*g),(x+13*g,y-33*g)],1); c.set_source_rgb(1,.98,.95); c.fill()
        else:
            g=r.uniform(.8,1.25)*Q; c.set_source_rgba(.2,.3,.1,.22); c.save(); c.translate(x+5*g,y+1); c.scale(1,.35); c.arc(0,0,9*g,0,7); c.restore(); c.fill()
            for q in range(3): yy=y-q*8*g; b_=(11-q*2.6)*g; poly(c,[(x-b_,yy),(x,yy-15*g),(x+b_,yy)],1); c.set_source_rgb(*rgb(('#3f7a4a','#4f8f55','#66a562')[q])); c.fill()
    x,y=PF[0]; c.arc(x,y,12,0,7); c.set_source_rgb(1,1,1); c.fill(); c.arc(x,y,7.5,0,7); c.set_source_rgb(*rgb('#cc4a2e')); c.fill()
    over(im,S); nadel(im,W,H,zx,zy,1.25*Q); return im
def nadel(im,W,H,x,y,g):   # Ortsnadel
    S,c=surf(W,H); c.translate(x+10*g,y+2*g); c.rotate(.5); c.scale(1,.32); c.arc(0,0,20*g,0,7); c.fill(); _,a=arr(S); im*=1-blur(a[...,0],6)[...,None]*.42
    S,c=surf(W,H); c.translate(x,y); c.scale(g,g); c.move_to(0,0); c.curve_to(-6,-20,-25,-30,-25,-51); c.arc(0,-51,25,math.pi,0); c.curve_to(25,-30,6,-20,0,0); c.close_path()
    q=cairo.LinearGradient(-22,-70,24,-20); q.add_color_stop_rgb(0,*rgb('#ee6a48')); q.add_color_stop_rgb(1,*rgb('#ab3019')); c.set_source(q); c.fill(); c.arc(0,-51,10.5,0,7); c.set_source_rgb(1,.98,.94); c.fill(); over(im,S)
def falten(im,W,H,n=4,hub=30,rand=16):   # Papier mit weißem Rand, zickzack gefaltet, freigestellt
    h,w=im.shape[:2]; r=rand*s; P=np.ones((h+2*r,w+2*r,3),np.float32)*hx('#fdfaf2'); P[r:-r,r:-r]=im; h,w=P.shape[:2]; bw=w/n; u=hub*s; pad=44*s
    Z=np.zeros((h+u+2*pad,w+2*pad,4),np.float32)
    for i in range(n):
        x0,x1=round(i*bw),round((i+1)*bw); yl,yr=((u,0),(0,u))[i%2]; M=cv2.getPerspectiveTransform(np.float32([[x0,0],[x1,0],[x1,h],[x0,h]]),np.float32([[pad+x0,pad+yl],[pad+x1,pad+yr],[pad+x1,pad+yr+h],[pad+x0,pad+yl+h]]))
        X=(np.arange(w)-x0)/bw; li=(1.03-.05*X if i%2==0 else .80+.10*X); q=P*np.clip(li,0,1.06)[None,:,None]; q=np.dstack([q,np.zeros((h,w),np.float32)]); q[:,x0:x1,3]=1; q[:,:,:3]*=q[:,:,3:]
        t=cv2.warpPerspective(q,M,(Z.shape[1],Z.shape[0]),flags=cv2.INTER_AREA); Z=np.maximum(Z,t) if i else t
    a=Z[...,3:]; Z[...,:3]/=np.maximum(a,1e-3); return Z
if __name__=='__main__':
    im=karte(1200,560,560,34,500,[(70,455),(190,418),(300,452),(420,430),(520,372),(.13,.66),(.32,.66),(.44,.54),(.47,.38),(.60,.29)],(.60,.29),inseln=[(70,455,64,40),(250,120,76,44),(330,150,30,22),(1130,470,60,46),(1120,110,34,24),(330,530,40,24)])
    u8=lambda q:(np.clip(q,0,1)*255+.5).astype(np.uint8); b=u8(im)[...,::-1]; rs=lambda q,g:cv2.resize(q,g,interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(O/'karte-w.webp'),rs(b,(1920,896)),[64,84]); cv2.imwrite(str(O/'karte.jpg'),rs(b[:,320:2400],(1200,646))[9:637],[1,84])
    im=karte(2000,400,1130,20,364,[(180,300),(300,268),(430,300),(570,318),(720,268),(860,232),(1000,262),(.10,.66),(.30,.68),(.44,.54),(.47,.38),(.60,.29)],(.60,.29),inseln=[(180,302,70,36),(430,110,74,34),(505,132,30,20),(700,350,46,22),(850,80,40,20),(1640,110,62,30),(1800,300,72,38),(1720,336,30,16),(1930,60,40,22),(40,80,46,26)])
    cv2.imwrite(str(O/'karte-b.webp'),rs(u8(im)[...,::-1],(2560,512)),[64,84])
    W,H=640,560; k=karte(W,H,112,38,480,[(40,500),(90,470),(.25,.82),(.38,.68),(.42,.52),(.47,.38),(.60,.29)],(.60,.29),inseln=[(46,498,44,28),(590,90,44,30),(586,486,36,28)])
    Z=falten(k,W,H); Z=np.dstack([Z[...,2::-1],Z[...,3]]); g=Z.shape; cv2.imwrite(str(O/'karte-frei.webp'),rs(u8(Z),(800,round(800*g[0]/g[1]))),[64,86]); print(g)
