from site_coords import *
from PIL import Image
width,height,fx,fy,cx,cy=map(float,(d/'sparse/cameras.txt').read_text().splitlines()[-1].split()[2:])
def pose(a):
 q=np.array(a[1:8],float)
 R=Rotation.from_quat(q[[1,2,3,0]]).as_matrix()
 return -R.T@q[4:],R
poses={a[-1]:pose(a) for a in [l.split() for l in (d/'sparse/images.txt').read_text().splitlines()[4::2]]}
def read_map(name):
 b=(d/'stereo/depth_maps'/(name+'.photometric.bin')).read_bytes().split(b'&',3)
 return np.frombuffer(b[-1],'<f4').reshape(int(b[1]),int(b[0]))
def unproject(name):
 c,r=poses[name];depth=read_map(name)
 j,i=np.nonzero((depth>0)&np.isfinite(depth))
 points=np.column_stack(((i-cx)/fx,(j-cy)/fy,np.ones(len(j))))*depth[j,i,None]
 return (points@r+c)@mat+origin,np.asarray(Image.open(d/'images'/name))[j,i,:3]
def calibrate():
 raw,_=unproject('DJI_0140.JPG')
 x,y,z=raw.T
 subset=((x>12)&(x<18)&(abs(z)<3))|((z>6.8)&(z<9.4)&(x>-3)&(x<9))
 coeff=np.array([.125,-.12,1.2])
 design=np.column_stack((x,z,np.ones(len(x))))
 for tol in [1.8,1,.6,.35,.23,.15]:
  ok=subset&(abs(y-design@coeff)<tol)
  coeff=np.linalg.lstsq(design[ok],y[ok],rcond=None)[0]
 up=np.array([-coeff[0],1,-coeff[1]]);up/=np.linalg.norm(up)
 normal=np.cross([1,0,0],up);normal/=np.linalg.norm(normal)
 rot=np.array([np.cross(up,normal),up,normal]).T
 a=(raw-[0,coeff[2],0])@rot
 # Highest tower points and east-west edge of terrace.
 top=a[(a[:,0]<1)&(a[:,0]>-11)&(abs(a[:,2])<4)]
 apex=np.median(top[top[:,1]>np.percentile(top[:,1],99.65)],axis=0)
 return coeff,rot,apex,ok.sum()
if __name__=='__main__':
 coeff,rot,apex,npoints=calibrate()
 print(coeff,rot,apex,npoints)
 a=(unproject('DJI_0140.JPG')[0]-[0,coeff[2],0])@rot
 for x in range(-9,21,2):
  h=a[(abs(a[:,0]-x)<.4)&(abs(a[:,1])<.18),2]
  if len(h):print(x,len(h),np.percentile(h,[2,98]))
