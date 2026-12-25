import json,os,hashlib
N={"boze-ogen-opletten-3":"Boze ogen Opletten","boze-ogen-3":"Boze ogen","vriendelijke-ogen-thanks-3":"Vriendelijke ogen Thanks","lachende-mond-7":"Lachende mond","ogen-3":"Ogen","duim-omhoog":"Duim omhoog","familiefoto":"Familiefoto","duim-voorkant":"Duim Thanks"}
# Beelden die nog niet op het kastje staan. De app verbergt ze tot ze hier weg zijn.
NOG_NIET=set()
# Vast nummer (id) op het kastje per beeld. Vervang je een filmpje, geef het nieuwe bestand dan hier het id
# van het oude. Dan blijft een telefoon met een oude lijst werken en geeft hij geen code 406.
VAST={"lachende-mond-7":"led-lachende-mond-6"}
h=lambda p:hashlib.md5(open(p,'rb').read()).hexdigest()[:8]
json.dump([{"id":VAST.get(k,"led-"+k),"naam":v,"klaar":k not in NOG_NIET,"beeld":f"p/{k}.webp?v={h(f'p/{k}.webp')}","film":f"v/{k}.mp4?v={h(f'v/{k}.mp4')}"} for k,v in N.items()],open("items.json","w"),ensure_ascii=False,indent=1)
