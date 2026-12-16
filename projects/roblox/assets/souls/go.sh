B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; "$B" -b -P build_soul.py 2>&1 | grep -E "UNW|TRIS|FACE|Error|line " ; "$B" -b out/soul.blend -P shot_soul.py 2>&1 | grep -E "Error|line "
python -c "
from PIL import Image
o=Image.new('RGB',(2800,900))
for k,s in enumerate('abcde'): o.paste(Image.open(f'out/s_{s}.png').convert('RGB'),(k*560,0))
o.resize((2100,675)).save('out/soul_sheet.png')"
