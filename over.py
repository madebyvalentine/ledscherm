# Overgangen voor de slideshow op het ledscherm. o/A~B.mp4: het laatste beeld van A blijft staan en B komt er in 2 s
# overheen. b/K.mp4: de foto zonder zwart openen en zonder doven. Het kastje speelt [A~B, B, B~C, C, ...] zonder gat.
# Alleen wat ontbreekt wordt gemaakt; is een film veranderd, gooi dan b/K en o/*K* weg.
import subprocess,json,os,sys
import cv2,numpy as np
from puzzel import Puzzel
W,H,N=344,172,60
FOTO={"foto-kerstboom":("hoeken",3.15,11.35),"foto-kerst-thuis":("boven",3.15,11.35),"familiefoto":("zijkanten",3.15,13.15),"familiefoto-2":("puzzel",6.1,16.1),"familiefoto-3":("cirkel",3.5,13.5)}
ALS={"reclamebord-werk":"reclamebord-3"}   # film staat elders; eerste en laatste beeld zijn gelijk
os.makedirs('o',exist_ok=True);os.makedirs('b',exist_ok=True)
def enc(uit,crf):return subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 512x512 -r 30 -i - -an -c:v libx264 -profile:v baseline -pix_fmt yuv420p -preset slow -crf {crf} -movflags +faststart {uit}'.split(),stdin=subprocess.PIPE)
def lees(f):
    r=subprocess.run(['ffmpeg','-loglevel','error','-i',f,'-vf',f'crop={W}:{H}:0:0','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,H,W,3)
K=[i['beeld'].split('/')[1].split('.webp')[0] for i in json.load(open('items.json')) if i['id']!='led-scherm-uit']
# b/K-N.mp4 (foto N seconden) komt uit foto_tijd.py. Bij een lopende tekst (ronde van 10 s) staat de tekst na 5, 15, 25 s ergens
# anders dan na 10, 20, 30 s; daarvoor is een tweede set overgangen in o5/.
LOOP={"familiefoto","familiefoto-2","familiefoto-3"}
os.makedirs('o5',exist_ok=True);eerst,laatst,laatst5={},{},{}
for k in K:
    x=lees(f'b/{k}-10.mp4' if k in FOTO else f'v/{ALS.get(k,k)}.mp4');eerst[k],laatst[k]=x[0].copy(),x[-1].copy()
    if k in LOOP:laatst5[k]=lees(f'b/{k}-5.mp4')[-1].copy()
Y,X=np.mgrid[0:H,0:W].astype(np.float32);D=np.abs(X-(W-1)/2)/(W/2)+np.abs(Y-(H-1)/2)/(H/2)
def stap(a,b,soort,u):
    a,b=a.astype(np.float32),b.astype(np.float32)
    if soort=='hoeken':
        r=2.06-2.16*u;m=np.clip((D-r)/.05,0,1)[...,None];return a*(1-m)+b*m
    if soort=='cirkel':
        m=np.clip((u*200-np.hypot(X-(W-1)/2,Y-(H-1)/2))/3,0,1)[...,None];return a*(1-m)+b*m
    if soort=='puzzel':
        t=u;q=Puzzel(b);n=1-np.clip((t-.93)/.07,0,1);return q.beeld(a,t*2,1.86,.6,n)
    if soort=='zijkanten':
        d=(W/2)*(1-u);L=cv2.warpAffine(b,np.float32([[1,0,-d],[0,1,0]]),(W,H));R=cv2.warpAffine(b,np.float32([[1,0,d],[0,1,0]]),(W,H))
        l=np.clip(W/2-d-X,0,1)[...,None];r=np.clip(X-(W/2+d)+1,0,1)[...,None];c=a*(1-l)+L*l;return c*(1-r)+R*r
    if soort=='boven':
        y=H*(u-1);S=cv2.warpAffine(b,np.float32([[1,0,0],[0,1,y]]),(W,H));m=np.clip(y+H-Y,0,1)[...,None];return a*(1-m)+S*m
    x=W*(1-u);S=cv2.warpAffine(b,np.float32([[1,0,x],[0,1,0]]),(W,H));m=np.clip(X-x+1,0,1)[...,None];return a*(1-m)+S*m   # van rechts
n=0
for map_,einde in (('o',laatst),('o5',laatst5)):
  for a in einde:
    for b in K:
        f=f'{map_}/{a}~{b}.mp4'
        if a==b or os.path.exists(f):continue
        p=enc(f,18);s=FOTO.get(b,('rechts',))[0]
        for i in range(N):
            t=i/(N-1);u=t if s=='puzzel' else t*t*(3-2*t);c=np.zeros((512,512,3),np.uint8);c[:H,:W]=np.clip(stap(einde[a],eerst[b],s,u)+.5,0,255) if 0<i<N-1 else (einde[a] if i==0 else eerst[b]);p.stdin.write(c.tobytes())
        p.stdin.close();p.wait();n+=1
print(n,'overgangen gemaakt')
