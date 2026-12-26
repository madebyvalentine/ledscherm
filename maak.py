import json,os,hashlib
N={"scherm-uit":"Scherm uit","reclamebord":"Reclamebord TBB","boze-ogen-opletten-5":"Boze ogen Opletten","boze-ogen-4":"Boze ogen","boze-ogen-angry-2":"Boze ogen Angry","vriendelijke-ogen-thanks-4":"Vriendelijke ogen Thanks","lachende-mond-9":"Lachende mond","ogen-4":"Ogen","duim-omhoog":"Duim omhoog","familiefoto":"Familiefoto","duim-voorkant":"Duim Thanks"}
# Beelden die nog niet op het kastje staan. De app verbergt ze tot ze hier weg zijn.
NOG_NIET={"reclamebord"}
# Vast nummer (id) op het kastje per beeld. Vervang je een filmpje, geef het nieuwe bestand dan hier het id
# van het oude. Dan blijft een telefoon met een oude lijst werken en geeft hij geen code 406.
VAST={"boze-ogen-angry-2":"led-boze-ogen-angry","lachende-mond-9":"led-lachende-mond-6","boze-ogen-opletten-5":"led-boze-ogen-opletten-3","boze-ogen-4":"led-boze-ogen-3","vriendelijke-ogen-thanks-4":"led-vriendelijke-ogen-thanks-3","ogen-4":"led-ogen-3"}
h=lambda p:hashlib.md5(open(p,'rb').read()).hexdigest()[:8]
json.dump([{"id":VAST.get(k,"led-"+k),"naam":v,"klaar":k not in NOG_NIET,"beeld":f"p/{k}.webp?v={h(f'p/{k}.webp')}","film":f"v/{k}.mp4?v={h(f'v/{k}.mp4')}"} for k,v in N.items()],open("items.json","w"),ensure_ascii=False,indent=1)
