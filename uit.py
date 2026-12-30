# Maakt per beeld een uit-film: 4 s zacht naar zwart, daarna 6 uur zwart. Zo dooft Scherm uit het beeld dat aanstaat.
import subprocess,sys,json,os
import numpy as np
BRON={"reclamebord-werk":("reclamebord-3",11)}                       # laatste scene is gelijk
SS={"reclamebord-3":11,"familiefoto":5,"familiefoto-2":7,"familiefoto-3":7,"foto-kerstboom":7,"foto-kerst-thuis":7,"duim-voorkant":2}
W,H=344,172
def maak(k):
    b,ss=BRON.get(k,(k,SS.get(k,0)))
    r=subprocess.run(f'ffmpeg -loglevel error -ss {ss} -stream_loop 2 -i t/{b}.mp4 -t 4 -vf fps=30,scale={W}:{H}:flags=area -f rawvideo -pix_fmt rgb24 -'.split(),capture_output=True,check=True).stdout
    f=np.frombuffer(r,np.uint8).reshape(-1,H,W,3)[:120];n=len(f);assert n==120,(k,n)
    p=subprocess.Popen(f'ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 512x512 -r 30 -i - -an -c:v libx264 -profile:v baseline -pix_fmt yuv420p -preset slow -crf 16 -video_track_timescale 30000 /tmp/u1.mp4'.split(),stdin=subprocess.PIPE)
    for i,a in enumerate(f):
        g=max(0,1-i/(n-6))**1.6;c=np.zeros((512,512,3),np.uint8);c[:H,:W]=(a*g+.5).astype(np.uint8);p.stdin.write(c.tobytes())
    p.stdin.close();p.wait()
    # 1 beeld per 10 s zwart erachter
    subprocess.run('ffmpeg -y -loglevel error -f lavfi -i color=black:s=512x512:r=0.1:d=21600 -an -c:v libx264 -profile:v baseline -pix_fmt yuv420p -preset slow -crf 16 -g 30 -video_track_timescale 30000 /tmp/u2.mp4'.split(),check=True) if not os.path.exists('/tmp/u2.mp4') else 0
    open('/tmp/u.txt','w').write("file '/tmp/u1.mp4'\nfile '/tmp/u2.mp4'\n")
    subprocess.run(f'ffmpeg -y -loglevel error -f concat -safe 0 -i /tmp/u.txt -c copy -movflags +faststart u/{k}.mp4'.split(),check=True)
for i in json.load(open('items.json')):
    k=i['beeld'].split('/')[1].split('.webp')[0]
    if k!='scherm-uit' and (len(sys.argv)<2 or k in sys.argv[1:]):maak(k)
