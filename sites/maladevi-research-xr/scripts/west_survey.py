import numpy as np,gzip,struct
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from pathlib import Path
base=Path(__file__).resolve().parents[1]/'public/assets/timeline-v2/architecture'
b=gzip.open(base/'components/arch-shikhara-surviving-body.mxr.gz').read()
n,m=struct.unpack_from('<II',b,4)
p=np.frombuffer(b,'<f4',3*n,12).reshape(-1,3)
f=np.frombuffer(b,'<i4',m,12+24*n).reshape(-1,3)
v,inv=np.unique(p,axis=0,return_inverse=True)
t=inv.ravel()[f]
count,group=connected_components(coo_matrix((np.ones(t.size),(t.ravel(),t[:,[1,2,0]].ravel())),shape=(len(v),len(v))),directed=False)
ix=group[inv.ravel()]
lo=np.full((count,3),100.);hi=-lo.copy()
np.minimum.at(lo,ix,p);np.maximum.at(hi,ix,p)
c=.5*(hi+lo)
# Existing West dry-stone infill only. Retain the continuous light seal.
# DJI_0010 and 0021 show slipped red courses interrupted by deep shadow.
import json
rng=np.random.default_rng(21)
parts=[]
for row in range(26):
 t=(row+.5)/26
 mid=7.15+t*7.27
 outer=-8.82+t*2.52
 span=2.08-t
 for i in np.where(abs(c[:,1]-mid)<.003)[0]:
  x,y,z=c[i]
  a,h,w=hi[i]-lo[i]
  seal=abs(x-outer-.96)<.003 and abs(w-span-1.15)<.003
  if not seal and not (.62<a<.97 and .24<h<.38 and abs(z-.1)<span*.375 and .61<x-outer<1.09):continue
  verts=np.flatnonzero(ix==i)
  # Keep at least 8 cm contact with the seal after the rear face is moved.
  depth=.33 if seal else min(.15,hi[i,0]-(outer+1.03))
  dx=.33 if seal else max(-depth,rng.uniform(-.16,.055))
  if not seal and row in (2,3,9,15,20,21,24) and (z<.23 or row in (3,15,21)):dx=.28
  tilt=0 if seal else rng.uniform(-.11,.11)
  shade=.095 if seal else (.24 if dx>.2 else rng.uniform(.76,1.25))
  parts.append([round(float(x),4),round(float(z),4),round(float(dx),4),round(float(tilt),4),round(float(shade),3),verts.tolist()])
print(len(parts),sum(a[4]==.095 for a in parts))
assert sum(a[4]==.095 for a in parts)==26
(base.parents[2]/'js/west-courses.js').write_text('export default '+json.dumps(parts,separators=(',',':'))+';')
