"""Bake signed slopes from the manually traced metric fields. No photo brightness inference."""
from pathlib import Path
import gzip,numpy as np
root=Path('../../output/blender-reconstruction/assets/carving-traces')
out=Path('public/assets/relief29')
out.mkdir(exist_ok=True)
for name,source,key,w,h in [('collar','pillar37/relief-field','height',.3,.306),('tower','south-bhadra27/relief','depth',1.55,6.18)]:
 z=np.load(root/(source+'.npz'))[key]
 dy,dx=np.gradient(z,h/z.shape[0],w/z.shape[1])
 slope=np.stack([-dx,dy],axis=-1)
 slope/=np.sqrt(1+np.sum(slope**2,axis=-1,keepdims=True))
 data=np.round(128+127*slope).astype('uint8')
 print(name,data.shape)
 (out/(name+'.bin.gz')).write_bytes(gzip.compress(data.tobytes(),mtime=0))
