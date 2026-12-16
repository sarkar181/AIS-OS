import sys
from PIL import Image
d=sys.argv[1]; I=[Image.open(f"{d}/prev_{n}.png").convert("RGB") for n in("front","three","back","hood")]
s=Image.new("RGB",(sum(i.width for i in I),I[0].height)); x=0
for i in I: s.paste(i,(x,0)); x+=i.width
s.save(f"{d}/sheet.png")
