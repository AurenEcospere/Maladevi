from pathlib import Path
import numpy as np, gzip,struct
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
env=Path('public/assets/timeline-v2/environment')
out=Path('../../output/timeline-evolution/drone-v18')
for id in ['cliff-strata-west-rock33','cliff-strata-north','slope-outcrops-scree']:
 b=gzip.open(env/'grounded'/(id+'.mxr.gz')).read()
 n,m=struct.unpack_from('<II',b,4)
 p=np.frombuffer(b,'<f4',3*n,12).reshape(-1,3)
 a=np.fromfile(out/(id+'.xyz'),'<f4').reshape(-1,3)
 f=np.frombuffer(b,'<i4',m,12+24*n).reshape(-1,3)
 v,inv=np.unique(np.round(p,4),axis=0,return_inverse=True)
 t=inv.ravel()[f]
 count,group=connected_components(coo_matrix((np.ones(t.size),(t.ravel(),t[:,[1,2,0]].ravel())),shape=(len(v),len(v))),directed=False)
 ix=group[inv.ravel()]
 print(id)
 for i in range(count):
  q=a[ix==i]
  lo=q.min(0);hi=q.max(0)
  if lo[0]<-8 and hi[0]>-20 and hi[2]>-3 and hi[1]>2:print(i,len(q),lo.round(2),hi.round(2))
