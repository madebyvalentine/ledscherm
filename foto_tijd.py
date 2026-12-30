# Maakt b/K-N.mp4: de foto (al open) N seconden stil op het ledscherm, voor de slideshow. N = 5, 10 ... 60.
#   python3 foto_tijd.py tekst K FILM START   lopende tekst: uit FILM (60 b/s) het rondje van 10 s vanaf START
#   python3 foto_tijd.py kerst K SCRIPT       kerstfoto: SCRIPT (foto_zonder of foto3) tekent de glans; begin en einde zijn gelijk
import sys,subprocess,os
import numpy as np
os.makedirs('b',exist_ok=True)
E="-an -c:v libx264 -profile:v baseline -pix_fmt yuv420p -preset slow -crf 17 -movflags +faststart"
soort,K=sys.argv[1:3]
if soort=='tekst':
    from lang import lang
    t=f'/tmp/b_{K}.mp4'
    subprocess.run(f'ffmpeg -y -loglevel error -ss {sys.argv[4]} -t 10 -i {sys.argv[3]} -vf scale=344:172:flags=area,pad=512:512:0:0:black {E} -bf 0 -x264-params keyint=600:scenecut=0:bframes=0 {t}'.split(),check=True)
    kort=f'/tmp/b5_{K}.mp4';subprocess.run(f'ffmpeg -y -loglevel error -i {t} -t 5 {E} -bf 0 {kort}'.split(),check=True)
    for n in range(5,65,5):
        if n==5:os.replace(kort,f'b/{K}-5.mp4')
        else:lang(t,f'b/{K}-{n}.mp4',0,n//10-1,300*(n%10//5))
else:
    import cv2;sys.path.insert(0,'/home/claude/rec');M=__import__(sys.argv[3])
    k=lambda a:cv2.resize(np.clip(a,0,255).astype(np.uint8),(344,172),interpolation=cv2.INTER_AREA).astype(np.float32)
    F=M.F.astype(np.float32);S=k(M.tekst(F,3.15));R=[k(M.tekst(F,3.15+i/30)) for i in range(240)]
    for n in range(5,65,5):
        p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 512x512 -r 30 -i - {E} b/{K}-{n}.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(n*30):
            j=i%240;w=max(0,min(1,j/12,(239-j)/12,(n*30-1-i)/12));c=np.zeros((512,512,3),np.uint8);c[:172,:344]=S*(1-w)+R[j]*w+.5;p.stdin.write(c.tobytes())
        p.stdin.close();p.wait()
print(K,'klaar')
