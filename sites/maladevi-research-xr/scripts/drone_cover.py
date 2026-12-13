"""Fit drone camera centres to EXIF, export only approximate vegetation measurements."""
from pathlib import Path
import numpy as np,json
from scipy.spatial.transform import Rotation
base=Path(__file__).resolve().parents[3]
out=base/'output/timeline-evolution/drone-v18'
p=out/'sparse/0'
photos={a['filename']:a for a in json.loads((out.parent/'survey-audit/raw-inventory.json').read_text(encoding='utf8'))['photos']}
centers=[];gps=[];cams={}
for l in (p/'images.txt').read_text().splitlines()[4::2]:
 a=l.split(); q=np.array(a[1:8],float)
 R=Rotation.from_quat(q[[1,2,3,0]]).as_matrix()
 c=-R.T@q[4:]
 centers.append(c);cams[a[-1]]=(R,c)
 g=photos[a[-1]]['gps']
 gps.append([(g['lon']-78.113668)*101950,g['alt_m']-524.2,-(g['lat']-23.658777)*110750])
x=np.array(centers);y=np.array(gps)
X=x-x.mean(0);Y=y-y.mean(0)
u,d,v=np.linalg.svd(X.T@Y)
m=u@v*d.sum()/(X*X).sum()
assert np.linalg.det(m)>0
def world(a):return (a-x.mean(0))@m+y.mean(0)
err=np.linalg.norm(world(x)-y,axis=1)
print(len(err),np.percentile(err,[50,95,100]))
R,c=cams['DJI_0151.JPG']
def at(u,v,h):
 ray=np.array([(u-.5)*5472,(v-.5)*3648,3753])@R@m
 return world(c)+ray*(h-world(c)[1])/ray[1]
print(world(c),at(.446,.531,15),at(.717,.488,0))
a=np.array([line.split()[:8]+[len(line.split()[8:])//2] for line in (p/'points3D.txt').read_text().splitlines()[3:]],float)
w=world(a[:,1:4])
print(np.percentile(w,[5,50,95],axis=0))
# Nadir shikhara anchor, interpreted apex. Keep modern built fabric out of vegetation.
from PIL import Image
shift=np.array([-4.94,15,.09])-at(.446,.531,15)
w+=shift
valid=(a[:,7]<1.5)&(a[:,8]>=3)
green=(a[:,5]>a[:,4]*1.04)&(a[:,5]>a[:,6]*1.15)
im=np.asarray(Image.open(base/'Real/model photo/Video/DJI_0151.JPG'))
rng=np.random.default_rng(151)
cover=[]
for z in np.arange(-36,40,1.05):
 for x0 in np.arange(-50,54,1.05):
  X0=x0+rng.uniform(-.48,.48);Z=z+rng.uniform(-.48,.48)
  if (-15<X0<20 and -13<Z<12) or (17<X0<32 and -32<Z<5): continue
  close=(np.abs(w[:,0]-X0)<1.9)&(np.abs(w[:,2]-Z)<1.9)&valid
  height=np.median(w[close,1]) if close.sum()>2 else np.clip(-.5*(Z-9),-14,6)
  ray=(np.array([X0,height,Z])-shift-world(c))@np.linalg.inv(m)@R.T
  uv=ray[:2]/ray[2]
  i,j=np.rint(uv*3753*(1-.03679*(uv@uv))+[2736,1824]).astype(int)
  if i<21 or j<21 or i>=5451 or j>=3627:continue
  r,g,b=im[j-20:j+21:4,i-20:i+21:4].mean((0,1))
  support=np.count_nonzero(green&close)>=2
  if (g>1.027*r and g>b*1.16 and g>34) or support:
   cover.append([round(X0,2),round(Z,2),round(float(np.clip((155-g)/85+.25*support,.18,1)),2)])
print(len(cover))
dest=Path(__file__).resolve().parents[1]/'public/assets/timeline-v2/environment'
(dest/'cover-v18.json').write_text(json.dumps(cover,separators=(',',':')))
(out/'alignment.json').write_text(json.dumps(dict(registered=len(err),camera_residual_m=err.tolist(),shift=shift.tolist(),matrix=m.tolist(),filtered=int(valid.sum()),cover=len(cover),note='Approximate crown distribution only. Inferred apex and height. No ground control.'),indent=2))
