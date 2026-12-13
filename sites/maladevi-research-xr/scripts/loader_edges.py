"""Use a small edge sample from the actual model for startup line art."""
from pathlib import Path
import struct,gzip,numpy as np
root=Path(__file__).resolve().parents[1]/'public/assets'
lines=[]
for file in sorted((root/'timeline-v2/architecture/components').glob('arch-*.mxr.gz')):
 if any(x in file.name for x in ['votive','courtyard','terrace']):continue
 b=gzip.open(file).read()
 n,m=struct.unpack_from('<II',b,4)
 p=np.frombuffer(b,'<f4',3*n,12).reshape(-1,3)
 f=np.frombuffer(b,'<i4',m,12+n*24).reshape(-1,3)
 segments=np.sort(f[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1)
 a=p[segments]
 lengths=np.linalg.norm(a[:,0]-a[:,1],axis=1)
 a=a[lengths>.235]
 a=a[a[:,0,1]>.07]
 a=np.round(a*100).astype('<i2')
 a=np.unique(a.reshape(-1,6),axis=0)
 lines.extend(a[::max(1,len(a)//700)])
a=np.array(lines,dtype='<i2')
a=a[a[:,1].argsort()]
a.tofile(root/'loading/outline-19.bin')
print(len(a))

