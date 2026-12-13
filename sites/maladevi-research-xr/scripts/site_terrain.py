"""A drone-supported 3D land surface. Original images and the temple stay intact."""
from site_depth import *
from scipy.ndimage import gaussian_filter,median_filter,distance_transform_edt,map_coordinates
from scipy.stats import binned_statistic_2d
from scipy.interpolate import LinearNDInterpolator
import gzip,struct
data=np.load(d/'surface.npz')
pts=data['points']
# Levelled surface compared with analogous points on the existing web model.
# This landscape-only rubber sheet acknowledges plan/flight disagreement.
controls=np.array([
 [-5.9,10.9,-5.6,9.3],[9.5,10.6,10.7,9.3],[9.6,5.05,13.8,5.5],
 [17.3,2.4,18.8,4.2],[16.3,-4.1,18.8,-4.6],[9.3,-6.6,18.5,-6.2],
 [13,-17,25,-17],[-6,-6,-6,-6],[4,-7,5,-7],[-10,-2,-11,-2],
 [0,0,0,0],[-8,6,-9,6],[0,19,0,18],[12,20,14,20],
 [23,12,25,12],[-11,12,-11,11],[2,-16,2,-16],
 *[[x,z,x,z] for x,z in [(-65,-65),(65,-65),(65,65),(-65,65),(0,58),(0,-48),(45,0),(-45,0)]]
])
warp=LinearNDInterpolator(controls[:,2:],controls[:,:2])
L=48
axis=np.arange(-L,L+.001,.25)
x,z=np.meshgrid(axis,axis); n=len(axis)
def ramp(v,a,b):
 t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def interpolate(g,x,z,order=1):
 return map_coordinates(g,[(z+L)*4,(x+L)*4],order=order,mode='nearest')
# Robust elevation per 25 cm bin, followed by a confidence-weighted fill.
borders=np.arange(-L-.125,L+.25,.25)
raw=binned_statistic_2d(pts[:,2],pts[:,0],pts[:,1],'median',bins=[borders,borders])[0]
count=np.histogram2d(pts[:,2],pts[:,0],bins=[borders,borders])[0]
ok=(count>=3)&(raw<19)&(raw>-31)
ok&=~((x>-10.4)&(x<9)&(z>-5.85)&(z<6))
ok&=~((x>18)&(z>0)&(raw>-.4))
def fill(g,mask):
 dist,ind=distance_transform_edt(~mask,return_indices=True)
 return g[tuple(ind)],dist
near,_=fill(raw,ok)
ok&=abs(raw-median_filter(near,size=7))<1.5
near,dist=fill(raw,ok)
shape=gaussian_filter(median_filter(near,size=3),.86)
sx,sz=warp(x,z).transpose(2,0,1)
h=interpolate(shape,sx,sz)
confidence=1-ramp(interpolate(dist,sx,sz),4,27)
# Mask the landmark itself. Keep the NE staircase in its existing sampled bank.
north=ramp(-z,5.7,7.4)
west=ramp(-x,10.8,12.2)
south=ramp(z,9.05,10.2)
east=ramp(x,18.5,19.8)
outside=np.maximum.reduce([north,west,south,east])
stairs=np.zeros_like(x)
blend=confidence*outside*(1-stairs)*(1-ramp(np.maximum(abs(x),abs(z)),34,46))
# Avoid tree crowns becoming a second hill and preserve Drystone wall exposure.
h=np.where((z>6)&(x< -9),np.minimum(h,-.7*(z-5)),h)
h=np.where((z>9)&(x<10),np.minimum(h,np.maximum(-10,-.4-(z-9)*2.8)),h)
h=np.where((x>19)&(z>0),np.minimum(h,-.9-.52*(x-19)),h)
h=np.where((z< -6)&(x<8),np.maximum(h,0),h)
# Exposed stepped rock, preserving measured low-frequency contours.
fracture=(.5-np.mod(h*.93+.15*np.sin(sx*.91)+.1*np.cos(sz*1.57),1))*.26
h+=fracture*north*(1-ramp(-z,13,18))
# Bench below the inner parapet and upper grass lip above outer retaining wall.
foot=np.interp(x,[-11,-8,11.55,13.95,18.5,21],[7,9.05,9.05,5.9,4.14,3.3])
edge=np.maximum(z-foot,x-18.4)
band=ramp(x,-11,-8)*ramp(z,-6,-3)*ramp(edge,-.68,.52)*(1-ramp(edge,4.2,8))
rise=-.42-4.79*ramp(edge,-.44,1.17)-.42*ramp(edge,2,4.8)
rise-=np.where(x<12.4,3.16,0)*ramp(edge,3,6.5)*ramp(12.4-x,0,4)
rise+=.12*np.sin(x*1.5+z)*ramp(edge,1,3)
h=np.where(edge>.05,np.minimum(h,rise),h)
h=h*(1-band)+band*rise
blend=np.maximum(blend,band)
# Grade the shoulder before meeting the northeast route. The old bank
# ran east through the forest. The drone shows a much steeper NE bearing.
bank=ramp(x,14,18)*ramp(-z,2.8,5)*(1-ramp(x,29,42))*(1-ramp(-z,17,31))
h=np.where((bank>.04)&(confidence<.3),np.interp(-z,[0,6,15,23],[0,0,6,10])-.5*np.maximum(0,x-24),h)
blend=np.maximum(blend,bank)
# Rotate both components around their common surveyed approach, preserving distances.
for key in ['rest-1990-asi-ne-stairs','rest-1992-asi-gi-railings']:
 src=env.parent/'architecture/components'/(key+'.mxr.gz')
 packed=bytearray(gzip.open(src).read())
 size=struct.unpack_from('<I',packed,4)[0]
 vtx=np.frombuffer(packed,'<f4',size*6,12).reshape(2,size,3)
 c,s=np.cos(.53),np.sin(.53)
 vtx[0]-=[16.8,0,-2.2]
 vtx[:]=vtx@np.array([[c,0,-s],[0,1,0],[s,0,c]])
 vtx[0]+=[13.8,0,-4.56]
 (env/'grounded'/src.name).write_bytes(gzip.compress(packed,mtime=0))
 if 'stairs' in key:
  parts=vtx[0].reshape(38,-1,3)
  gap=np.full_like(x,999);top=h.copy()
  for part in parts:
   xx,yy,zz=(part.min(0)+part.max(0))/2
   dist=np.hypot(x-xx,z-zz)
   top=np.where(dist<gap,part[:,1].min()+.78,top);gap=np.minimum(gap,dist)
  weight=1-ramp(gap,1.65,5.7)
  h=h*(1-weight)+top*weight
  blend=np.maximum(blend,weight)

