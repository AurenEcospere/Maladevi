"""Bake approximate body clearance for the actual Three.js geometry, in metres."""
from pathlib import Path
import gzip,json,struct,sys,numpy as np
app=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(app.parents[1]/'output/timeline-evolution/drone-v18/raylib'))
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
from scipy.ndimage import binary_dilation
root=app/'public/assets/timeline-v2'
x,z=np.meshgrid(np.arange(-11,19,.05),np.arange(-5,10,.05))
x=np.round(x,3);z=np.round(z,3)
y=np.where((x<7.43)&(abs(z)<=3.56),1.28,.0525)
for cut,h in [(9.3,.365),(8.9,.6775),(8.52,.99),(8.14,1.28)]:
 y[(x>=7.35)&(x<cut)&(abs(z)<=.8)]=h
data={}
for path in [*sorted((root/'architecture/components').glob('*.mxr.gz')),*sorted((root/'environment').glob('*.mxr.gz'))]:
 key=path.name.split('.')[0]
 if key.startswith(('gyaraspur','const-','deter-creeping','deter-jungle','rest-2026-stone')):continue
 if (root/'environment/grounded'/path.name).exists(): path=root/'environment/grounded'/path.name
 b=gzip.open(path).read()
 n,m=struct.unpack_from('<II',b,4)
 p=np.frombuffer(b,'<f4',3*n,12).reshape(-1,3).copy()
 if p[:,1].min()>3.25 or p[:,1].max()<.25:continue
 f=np.frombuffer(b,'<i4',m,12+n*24).reshape(-1,3).copy()
 lo=p.min(0);hi=p.max(0)
 scope=(x>=lo[0]-.25)&(x<=hi[0]+.25)&(z>=lo[2]-.25)&(z<=hi[2]+.25)
 if not scope.any():continue
 scene=EmbreeScene();mesh=TriangleMesh(scene,p,f)
 src=np.column_stack((x[scope],y[scope]+.26,z[scope])).astype('f')
 direction=np.zeros_like(src);direction[:,1]=1
 dist=scene.run(src,direction,query='DISTANCE')
 mask=np.zeros_like(scope);mask[scope]=dist<1.52
 # Thin vertical surfaces including open wall solids
 for axis in (0,2):
  direction[:]=0;direction[:,axis]=1
  for dy in (.38,1.12,1.61):
   src[:,1]=y[scope]+dy
   mask[scope]|=scene.run(src,direction,query='DISTANCE')<.052
 row,col=np.ogrid[-4:5,-4:5]
 mask=binary_dilation(mask,structure=row*row+col*col<=16)
 if not mask.any():continue
 diff=np.diff(np.r_[False,mask.ravel(),False].astype(int))
 spans=np.flatnonzero(diff).tolist()
 data[key]=spans
 print(key,int(mask.sum()),'axis',x[100,mask[100]].min(initial=999),x[100,mask[100]].max(initial=-999),'spawn',mask[100,504],flush=True)
(app/'public/js/clearance-data.js').write_text('export default '+json.dumps(data,separators=(',',':'))+';\n')
