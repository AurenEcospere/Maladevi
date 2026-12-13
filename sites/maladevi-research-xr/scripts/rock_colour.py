"""Colour modulation for 3D rock vertices from depth-consistent DJI observations."""
from site_depth import *
from scipy.spatial import cKDTree
import gzip
data=np.load(d/'surface.npz')
pts=data['points']
ids=['cliff-strata-north','cliff-strata-west-rock33','slope-outcrops-scree']
# Reproject verified terrain samples only, excluding the temple.
x,y,z=pts.T
pts=pts[((x<-9)|(z<-5.5)|(z>9)|(x>18))&(x>-32)&(x<36)&(abs(z)<28)][::3]
q=(pts-data['B'])@np.linalg.inv(data['A'])
total=np.zeros_like(pts);hits=np.zeros(len(pts))
for f in sorted((d/'stereo/depth_maps').glob('*.photometric.bin')):
 name=f.name.split('.')[0]+'.JPG'
 c,r=poses[name];p=(q-c)@r.T
 x,y,z=p.T
 i=np.rint(x*fx/z+cx).astype(int);j=np.rint(y*fy/z+cy).astype(int)
 t=np.where((i>1)&(i<width-2)&(j>1)&(j<height-2)&(z>0))[0]
 t=t[abs(read_map(name)[j[t],i[t]]-z[t])<np.maximum(.05,.009*z[t])]
 rgb=np.asarray(Image.open(d/'images'/name))[j[t],i[t],:3]
 total[t]+=rgb;hits[t]+=1
valid=hits>=3
rgb=total[valid]/hits[valid,None]
tree=cKDTree(pts[valid])
raw=bytearray()
report={}
for id in ids:
 v=np.fromfile(out/(id+'.xyz'),'<f4').reshape(-1,3)
 dist,idx=tree.query(v,k=4,workers=4)
 col=np.median(rgb[idx],axis=1)
 strength=np.clip(1-dist[:,0]/1.05,0,1)[:,None]
 tint=np.clip((col/144)**1.65,.21,1.24)
 outcol=np.clip((1+(tint-1)*strength*.84)*210,0,255).astype('u1')
 raw.extend(outcol.tobytes())
 report[id]=[len(v),int((strength>0).sum())]
(env/'rock-colour-21.bin.gz').write_bytes(gzip.compress(raw,mtime=0))
(out/'rock-colour-21.json').write_text(json.dumps(report))
print(report)
