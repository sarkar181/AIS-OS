# Packs the baked movement (out/souls.b64) into TapeMergeInstall.rbxm (Roblox binary model, uncompressed chunks)
import struct
b=open('out/souls.b64').read()
N=140000; parts=[]
for a in range(0,len(b),N):
    s=b[a:a+N]; parts.append('-- baked movement of the seven (souls/animate.py). Do not edit by hand\nreturn [[\n'+'\n'.join(s[k:k+100] for k in range(0,len(s),100))+']]')
folders=[(0,'TapeMergeInstall',-1),(1,'TapeSouls',0)]
mods=[(2+i,f'Part{i+1}',1,p) for i,p in enumerate(parts)]
st=lambda s:struct.pack('<I',len(s.encode()))+s.encode()
def ints(v):
    z=[struct.pack('>I',((x<<1)^(x>>31))&0xffffffff) for x in v]; return b''.join(bytes(q[k] for q in z) for k in range(4))
def refs(v): return ints([x-(v[i-1] if i else 0) for i,x in enumerate(v)])
def chunk(n,d): return n+struct.pack('<III',0,len(d),0)+d
out=b'<roblox!\x89\xff\r\n\x1a\n'+struct.pack('<HII',0,2,len(folders)+len(mods))+b'\0'*8
for t,(c,l) in enumerate((('Folder',folders),('ModuleScript',mods))): out+=chunk(b'INST',struct.pack('<I',t)+st(c)+b'\0'+struct.pack('<I',len(l))+refs([x[0] for x in l]))
for t,l in ((0,folders),(1,mods)): out+=chunk(b'PROP',struct.pack('<I',t)+st('Name')+b'\x01'+b''.join(st(x[1]) for x in l))
out+=chunk(b'PROP',struct.pack('<I',1)+st('Source')+b'\x01'+b''.join(st(x[3]) for x in mods))
al=folders+mods; out+=chunk(b'PRNT',b'\0'+struct.pack('<I',len(al))+refs([x[0] for x in al])+refs([x[2] for x in al]))+chunk(b'END\0',b'</roblox>')
open('TapeMergeInstall.rbxm','wb').write(out); print(len(out),len(mods))
