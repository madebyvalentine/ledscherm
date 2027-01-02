# Groeifilms: python3 groeifilm.py [film 0-2] ; foto's /home/claude/keus/NN.jpg, tekst = leeftijd, 20 verschillende overgangen
import sys,json,re,subprocess,math
import numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS,DUUR,OV=1032,516,30,5.0,1.3
NAAM=['mike-groeit-op','valentijn-groeit-op','timothy-groeit-op']
# (midden x, midden y, breedte) als deel van de foto; breder dan 1 = vage rand
C=[(.57,.56,.8),(.5,.44,1.3),(.5,.4,1),(.5,.42,.85),(.58,.4,.8),(.5,.335,1),(.5,.5,1),(.5,.42,.9),(.57,.36,.8),(.5,.32,1.65),(.5,.42,1),(.5,.5,1.5),(.48,.43,1.4),(.5,.42,1),(.48,.31,.7),(.6,.38,.75),(.53,.36,.6),(.5,.3,.8),(.42,.27,.8),(.55,.47,.9),
(.5,.47,2.3),(.5,.5,1.35),(.53,.34,.95),(.52,.34,.95),(.5,.44,1.3),(.5,.42,1),(.47,.35,.9),(.5,.42,2.1),(.47,.34,.85),(.48,.37,.95),(.52,.4,.7),(.5,.5,.9),(.48,.42,.8),(.5,.5,1),(.45,.34,.85),(.5,.34,1.2),(.5,.43,1.3),(.5,.38,.8),(.5,.38,1.3),(.5,.38,.95),
(.5,.44,1.15),(.5,.36,1),(.46,.42,.8),(.5,.6,1.2),(.57,.48,.8),(.55,.39,.85),(.58,.28,.8),(.48,.47,.7),(.5,.41,1.15),(.5,.37,1.1),(.5,.4,1),(.55,.37,.9),(.5,.47,1.5),(.5,.38,1.5),(.55,.43,.75),(.5,.36,1.3),(.5,.48,1),(.48,.39,.8),(.5,.44,.75),(.47,.35,.75)]
src=open('/home/claude/rec/keus.py').read();ns={}
exec(src.split('for q,(n,k,g)')[0],ns);R=ns['R'];Q=ns['Q'];OVR={53:'1 jaar',52:'bijna 1 jaar',32:'3 jaar'}
FT=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',70)
def beeld(i):
    im=Image.open(f'/home/claude/keus/{i:02d}.jpg').convert('RGB');cx,cy,w=C[i-1];bw=w*im.width;bh=bw/2
    x=cx*im.width-bw/2;y=cy*im.height-bh/2
    if w<=1:x=min(max(x,0),im.width-bw)
    else:x=(im.width-bw)/2
    y=min(max(y,0),im.height-bh) if bh<=im.height else (im.height-bh)/2
    s=W/bw
    if w<=1:o=im.resize((W,H),Image.LANCZOS,box=(x,y,x+bw,y+bh))
    else:
        o=im.resize((W,H),box=(0,max(0,y),im.width,min(im.height,y+bh))).filter(ImageFilter.GaussianBlur(38));o=Image.fromarray((np.asarray(o)*.6).astype(np.uint8))
        y0,y1=max(0,y),min(im.height,y+bh);f=im.resize((round(im.width*s),round((y1-y0)*s)),Image.LANCZOS,box=(0,y0,im.width,y1));o.paste(f,(round(-x*s),round((y0-y)*s)))
    a=np.asarray(o).astype(np.float32);g=np.clip((np.arange(H)-H*.68)/(H*.32),0,1)[:,None,None]*.6;o=Image.fromarray((a*(1-g)).astype(np.uint8));d=ImageDraw.Draw(o)
    p,_,t=R[i-1][0],0,R[i-1][2];d.text((W/2,H-52),OVR.get(i) or ns['leef'](t,Q[(i-1)//20][2]),font=FT,fill='white',anchor='mm',stroke_width=6,stroke_fill='#111');return np.asarray(o).astype(np.float32)
Y,X=np.mgrid[0:H,0:W].astype(np.float32);dx,dy=X-W/2,Y-H/2;RR=np.hypot(dx,dy);HK=np.arctan2(dx,-dy)%(2*math.pi)
mix=lambda a,b,m:a+(b-a)*np.clip(m,0,1)[...,None];e=lambda u:u*u*(3-2*u)
def aff(b,M,rand=None):
    M=np.float32(M);s=cv2.warpAffine(b,M,(W,H),flags=cv2.INTER_LINEAR);m=cv2.warpAffine(np.ones((H,W),np.float32),M,(W,H));return s,m
def leg(a,s,m):return a*(1-m[...,None])+s
def persp(b,pts):
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[W,0],[W,H],[0,H]]),np.float32(pts));return cv2.warpPerspective(b,M,(W,H)),cv2.warpPerspective(np.ones((H,W),np.float32),M,(W,H))
rng=np.random.default_rng(4);VAK=rng.random((6,12)).astype(np.float32);TEG=rng.permutation(32)/31
def hart(u):
    s=e(u)*900+1;x,y=dx/s*1.25,-(dy+10)/s*1.25+.1;return ((x*x+y*y-.3)**3-x*x*y**3<0).astype(np.float32)
