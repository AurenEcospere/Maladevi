"""Cross-check calibrated depths across views before terrain fitting."""
from site_depth import *
coeff,rot,_,nin=calibrate()
# South paving edge in DJI_0140 and east stair line in DJI_0151.
u=.188
orient=rot@np.array([[np.cos(u),0,np.sin(u)],[0,1,0],[-np.sin(u),0,np.cos(u)]])
scale=.837
A=mat@orient*scale
B=(origin-[0,coeff[2],0])@orient*scale+[-2.62,0,.76]
names=[f.name.split('.')[0]+'.JPG' for f in sorted((d/'stereo/depth_maps').glob('*.photometric.bin'))]
maps={k:read_map(k) for k in names}
def project(q,k):
 c,r=poses[k]
 p=(q-c)@r.T
 x=p[:,0]*fx/p[:,2]+cx;y=p[:,1]*fy/p[:,2]+cy
 return x,y,p[:,2]
allpts=[]
for k in names:
 h=maps[k];r0,r=poses[k]
 v,u=np.nonzero(h>0)
 v=v[::3];u=u[::3]
 q=(np.column_stack(((u-cx)/fx,(v-cy)/fy,np.ones(len(u))))*h[v,u,None])@r+r0
 p=q@A+B
 keep=(abs(p[:,0])<62)&(abs(p[:,2])<55)&(p[:,1]>-38)&(p[:,1]<25)
 q=q[keep];p=p[keep]
 count=np.zeros(len(p),'u1')
 for other in names:
  if other==k:continue
  with np.errstate(divide='ignore',invalid='ignore'):
   x,y,z=project(q,other)
   i=np.round(x).astype(int);j=np.round(y).astype(int)
  valid=(i>=0)&(j>=0)&(i<width)&(j<height)&(z>0)
  dist=maps[other][j[valid],i[valid]]
  count[valid]+=(abs(dist-z[valid])<np.maximum(.05,z[valid]*.009))
 mask=count>=2
 allpts.append(p[mask].astype('f'))
 print(k,len(p),mask.sum(),flush=True)
np.savez(d/'surface.npz',points=np.concatenate(allpts),A=A,B=B,plane=coeff,inliers=nin)
