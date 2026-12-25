import json,os,hashlib
N={"boze-ogen-opletten":"Boze ogen Opletten","boze-ogen-opletten-2":"Boze ogen Opletten","boze-ogen":"Boze ogen","boze-ogen-2":"Boze ogen","vriendelijke-ogen-thanks":"Vriendelijke ogen Thanks","vriendelijke-ogen-thanks-2":"Vriendelijke ogen Thanks","lachende-mond-3":"Lachende mond","lachende-mond-4":"Lachende mond","ogen-eenvoudig":"Ogen","ogen-2":"Ogen","duim-omhoog":"Duim omhoog","familiefoto":"Familiefoto","duim-voorkant":"Duim Thanks"}
# Beelden die nog niet op het kastje staan. De app verbergt ze tot ze hier weg zijn.
NOG_NIET={"boze-ogen-opletten-2","boze-ogen-2","vriendelijke-ogen-thanks-2","lachende-mond-4","ogen-2"}
h=lambda p:hashlib.md5(open(p,'rb').read()).hexdigest()[:8]
json.dump([{"id":"led-"+k,"naam":v,"klaar":k not in NOG_NIET,"beeld":f"p/{k}.webp?v={h(f'p/{k}.webp')}","film":f"v/{k}.mp4?v={h(f'v/{k}.mp4')}"} for k,v in N.items()],open("items.json","w"),ensure_ascii=False,indent=1)