def ster(u):
    s=e(u)*1700;h=(HK%(2*math.pi/5));h=np.minimum(h,2*math.pi/5-h);r=s*.38/(np.cos(h)*.38+np.sin(h)*(1-.38*math.cos(math.pi/5))/math.sin(math.pi/5)+1e-6);return np.clip((r-RR)/3,0,1)
def kubus(a,b,u):
    o=np.zeros_like(a);t=e(u)*math.pi/2;P=[]
    for im,h0 in((a,0),(b,math.pi/2)):
        h=h0-t;q=[]
        for s in(-1,1):
            x=math.sin(h)*W/2+s*math.cos(h)*W/2;z=-math.cos(h)*W/2+s*math.sin(h)*W/2+W/2;q.append((x,1/(1+z/1500)))
        P.append((math.cos(h),im,q))
    for c,im,q in sorted(P,key=lambda v:v[0]):
        if c<=.02:continue
        (x0,k0),(x1,k1)=q;s,m=persp(im*(.45+.55*c),[[W/2+x0*k0,H/2-H/2*k0],[W/2+x1*k1,H/2-H/2*k1],[W/2+x1*k1,H/2+H/2*k1],[W/2+x0*k0,H/2+H/2*k0]]);o=leg(o,s,m)
    return o
def blad(a,b,u):
    # bladzijde slaat om naar links
    x=W*(1-e(u));br=150*math.sin(math.pi*u)+1;s=X+dy*.25*math.sin(math.pi*u);o=np.where((s<x-br)[...,None],a,b);m=(s>=x-br)&(s<x);k=(s-(x-br))/br
    gl=(150+95*np.sin(np.clip(k,0,1)*math.pi))[...,None];o=np.where(m[...,None],gl,o);sch=np.where(s>=x,np.clip(1-(s-x)/60,0,1)*.5*math.sin(math.pi*u),0);return o*(1-sch[...,None])
