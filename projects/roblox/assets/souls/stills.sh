rm -f out/t_*.png; "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b out/soul.blend -P animate.py -- stills "$@" 2>&1 | grep -E "Error|line [0-9]|Assert|ARM"
python - <<'P'
from PIL import Image; import glob
f=sorted(glob.glob('out/t_*.png')); n=4; r=-(-len(f)//n); o=Image.new('RGB',(n*480,r*360))
for k,p in enumerate(f): o.paste(Image.open(p).convert('RGB').resize((480,360)),(k%n*480,k//n*360))
o.save('out/sheet.png')
P
