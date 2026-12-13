from pathlib import Path
import numpy as np,json
from scipy.spatial.transform import Rotation
base=Path(__file__).resolve().parents[3]
out=base/'output/timeline-evolution/drone-v18'
d=out/'dense-site'
s=out/'sparse/0'
app=Path(__file__).resolve().parents[1]
env=app/'public/assets/timeline-v2/environment'
cal=json.loads((out/'alignment.json').read_text())
mat=np.array(cal['matrix'])
photos={a['filename']:a for a in json.loads((out.parent/'survey-audit/raw-inventory.json').read_text(encoding='utf8'))['photos']}
centers=[];gps=[]
for l in (s/'images.txt').read_text().splitlines()[4::2]:
 a=l.split(); q=np.array(a[1:8],float)
 R=Rotation.from_quat(q[[1,2,3,0]]).as_matrix()
 centers.append(-R.T@q[4:])
 g=photos[a[-1]]['gps']
 gps.append([(g['lon']-78.113668)*101950,g['alt_m']-524.2,-(g['lat']-23.658777)*110750])
origin=np.mean(gps,axis=0)-np.mean(centers,axis=0)@mat+cal['shift']
pts=np.array([line.split()[1:8] for line in (s/'points3D.txt').read_text().splitlines()[3:]],float)
w=pts[:,:3]@mat+origin
if __name__=="__main__":
 for z in range(-18,20,2):
  print('%3d'%z,end='')
  for x in range(-20,28,2):
   h=w[(abs(w[:,0]-x)<1)&(abs(w[:,2]-z)<1),1]
   print('%3d'%round(np.median(h)) if len(h)>4 else '  .',end='')
  print()
