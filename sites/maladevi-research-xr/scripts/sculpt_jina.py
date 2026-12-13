"""Original interpretive seated Jina. No imported model, reference texture or scan.
Run Blender --background --factory-startup --python-exit-code 1 --python scripts/sculpt_jina.py
"""
import bpy, gzip, numpy as np, struct
from math import sin,cos,pi,sqrt
from mathutils import Vector as V
from pathlib import Path
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.read_factory_settings(use_empty=True)
verts=[];faces=[]
# Sculpt coordinates horizontal, depth toward visitor, vertical. Remap to viewer below.
def rings(rows,N=24):
 start=len(verts)
 for j,(h,r,d,y) in enumerate(rows):
  for i in range(N):
   t=i*2*pi/N
   verts.append((r*cos(t),y+d*sin(t),h))
   if j:
    a=start+j*N+i;b=start+j*N+(i+1)%N
    faces.append((a-N,b-N,b,a))
 faces.append(tuple(reversed(range(start,start+N))))
 faces.append(tuple(range(len(verts)-N,len(verts))))
def sweep(points,n=10):
 start=len(verts);last=None
 for j,(*xyz,r) in enumerate(points):
  p=V(xyz);t=(V(points[min(j+1,len(points)-1)][:3])-V(points[max(j-1,0)][:3])).normalized()
  a=t.orthogonal().normalized() if last is None else (last-t*t.dot(last)).normalized()
  last=a;b=t.cross(a)
  for i in range(n):
   u=i*2*pi/n
   verts.append(tuple(p+r*(cos(u)*a+sin(u)*b)))
   if j:
    k=start+j*n+i;l=start+j*n+(i+1)%n
    faces.append((k-n,l-n,l,k))
 faces.append(tuple(reversed(range(start,start+n))))
 faces.append(tuple(range(len(verts)-n,len(verts))))
def oval(x,y,z,w,d,h,angle=0,n=12):
 start=len(verts)
 rings([(h*sin(t),w*cos(t),d*cos(t),0) for t in np.linspace(-1.49,1.49,9)],n)
 for i in range(start,len(verts)):
  a,b,c=verts[i];verts[i]=(x+a*cos(angle)-c*sin(angle),y+b,z+a*sin(angle)+c*cos(angle))
# Lotus seat, crossed ankles and relaxed hands in dhyana.
rings([(-.01,.57,.30,.06),(.024,.59,.32,.06),(.052,.54,.29,.06),(.104,.57,.306,.06),(.12,.56,.30,.06)],48)
for i in range(32):
 t=i*pi/16
 oval(.55*cos(t),.06+.29*sin(t),.068,.055,.028,.047,n=8)
rings([(.11,.19,.135,0),(.21,.235,.16,0),(.32,.214,.149,0),(.43,.184,.127,0),(.52,.192,.139,0),(.65,.246,.163,0),(.72,.265,.163,0),(.77,.26,.146,0),(.81,.21,.121,0),(.837,.125,.108,0),(.87,.098,.09,0),(.99,.09,.086,0)],40)
for s in [-1,1]:
 oval(.294*s,.095,.213,.267,.164,.112,-s*.12,24)
 sweep([(.54*s,.11,.19,.035),(.49*s,.18,.184,.089),(.38*s,.238,.179,.091),(.22*s,.259,.188,.078),(.054*s,.266,.211,.064),(-.147*s,.222,.235,.053)],18)
 oval(-.204*s,.213,.251,.115,.068,.046,-s*.16,18)
 for i in range(5):oval(-s*(.307-.006*i),.18+.019*i,.269,.029,.012,.016,n=8)
 sweep([(.176*s,0,.746,.056),(.246*s,.005,.736,.093),(.272*s,.014,.662,.089),(.288*s,.031,.563,.073),(.293*s,.056,.465,.062),(.282*s,.082,.415,.063),(.234*s,.139,.381,.069),(.135*s,.203,.351,.048),(.071*s,.229,.345+.021*s,.038)],20)
 oval(.024*s,.233,.345+.021*s,.097,.055,.026,n=18)
 for j in range(4):oval(-.052*s,.205+.019*j,.346+.021*s,.059,.011,.012,n=8)
 oval(.047*s,.265,.38,.051,.015,.015,-s*.26)
 sweep([(.012*s,.14,.76,.002),(.105*s,.132,.774,.009),(.19*s,.094,.776,.003)])