def jaloezie(a,b,u):
    n=12;w=W/n;f=(X%w)/w;k=np.clip(u*1.8-(X//w)/n*.8,0,1);return mix(a,b,(f<k)*1.)
def dambord(a,b,u):
    q=((X//86+Y//86)%2);k=np.clip(u*2-q,0,1);c=np.maximum(np.abs(X%86-43),np.abs(Y%86-43))/43;return mix(a,b,(c<=k)*1.)
def roller(a,b,u):
    n=4;h=H/n;p=u*n;r=Y//h;k=np.clip(p-r,0,1);x=np.where(r%2==0,X/W,1-X/W);o=mix(a,b,(x<k)*1.);i=min(n-1,int(p));f=p-i;cx=(f if i%2==0 else 1-f)*W
    if u<1:cv2.rectangle(o,(int(cx)-16,int(i*h)+2),(int(cx)+16,int((i+1)*h)-2),(225,225,225),-1);cv2.rectangle(o,(int(cx)-16,int(i*h)+2),(int(cx)+16,int((i+1)*h)-2),(120,120,120),3)
    return o
def tegels(a,b,u):
    o=a.copy();w,h=W//8,H//4
    for i in range(32):
        c,r=i%8,3-i//8;t0=(i//8)*.17+TEG[i]*.13;k=min(1,max(0,(u-t0)/.32));
        if k<=0:continue
        y=int(r*h-(1-k*k)*(r+1)*h);y0=max(0,y);
        if y+h>0:o[y0:y+h,c*w:c*w+w]=b[r*h+(y0-y):r*h+h,c*w:c*w+w]
    return o
def gordijn(a,b,u):
    k=e(u);d=W/2*k;o=b.copy();g=.75+.25*np.cos(X/W*60*(1+k));
    L=int(W/2-d);
    if L>1:
        o[:,:L]=cv2.resize(a[:,:W//2],(L,H))*(1-k*(1-g[:,:L,None]));o[:,W-L:]=cv2.resize(a[:,W//2:],(L,H))*(1-k*(1-g[:,W-L:,None]))
    return o
def draai(a,b,u):
    k=e(u);M=cv2.getRotationMatrix2D((W/2,H/2),360*(1-k),max(k,.01));return leg(a*(1-.5*k),*aff(b,M))
def omklap(a,b,u):
    h=e(u)*math.pi;im,c=(a,math.cos(h)) if h<math.pi/2 else (b,-math.cos(h));c=max(c,.01);s=math.sin(h)*.22*(1 if h<math.pi/2 else -1);x=W/2*c
    return leg(np.zeros_like(a),*persp(im*(.4+.6*c),[[W/2-x,H*.5*s],[W/2+x,-H*.5*s],[W/2+x,H+H*.5*s],[W/2-x,H-H*.5*s]]))
def pixels(a,b,u):
    im=a if u<.5 else b;k=1-abs(2*u-1);n=max(1,int(k*70));
    return im if n<2 else cv2.resize(cv2.resize(im,(max(2,W//n),max(2,H//n)),interpolation=cv2.INTER_AREA),(W,H),interpolation=cv2.INTER_NEAREST)
def zoom(a,b,u):
    k=e(u);z=1+k*2.2;A=aff(a,cv2.getRotationMatrix2D((W/2,H/2),0,z))[0];B=aff(b,cv2.getRotationMatrix2D((W/2,H/2),0,.35+.65*k));return mix(A,leg(A,*B),np.full((H,W),k*1.6,np.float32))
def golf(a,b,u):return mix(a,b,(u*(W+160)-80+45*np.sin(Y/H*4*math.pi+u*6)-X)/4)
def spiraal(a,b,u):return mix(a,b,(u*1.25-(RR/580*.75+(HK/(2*math.pi)+RR/180)%1*.25))*18)
def zijk(a,b,u):
    d=W/2*(1-e(u));o=a.copy();L=int(W/2-d)
    if L>0:o[:,:L]=b[:,W//2-L:W//2];o[:,W-L:]=b[:,W//2:W//2+L]
    return o
def boven(a,b,u):
    k=e(u) if u<.8 else 1;t=u;k=1-abs(math.cos(t*math.pi*2.5))*(1-t)**1.6 if u<1 else 1;y=int(H*(1-k));o=a.copy();o[:H-y]=b[y:] if y<H else o[:H-y];return o
sys.path.insert(0,'/home/claude/ledscherm')
OVG=[('bladzijde',blad),('hart',lambda a,b,u:mix(a,b,hart(u))),('kubus',kubus),('jaloezie',jaloezie),('cirkel',lambda a,b,u:mix(a,b,(e(u)*600-RR)/4)),('tegels',tegels),('waaier',lambda a,b,u:mix(a,b,(u*2*math.pi*1.02-HK)*60)),('gordijn',gordijn),('dambord',dambord),('draaien',draai),('verfroller',roller),('ster',lambda a,b,u:mix(a,b,ster(u))),('zijkanten',zijk),('omklappen',omklap),('pixels',pixels),('golf',golf),('hoeken',lambda a,b,u:mix(a,b,(np.abs(dx)/(W/2)+np.abs(dy)/(H/2)-2.05*(1-e(u)))*25)),('zoom',zoom),('spiraal',spiraal),('vallen',boven)]
if __name__=='__main__':
    q=int(sys.argv[1]);B=[beeld(q*20+j+1) for j in range(20)];O=OVG[q*7%20:]+OVG[:q*7%20]
    print(NAAM[q],[o[0] for o in O])
    E='-an -c:v libx264 -profile:v baseline -pix_fmt yuv420p -preset slow -movflags +faststart'
    U='/home/claude/uit/groei/'+NAAM[q]
    P=[subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -vf {v} {E} -crf {c} {f}'.split(),stdin=subprocess.PIPE) for v,c,f in(('scale=344:172:flags=area,pad=512:512:0:0:black',17,U+'-led.mp4'),('null',19,U+'-tel.mp4'))]
    def uit(a):
        z=np.clip(a+.5,0,255).astype(np.uint8).tobytes()
        for p in P:p.stdin.write(z)
    nv=int(OV*FPS);ns_=int(DUUR*FPS)-nv
    for j in range(20):
        for _ in range(ns_):uit(B[j])
        b=B[(j+1)%20]
        for i in range(nv):uit(O[j][1](B[j],b,(i+1)/(nv+1)))
    for p in P:p.stdin.close();p.wait()
