import json,os,hashlib
N={"scherm-uit":"Scherm uit","reclamebord-3":"Reclamebord TBB","reclamebord-werk":"Aan het werk TBB","boze-ogen-opletten-5":"Boze ogen Opletten","boze-ogen-4":"Boze ogen","boze-ogen-angry-2":"Boze ogen Angry","vriendelijke-ogen-thanks-4":"Vriendelijke ogen Thanks","lachende-mond-9":"Lachende mond","ogen-4":"Ogen","familiefoto":"Familiefoto","familiefoto-2":"Familiefoto 2","familiefoto-3":"Familiefoto 3","familiefilm":"Familiefilm","mike-groeit-op":"Mike groeit op","valentijn-groeit-op":"Valentijn groeit op","timothy-groeit-op":"Timothy groeit op","foto-kerstboom":"Foto kerstboom","foto-kerst-thuis":"Foto kerst thuis","duim-voorkant":"Duim Thanks"}
# Beelden die nog niet op het kastje staan. De app speelt ze dan alleen op de telefoon.
NOG_NIET={"mike-groeit-op","valentijn-groeit-op","timothy-groeit-op"}
# Vast nummer (id) op het kastje per beeld. Vervang je een filmpje, geef het nieuwe bestand dan hier het id
# van het oude. Dan blijft een telefoon met een oude lijst werken en geeft hij geen code 406.
VAST={"reclamebord-3":"led-reclamebord","boze-ogen-angry-2":"led-boze-ogen-angry","lachende-mond-9":"led-lachende-mond-6","boze-ogen-opletten-5":"led-boze-ogen-opletten-3","boze-ogen-4":"led-boze-ogen-3","vriendelijke-ogen-thanks-4":"led-vriendelijke-ogen-thanks-3","ogen-4":"led-ogen-3"}
# Filmpjes die niet in v/ staan maar op een ander adres.
ELDERS={"reclamebord-werk":"https://d2ol7oe51mr4n9.cloudfront.net/user_3NZJXKSE5sAF0O1S2kOk0MIKQoD/d1e57ac0-2a1c-4c78-b6a1-c35209c21be4.mp4"}
# Scherpe versie voor 'Alleen telefoon' (1032x516). Staat in t/, of op een ander adres.
TEL_ELDERS={"reclamebord-werk":"https://d2ol7oe51mr4n9.cloudfront.net/user_3NZJXKSE5sAF0O1S2kOk0MIKQoD/e557032f-5006-4edf-ab57-2f7d265bbe76.mp4"}
# Map in de app: werk, prive of beide. Wat hier niet staat is werk. Hij kan ze in de app zelf verplaatsen.
MAP={"scherm-uit":"beide","foto-kerstboom":"prive","foto-kerst-thuis":"prive","familiefoto":"prive","familiefoto-2":"prive","familiefoto-3":"prive","familiefilm":"prive","mike-groeit-op":"prive","valentijn-groeit-op":"prive","timothy-groeit-op":"prive"}
# Gewenste map op naam, voor mappen die hij zelf op de telefoon heeft gemaakt.
MAPNAAM={"familiefoto-2":"Familie Buiten","familiefoto-3":"Familie Buiten","familiefilm":"Familiealbum","mike-groeit-op":"Familie Buiten","valentijn-groeit-op":"Familie Buiten","timothy-groeit-op":"Familie Buiten"}
# Lichtkrant: v/ en t/ zijn films van een uur (lang.py): 10 s openen, daarna draait alleen de tekst rond zonder naad.
# Is het uur om, dan springt de telefoon terug naar deze seconde.
TERUG={"familiefoto":10,"familiefoto-2":10,"familiefoto-3":10}
# Kenmerk van de film op het kastje: md5 van de eerste MB, grootte, lengte in ms. Nodig voor de slideshow.
DOOS_ELDERS={"reclamebord-werk":"e7bf41acdb1a5e76cdd069bc557e2f3f-336980-15000"}
def kenmerk(f):
    import subprocess
    b=open(f,'rb').read();d=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True,check=True).stdout
    return f"{hashlib.md5(b[:1048576]).hexdigest()}-{len(b)}-{round(float(d)*1000)}"
def slide(k):
    # Slideshow op het ledscherm: b/ = zonder openen en doven, van = per vorig beeld de overgang (gemaakt met over.py).
    ident=lambda x:VAST.get(x,"led-"+x)
    van=lambda d:{ident(a):kenmerk(f"{d}/{a}~{k}.mp4") for a in N if os.path.exists(f"{d}/{a}~{k}.mp4")}
    # duur: per aantal seconden een film van de foto (foto_tijd.py). van5: overgang vanaf een foto met lopende tekst na 5, 15, 25 s.
    duur={n:kenmerk(f"b/{k}-{n}.mp4") for n in range(5,65,5) if os.path.exists(f"b/{k}-{n}.mp4")}
    return {**({"romp":duur[10],"duur":duur} if duur else {}),"van":van("o"),"van5":van("o5")}
def doos(k):
    if k in DOOS_ELDERS:return DOOS_ELDERS[k]
    import subprocess
    b=open(f'v/{k}.mp4','rb').read();d=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'v/{k}.mp4'],capture_output=True,text=True,check=True).stdout
    return f"{hashlib.md5(b[:1048576]).hexdigest()}-{len(b)}-{round(float(d)*1000)}"
h=lambda p:hashlib.md5(open(p,'rb').read()).hexdigest()[:8]
# ZONDER_UIT: beelden waarvan de uit-film nog niet op het kastje staat. Scherm uit gaat daar meteen op zwart.
ZONDER_UIT=set()
json.dump([{"id":VAST.get(k,"led-"+k),"naam":v,"klaar":k not in NOG_NIET,"doos":doos(k),**slide(k),**({"dooft":True} if os.path.exists(f"u/{k}.mp4") and k not in ZONDER_UIT else {}),"map":MAP.get(k,"werk"),**({"terug":TERUG[k]} if k in TERUG else {}),**({"mapnaam":MAPNAAM[k]} if k in MAPNAAM else {}),"beeld":f"p/{k}.webp?v={h(f'p/{k}.webp')}","film":ELDERS.get(k) or f"v/{k}.mp4?v={h(f'v/{k}.mp4')}","tel":TEL_ELDERS.get(k) or f"t/{k}.mp4?v={h(f't/{k}.mp4')}"} for k,v in N.items()],open("items.json","w"),ensure_ascii=False,indent=1)
# Uit-films (u/, gemaakt met uit.py): Scherm uit speelt die van het beeld dat aanstaat, zodat het zacht dooft.
json.dump([{"id":"uit-"+VAST.get(k,"led-"+k)[4:],"naam":"Uit "+v,"film":f"u/{k}.mp4?v={h(f'u/{k}.mp4')}"} for k,v in N.items() if os.path.exists(f'u/{k}.mp4')],open("uit.json","w"),ensure_ascii=False,indent=1)
# Alle films die alleen in de slideshow voorkomen; overzetten.js zet ze op het kastje.
json.dump([[f,kenmerk(f)] for d in ("b","o","o5") for f in sorted(d+"/"+x for x in os.listdir(d))],open("over.json","w"),indent=0)