# Tapered jaw, brow arches, half-closed eyes, gently curved lips.
rings([(.892,.031,.043,.066),(.905,.064,.079,.047),(.932,.095,.113,.022),(.976,.119,.132,.01),(1.021,.129,.135,.003),(1.053,.13,.127,.002),(1.075,.132,.136,.002),(1.125,.13,.132,0),(1.18,.109,.113,0),(1.22,.045,.057,0)],40)
for s in [-1,1]:
 oval(.131*s,0,1.006,.023,.032,.081)
 oval(.131*s,.019,.951,.018,.019,.048)
 oval(.051*s,.124,1.031,.036,.01,.012,-s*.06,18)
 for z,r in [(1.029,.0037),(1.058,.006)]:
  sweep([(.013*s,.134,z,.002),(.032*s,.135,z+.004,r),(.056*s,.132,z+.006,r),(.078*s,.117,z+.005,r*.83),(.097*s,.098,z,.001)])
 oval(.015*s,.143,.993,.012,.012,.009)
 oval(.014*s,.138,.958,.024,.009,.006,s*.07)
sweep([(0,.131,1.066,.007),(0,.139,1.024,.011),(0,.155,.998,.016),(0,.153,.989,.008)],14)
oval(0,.138,.947,.031,.009,.007)
oval(0,.136,1.071,.006,.005,.006)
oval(0,-.006,1.131,.138,.143,.112,n=28)
for j in range(7):
 t=.03+j*.224;N=round(28*cos(t))
 for i in range(N):
  a=(i+j*.5)*2*pi/N
  oval(.135*cos(t)*cos(a),-.006+.14*cos(t)*sin(a),1.13+.112*sin(t),.017,.017,.016,n=7)
# Concentric carved nimbus, backed with stone.
oval(0,-.184,1.012,.351,.04,.351,n=48)
for r,w in [(.211,.012),(.239,.009),(.317,.013),(.346,.009)]:
 sweep([(r*cos(i*pi/56),-.152,1.012+r*sin(i*pi/56),w) for i in range(113)],8)
for i in range(40):
 a=i*pi/20
 oval(.278*cos(a),-.151,1.012+.278*sin(a),.043,.015,.018,a,8)
# Load-bearing stepped dais spans the surviving altar, below the lotus.
for h,r,d,H in [(-.79,.84,.45,.105),(-.69,.785,.41,.09),(-.61,.745,.39,.42),(-.2,.795,.425,.08),(-.13,.83,.45,.13)]:
 start=len(verts)
 rings([(h,r-.016,d-.016,0),(h+.013,r,d,0),(h+H-.013,r,d,0),(h+H,r-.016,d-.016,0)],48)
 for i in range(start,len(verts)):
  x,y,z=verts[i]
  verts[i]=(r*np.sign(x)*abs(x/r)**.26,d*np.sign(y)*abs(y/d)**.26,z)
mesh=bpy.data.meshes.new("Interpretive seated Jina")
mesh.from_pydata([(-6.36+y,2.068+h,z) for z,y,h in verts],[],faces)
mesh.update();mesh.calc_loop_triangles()
P=np.array([v.co[:] for v in mesh.vertices],"f");N=np.array([v.normal[:] for v in mesh.vertices],"f")
F=np.array([f.vertices[:] for f in mesh.loop_triangles],"I")
folder=Path(__file__).resolve().parents[1]/"public/assets/timeline-v2/architecture/components"
b=gzip.decompress((folder/"arch-sanctum-doorway-rock-ceiling.mxr.gz").read_bytes())
n=struct.unpack_from("<I",b,4)[0]
p=np.frombuffer(b,"f",n*3,12).reshape(-1,3)
norm=np.frombuffer(b,"f",n*3,12+12*n).reshape(-1,3)
f=np.frombuffer(b,"I",offset=12+24*n).reshape(-1,3)
a=p[f]
inside=((abs(a[:,:,0]+6.4)<.42)&(abs(a[:,:,2])<.87)&(a[:,:,1]>2.073)&(a[:,:,1]<3.74)).all(1)
# Old detached canopy and triangular flanking fragments.
inside |= ((a[:,:,0]>-7.12)&(a[:,:,0]<-6.12)&(abs(a[:,:,2])<.84)&(a[:,:,1]>1.91)&(a[:,:,1]<3.96)).all(1)&(a[:,:,1].max(1)>2.4)
idx,inv=np.unique(f[~inside],return_inverse=True)
data=b[:4]+struct.pack("<II",len(idx)+len(P),inv.size+F.size)+p[idx].tobytes()+P.tobytes()+norm[idx].tobytes()+N.tobytes()+inv.astype("I").tobytes()+(F+len(idx)).astype("I").tobytes()
print("removed",inside.sum(),"added",len(F),"bounds",P.min(0),P.max(0))
(folder/"sanctum-jina-26.mxr.gz").write_bytes(gzip.compress(data,mtime=0))

