# bash look.sh <file.blend> <name>
cd "$(dirname "$0")"; BL="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"
"$BL" -b --gpu-backend opengl $1 -P shot.py -- out/$2 2>&1 | grep -iE "error|Traceback|line "
python -c "
from PIL import Image
I=[Image.open(f'out/$2_{n}.png').convert('RGB') for n in('front','side','back','q','bust')];W=sum(i.width for i in I);s=Image.new('RGB',(W,1000));x=0
for i in I: s.paste(i,(x,0));x+=i.width
s.save('out/$2_sheet.jpg',quality=88)"
