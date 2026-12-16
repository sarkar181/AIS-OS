# Makes the six tape shots from the one reference picture. Run: python make_footage.py
import numpy as np, os
from PIL import Image, ImageFilter
H=os.path.dirname(os.path.abspath(__file__))
src=np.asarray(Image.open(H+"/reference_ritual.webp").convert("L")).astype(float)/255
src=src[8:852,14:1139]; src=np.asarray(Image.fromarray((src*255).astype("uint8")).resize((1152,864),3)).astype(float)/255
OX,SX=14,1152/1125; OY,SY=8,864/844
pt=lambda x,y:((x-OX)*SX,(y-OY)*SY)
Y,X=np.mgrid[0:864,0:1152].astype(float)
G=lambda p,sx,sy=None:np.exp(-((X-p[0])**2/(2*sx**2)+(Y-p[1])**2/(2*(sy or sx)**2)))
C=[pt(*c) for c in [(362,645),(772,645),(278,568),(847,557),(355,525),(688,508),(502,503)]] # flames, front to back
LAN=pt(571,595)
def blur(a,r): return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))).astype(float)/255
def light(on,amb=.10,lan=.55):
    w=lambda i:G((C[i][0],C[i][1]-40),250,260)
    full=.25+sum(w(i) for i in range(7))+1.1*G((LAN[0],LAN[1]-60),300)
    now=amb*.25+sum(w(i) for i in on)+lan*2*1.1*G((LAN[0],LAN[1]-60),300)
    a=src.copy()
    for i in range(7):
        if i not in on:   # blow the flame out: copy the dark just above it over the flame
            x,y=map(int,C[i]); m=np.clip(1.6*np.exp(-(((X-x)/13)**4+((Y-y+3)/22)**4)),0,1)
            a=a*(1-m)+np.roll(blur(a,3),52,0)*.6*m
    return a*np.clip(now/full,0,1.15)
fig=Image.open(H+"/lamplighter_front.png").convert("LA"); fig=fig.crop(fig.getchannel("A").getbbox())
def figure(h,cx,foot):
    f=fig.resize((int(fig.width*h/fig.height),int(h)),3); L=Image.new("L",(1152,864)); A=Image.new("L",(1152,864))
    p=(int(cx-f.width*.45),int(foot-h)); L.paste(f.getchannel(0),p); A.paste(f.getchannel(1),p)
    return np.asarray(L)/255.,np.asarray(A)/255.
rng=np.random.default_rng(7)
def tape(a,name,jit=1):
    a=blur(a,1.6)*1.12; a=a+.35*blur(np.clip(a-.6,0,1),14)
    a=a+rng.normal(0,.045,a.shape)
    sh=np.zeros(864)
    for _ in range(3*jit):
        y=rng.integers(0,840); n=rng.integers(5,22); sh[y:y+n]+=rng.integers(-26,26)
    a=np.stack([np.roll(r,int(s)) for r,s in zip(a,sh)])
    for _ in range(2*jit):
        y=rng.integers(40,820); a[y:y+3]+=.35*(rng.random(1152)>.45)
    a[-26:]=np.stack([np.roll(r,60) for r in a[-26:]])+rng.random((26,1152))*.35
    a*=1-.10*(np.arange(864)%4<2)[:,None]
    a=np.clip(a,0,1); v=1-.45*(((X-576)/700)**2+((Y-432)/520)**2); a=np.clip(a*np.clip(v,0,1),0,1)+.02
    rgb=np.stack([a*.86,a*1.0,a*.88],-1)
    Image.fromarray((np.clip(rgb,0,1)*255).astype("uint8")).resize((1024,768),3).save(f"{H}/footage/{name}.png"); return name
def crop(a,x0,y0,w): return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype("uint8")).crop((x0,y0,x0+w,y0+w*3//4)).resize((1152,864),3)).astype(float)/255
tape(light(range(7),1,.5),"1_all_lit")
tape(crop(light(range(7),1,.5),450,190,330)*1.35,"2_elias")
a=light([1,3,4,5],.5,.45)             # three out, and one of them is looking at you
for dx in(-13,13): a+=.55*G((pt(183,258)[0]+30+dx,pt(0,262)[1]),2.6)
tape(a,"3_three_out")
a=light([6],.35,.75)                  # one left: the shadow on the wall is not Elias's
person=blur((src<.10)*1.,3)
_,A=figure(560,pt(615,0)[0]+30,640)
wall=(Y<pt(0,500)[1])*1.
a=a*1.2+src*1.6*G((pt(615,0)[0],260),250,190)*wall
sh=blur(np.clip(np.roll(A,-70,0)+np.roll(A,-95,0)*.6,0,1),4)*wall
a=a*(1-.95*sh)
tape(a,"4_wrong_shadow",1)
dark=light([],.5,0)                  # the camera fell over. The circle is empty, but someone is still standing there
b=dark*(.5*G((LAN[0],LAN[1]+40),170,110)*2.2)+src*(.55*G(LAN,40,55)+.5*G((LAN[0],LAN[1]+50),90,60))
for c in C: b*=1-.95*G((c[0],c[1]-8),34,40)
b=crop(b,330,390,560)
b=np.rot90(b); b=np.asarray(Image.fromarray((np.clip(b*1.15,0,1)*255).astype("uint8")).resize((864,1152),3).crop((0,252,864,900)).resize((1152,864),3)).astype(float)/255
tape(b,"5_fallen",1)
cx,foot=LAN[0]+10,pt(0,690)[1]        # him, holding their lantern
L,A=figure(660,cx,foot); hand=(cx+62,foot-125)
floor=light([],1,0)*(Y>560)
for c in C+[LAN,(LAN[0],LAN[1]+35)]: floor*=1-.97*G((c[0],c[1]+6),40,50)
bg=(.16+.35*src)*G((cx,300),190,260)*np.clip((620-Y)/80,0,1)*(1-.8*person)+floor*9*G((hand[0]-40,hand[1]+120),260,80)
L=np.clip(L**1.15*1.9,0,.62)*(.5+.6*G(hand,130,260))
c=bg*(1-A)+A*L; c=c+.9*G(hand,16,22)+.12*G(hand,80,90)
keep=rng; tape(c,"6_him",0)
n=["1_all_lit","2_elias","3_three_out","4_wrong_shadow","5_fallen","6_him"]
w=Image.new("RGB",(1536,768))
for i,k in enumerate(n): w.paste(Image.open(f"{H}/footage/{k}.png").resize((512,384)),(i%3*512,i//3*384))
w.save(H+"/footage_sheet.png")
