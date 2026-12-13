"""Finite-radius ray-traced ambient occlusion for existing full indexed MXR batches."""
from pathlib import Path
import gzip,struct,json,sys,numpy as np
app=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(app.parents[1]/'output/timeline-evolution/drone-v18/raylib'))
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
root=app/'public/assets/timeline-v2/architecture'
old=(root/'cavity-v17.bin').read_bytes()
h=4+int.from_bytes(old[:4],'little')
index=json.loads(old[4:h])
out=bytearray(old)
scene=EmbreeScene()
def read(k):
 b=gzip.open(root/'components'/(k+'.mxr.gz')).read()
 n,m=struct.unpack_from('<II',b,4)
 return np.frombuffer(b,'<f4',n*3,12).reshape(-1,3).copy(),np.frombuffer(b,'<f4',n*3,12+n*12).reshape(-1,3).copy(),np.frombuffer(b,'<i4',m,12+n*24).reshape(-1,3).copy()
groups=[]
for k in index:
 if k.startswith('arch-') and k!='arch-votive-courtyard-10c':
  p,n,f=read(k)
  groups.append(TriangleMesh(scene,p,f))
rng=np.random.default_rng(57)
for k,(offset,count) in index.items():
 p,n,f=read(k)
 assert len(p)==count
 n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-7)
 axes=np.zeros_like(n);axes[np.arange(count),np.argmin(abs(n),axis=1)]=1
 u=np.cross(n,axes);u/=np.maximum(np.linalg.norm(u,axis=1,keepdims=True),1e-7)
 v=np.cross(n,u)
 origins=p+n*.002
 hits=np.zeros(count,np.float32)
 for i in range(16):
  r=((i+.5)/16)**.5
  theta=i*2.39996323
  dirs=(u*np.cos(theta)+v*np.sin(theta))*r+n*np.sqrt(1-r*r)
  d=scene.run(origins,dirs.astype('f'),dists=np.full(count,.72,'f'),query='DISTANCE')
  hits+=np.clip(1-d/.72,0,1)
 a=np.frombuffer(out,'u1',count,h+offset)
 a[:]=np.clip(.48*a+hits*(230/16),0,255)
 print(k,count,round(hits.mean(),2),flush=True)
(root/'cavity-v19.bin').write_bytes(out)
