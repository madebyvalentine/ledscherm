# Echte puzzelstukjes: 8 x 4, met lipjes. index.html (slideshow op de telefoon) tekent dezelfde vorm.
import cv2,numpy as np
KOL,RIJ=8,4
VER="+-++-+-|-+--+-+|+-+-++-|-++-+-+"          # lipje tussen buren in een rij
HOR="+-+-++-+|-++-+--+|+--+-+-+"               # lipje tussen buren in een kolom
LIP=[((.25,0),(.44,-.04),(.40,.07)),((.34,.16),(.38,.25),(.5,.25)),((.62,.25),(.66,.16),(.6,.07)),((.56,-.04),(.75,0),(1,0))]
# volgorde waarin ze komen: rand eerst, het midden het laatst
VOLG=[0,31,7,24,3,28,16,15,4,27,8,23,1,30,6,25,2,29,5,26,9,22,17,14,10,21,18,13,20,11,12,19]
def rand(a,b,s):
    a,b=np.float64(a),np.float64(b);d=b-a;n=np.array([d[1],-d[0]]);L=np.hypot(*d);n=n/L*min(L,1e9);uit=[a]
    if s==0:return [a]
    p=np.array([0,0.])
    for c in LIP:
        c=np.array(c)*[1,s]
        for t in np.linspace(0,1,13)[1:]:
            q=(1-t)**3*p+3*(1-t)**2*t*c[0]+3*(1-t)*t*t*c[1]+t**3*c[2];uit.append(a+d*q[0]+n*q[1])
        p=c[2]
    return uit[:-1]
V=[[1 if c=='+' else -1 for c in r] for r in VER.split('|')];Q=[[1 if c=='+' else -1 for c in r] for r in HOR.split('|')]
def vorm(k,W,H):
    r,c=divmod(k,KOL);w,h=W/KOL,H/RIJ;x,y=c*w,r*h
    s=lambda m,i,j,t:t*m[i][j]
    return np.array(rand((x,y),(x+w,y),-Q[r-1][c] if r else 0)+rand((x+w,y),(x+w,y+h),V[r][c] if c<KOL-1 else 0)+rand((x+w,y+h),(x,y+h),Q[r][c] if r<RIJ-1 else 0)+rand((x,y+h),(x,y),-V[r][c-1] if c else 0))
class Puzzel:
    def __init__(s,foto):
        s.F=foto.astype(np.float32);s.H,s.W=foto.shape[:2];s.st=[];mar=int(s.H/RIJ*.32)+4
        rest=np.ones((s.H,s.W),np.float32)
        for k in range(KOL*RIJ):
            v=vorm(k,s.W,s.H);m=np.zeros((s.H*4,s.W*4),np.uint8);cv2.fillPoly(m,[np.int32(np.round(v*4))],255);m=cv2.resize(m,(s.W,s.H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
            l=np.zeros((s.H*2,s.W*2),np.uint8);cv2.polylines(l,[np.int32(np.round(v*2))],True,255,max(2,round(s.W/260)),cv2.LINE_AA);l=cv2.resize(l,(s.W,s.H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
            r,c=divmod(k,KOL);cx,cy=(c+.5)*s.W/KOL,(r+.5)*s.H/RIJ
            x0,x1=max(0,int(c*s.W/KOL)-mar),min(s.W,int((c+1)*s.W/KOL)+mar);y0,y1=max(0,int(r*s.H/RIJ)-mar),min(s.H,int((r+1)*s.H/RIJ)+mar)
            s.st.append((m[y0:y1,x0:x1],l[y0:y1,x0:x1],s.F[y0:y1,x0:x1],x0,y0,cx,cy))
    def beeld(s,onder,t,duur,vlucht,naad):
        """t in s; alle stukjes liggen op 'duur'; vlucht = tijd per stukje; naad 0..1"""
        n=len(VOLG);C=onder.astype(np.float32).copy()
        for i,k in enumerate(VOLG):
            u=(t-(duur-vlucht)*(i/(n-1))**.9)/vlucht
            if u<=0:continue
            u=min(1,u);e=1-(1-u)**3;m,l,f,x0,y0,cx,cy=s.st[k]
            rx,ry=(cx/s.W-.5),(cy/s.H-.5);L=np.hypot(rx,ry)+1e-6
            dx,dy=rx/L*s.W*.85*(1-e),ry/L*s.H*1.25*(1-e);g=np.radians((70 if i%2 else -70)*(1-e));z=1+.35*(1-e)
            A=np.float32([[z*np.cos(g),-z*np.sin(g),0],[z*np.sin(g),z*np.cos(g),0]]);p=A[:,:2]@np.array([x0-cx,y0-cy]);A[:,2]=[p[0]+cx+dx,p[1]+cy+dy]
            w=lambda a,b=A:cv2.warpAffine(a,b,(s.W,s.H),flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR)
            if u<1:
                B=A.copy();o=s.H*.03*(1-e);B[:,2]+=o;sch=cv2.GaussianBlur(w(m,B),(0,0),max(.6,s.H*.012))[...,None]*.55*min(1,(1-e)*6);C*=1-sch
            M=w(m)[...,None];K=w(f*(m>0)[...,None])if u<1 else None
            if u<1:
                R=w(f);C=C*(1-M)+R*M
            else:
                C[y0:y0+m.shape[0],x0:x0+m.shape[1]]=C[y0:y0+m.shape[0],x0:x0+m.shape[1]]*(1-m[...,None])+f*m[...,None]
            if naad>0:C*=1-(w(l)*w(np.minimum(1,m*1.0)+0*m).clip(0,1))[...,None]*.6*naad
        return C