print('surface points',len(pts),'supported cells',ok.sum(),'active',int((blend>.5).sum()))
# Bake per-surface colour measurements into a terrain attribute field. No
# architecture, people or camera imagery used as geometry or backdrop.
N=1024
tx,tz=np.meshgrid(np.linspace(-L,L,N),np.linspace(-L,L,N))
qx,qz=interpolate(sx,tx,tz),interpolate(sz,tx,tz)
qy=interpolate(h,tx,tz)
p=np.column_stack([a.ravel() for a in (qx,qy,qz)])
inv=np.linalg.inv(data['A'])
q=(p-data['B'])@inv
key='DJI_0151.JPG';cam,r=poses[key]
uv=(q-cam)@r.T
uv=uv[:,:2]/uv[:,2,None]
uv=uv*(1-.0367883362648315*np.sum(uv**2,axis=1)[:,None])
uv=uv*3753.505+[2736,1824]
u,v=uv.reshape(N,N,2).transpose(2,0,1)
img=np.asarray(Image.open(base/'Real/model photo/Video'/key))
rgb=img[np.clip(v.astype(int),0,3647),np.clip(u.astype(int),0,5471)].astype('f')
red,green,blue=rgb.transpose(2,0,1)
# Neighbourhood statistics suppress isolated noisy samples. Exclude constructed surfaces.
foliage=np.clip((green-red+1)/19,0,1)*np.clip((green-blue)/18,0,1)
natural=(v>8)&(u>8)&(v<3639)&(u<5463)
ix=(u-2736)/3753*860+640;iz=(v-1824)/3753*860+421.5
paved=((ix>531)&(ix<800)&(iz>361)&(iz<529))|((ix>767)&(ix<933)&(iz>317)&(iz<490))|((ix>572)&(ix<826)&(iz>493)&(iz<625))
steps=(abs(ix-(1053-iz*.735))<33)&(iz<366)
natural&=~(paved|steps|((ix>897)&(ix<980)&(iz<165)))
natural&=((green>blue)&(green>red*1.01))|((tz< -5)&(tz> -18)&(tx<14)&(blue<green*1.28)&(red<green*1.35))
natural&=interpolate(outside,tx,tz)>.5
natural&=interpolate(gap,tx,tz)>1.7
field=np.zeros((N,N,4),'u1')
field[:,:,:3]=np.clip(rgb,0,219).astype('u1')
field[:,:,3]=(gaussian_filter(natural.astype(float),3)*natural*255).astype('u1')
field[~natural]=0
grid=np.stack((np.round(h*100),np.round(blend*10000)),axis=-1).astype('<i2')
payload=grid.tobytes()+field.tobytes()
(env/'surface-20.bin.gz').write_bytes(gzip.compress(payload,compresslevel=6,mtime=0))
rng=np.random.default_rng(140)
cover=[]
for row in range(0,N,11):
 for col in range(0,N,11):
  i=min(N-1,row+rng.integers(10));j=min(N-1,col+rng.integers(10))
  a,b=tx[i,j],tz[i,j]
  if not natural[i,j] or foliage[i,j]<.21 or (-15<a<23 and -9<b<11):continue
  if (-26<a<27 and b< -12) or (-8<a<21 and 8<b<21):continue
  cover.append([round(a,2),round(b,2),round(float(np.clip((171-green[i,j])/80,.18,1)),2)])
(env/'cover-v20.json').write_text(json.dumps(cover,separators=(',',':')))
stats=dict(source='DJI stills only for observed landscape changes',points=len(pts),supported_bins=int(ok.sum()),plane_inliers=int(data['inliers']),depth_maps=20,natural_samples=int(natural.sum()),plants=len(cover),controls=controls.tolist(),limitations='Manual image to model anchors. Filtered views share imagery. Scale and concealed ground inferred. Elevation transitions blend to previous model.')
(out/'terrain-20.json').write_text(json.dumps(stats,indent=2))
print(len(cover),natural.sum())
