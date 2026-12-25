import json,os,hashlib
N={"boze-ogen-opletten":"Boze ogen Opletten","boze-ogen":"Boze ogen","vriendelijke-ogen-thanks":"Vriendelijke ogen Thanks","vriendelijke-ogen-lachende-mond":"Lachende mond","ogen-eenvoudig":"Ogen","duim-omhoog":"Duim omhoog","echte-hand-duim":"Echte hand","familiefoto":"Familiefoto","duim-voorkant":"Duim van voren"}
# Beelden die nog niet op het kastje staan. De app verbergt ze tot ze hier weg zijn.
NOG_NIET={"duim-voorkant"}
h=lambda p:hashlib.md5(open(p,'rb').read()).hexdigest()[:8]
json.dump([{"id":"led-"+k,"naam":v,"klaar":k not in NOG_NIET,"beeld":f"p/{k}.webp?v={h(f'p/{k}.webp')}","film":f"v/{k}.mp4?v={h(f'v/{k}.mp4')}"} for k,v in N.items()],open("items.json","w"),ensure_ascii=False,indent=1)
