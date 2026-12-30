# python3 lang.py IN.mp4 UIT.mp4 BEELD KEER : speelt de film 1 keer en herhaalt daarna het stuk vanaf BEELD nog KEER keer, als 1 lange film.
# Het beeld staat er maar 1 keer in; alleen de inhoudstabel wijst steeds terug naar hetzelfde stuk. Zo is er geen naad en blijft het bestand klein.
# Nodig: 1 videospoor, geen B-beelden (-bf 0) en een sleutelbeeld op BEELD.
import sys,struct
U=lambda *v:struct.pack('>%dI'%len(v),*v)
def dozen(b):
    i=0;uit=[]
    while i<len(b):
        n,t=struct.unpack('>I4s',b[i:i+8]);k=8
        if n==1:n=struct.unpack('>Q',b[i+8:i+16])[0];k=16
        uit.append((t,b[i+k:i+n],i+k));i+=n
    return uit
doos=lambda t,d:U(len(d)+8)+t+d
def lang(inn,uit,vanaf,keer):
    b=open(inn,'rb').read();top={t:(d,o) for t,d,o in dozen(b)};moov=top[b'moov'][0]
    zoek=lambda d,*p:zoek({t:x for t,x,_ in dozen(d)}[p[0]],*p[1:]) if p else d
    st={t:d for t,d,_ in dozen(zoek(moov,b'trak',b'mdia',b'minf',b'stbl'))};L=lambda t,k=8:list(struct.unpack('>%dI'%((len(st[t])-k)//4),st[t][k:]))
    assert b'ctts' not in st,'B-beelden';mz=struct.unpack('>I',st[b'stsz'][4:8])[0];assert mz==0
    maat=L(b'stsz',12);N=len(maat);co=L(b'stco');sc=L(b'stsc');stts=L(b'stts');assert len(stts)==2,'wisselende tijd';dt=stts[1];sync=L(b'stss');assert vanaf+1 in sync,('geen sleutelbeeld',sync)
    # plek van elk beeld
    plek=[];n=0
    for c in range(len(co)):
        per=[sc[i+1] for i in range(0,len(sc),3) if sc[i]<=c+1][-1];o=co[c]
        for _ in range(per):
            if n<N:plek.append(o);o+=maat[n];n+=1
    data=b''.join(b[o:o+m] for o,m in zip(plek,maat));kop=sum(maat[:vanaf]);rond=N-vanaf;T=N+rond*keer;ms=dt*T
    def bouw(basis):
        s=dict(st);s[b'stts']=U(0,1,T,dt);s[b'stsz']=U(0,0,T)+U(*(maat+maat[vanaf:]*keer));s[b'stco']=U(0,keer+2,basis,*([basis+kop]*(keer+1)))
        s[b'stsc']=U(0,2,1,vanaf,1,2,rond,1) if vanaf!=rond else U(0,1,1,rond,1)
        y=[k for k in sync if k>vanaf];s[b'stss']=U(0,len(sync)+len(y)*keer)+U(*(sync+[k+rond*r for r in range(1,keer+1) for k in y]))
        s.pop(b'sdtp',0);s.pop(b'sgpd',0);s.pop(b'sbgp',0)
        ts=struct.unpack('>I',zoek(moov,b'trak',b'mdia',b'mdhd')[12:16])[0];mts=struct.unpack('>I',zoek(moov,b'mvhd')[12:16])[0];D=ms*mts//ts
        def her(d,pad=()):
            r=b''
            for t,x,_ in dozen(d):
                if t==b'stbl':x=b''.join(doos(k,v) for k,v in s.items())
                elif t in(b'trak',b'mdia',b'minf'):x=her(x)
                elif t==b'edts':continue
                elif t==b'mvhd':x=x[:16]+U(D)+x[20:]
                elif t==b'tkhd':x=x[:20]+U(D)+x[24:]
                elif t==b'mdhd':x=x[:16]+U(ms)+x[20:]
                r+=doos(t,x)
            return r
        return doos(b'moov',her(moov))
    f=doos(b'ftyp',top[b'ftyp'][0]);m=bouw(0);m=bouw(len(f)+len(m)+8);open(uit,'wb').write(f+m+doos(b'mdat',data));return T
if __name__=='__main__':print(lang(sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])),'beelden')
