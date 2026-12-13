"""Ground existing rock islands. DJI_0127, 0132, 0140 and 0151 show the
southern return drops into forest, not an exposed stack of stone towers.
Outer outcrop height, bedding joints and hidden undersides are estimates."""
import numpy as np, gzip, struct, json, subprocess
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from pathlib import Path
app=Path(__file__).resolve().parents[1]
base=app/'public/assets/timeline-v2/environment'
dest=base/'grounded'
dest.mkdir(exist_ok=True)
script="""
import {readFileSync} from 'node:fs';
import {gunzipSync} from 'node:zlib';
import {fitRidge} from './public/js/ridge.js';
const read=f=>{const b=gunzipSync(readFileSync('public/assets/timeline-v2/'+f+'.mxr.gz'));return new Float32Array(b.buffer,b.byteOffset+12,3*b.readUInt32LE(4))};
const pos=read('environment/gyaraspur-terrain-real');
fitRidge(pos,read('architecture/components/rest-1990-asi-ne-stairs'));
process.stdout.write(Buffer.from(pos.buffer,pos.byteOffset,pos.byteLength));
"""
grid=np.frombuffer(subprocess.check_output(['node','--input-type=module','-e',script],cwd=app),'<f4').reshape(-1,3)
n=int(len(grid)**.5)
axis=grid[:n,0]
def at(x,z):
 i=np.searchsorted(axis,x)-1;j=np.searchsorted(axis,z)-1
 u=(x-axis[i])/(axis[i+1]-axis[i]);v=(z-axis[j])/(axis[j+1]-axis[j])
 k=i+j*n
 return grid[k,1]*(1-np.maximum(u,v))+grid[k+n+1,1]*np.minimum(u,v)+grid[k+np.where(u>v,1,n),1]*abs(u-v)
report={}
for key in ['cliff-strata-west-rock33','cliff-strata-north','slope-outcrops-scree']:
 filename=key+'.mxr.gz'
 b=bytearray(gzip.open(base/filename).read())
 n0,m=struct.unpack_from('<II',b,4)
 p=np.frombuffer(b,'<f4',3*n0,12).reshape(-1,3)
 normals=np.frombuffer(b,'<f4',3*n0,12+12*n0).reshape(-1,3)
 f=np.frombuffer(b,'<i4',m,12+24*n0).reshape(-1,3)
 pts,inv=np.unique(np.round(p,4),axis=0,return_inverse=True)
 t=inv.ravel()[f]
 num,group=connected_components(coo_matrix((np.ones(len(t)*3),(t.ravel(),t[:,[1,2,0]].ravel())),shape=(len(pts),len(pts))),directed=False)
 labels=group[inv.ravel()]
 before=after=0
 for i in range(num):
  select=labels==i
  q=p[select].copy()
  x,y,z=q.T
  floor=at(x,z)
  before+=int((y-floor).min()>.01)
  # Keep the junction clear of temple geometry. Deform welded points identically.
  strength=np.clip(np.maximum(-z-5,-x-10)/3,0,1)
  if 'scree' in key:strength[:]=.6
  x+=strength*(.25*np.sin(z*2.3+y*.72)+.11*np.sin(y*5+x*1.3))
  z+=strength*(.23*np.cos(x*2.6+y*.44)+.13*np.sin(x*4+y*2))
  floor=at(x,z)
  bottom=y.min();h=max(.1,np.ptp(y))
  fraction=(y-bottom)/h
  y+=strength*(.14*np.sin(x*2-z*.73)+.09*np.cos(z*5+x))
  if 'west' in key and x.mean()<-13:
   forest=np.clip((z.mean()+3.5)/7,0,1)
   y-=forest*max(0,np.median(y-floor)-.26*h)
  # Lower the skirt below the actual grid surface, with a tapered transition.
  y-=np.maximum(0,y-floor+.19)*np.clip(1-fraction/.42,0,1)**2
  after+=int((y-floor).min()>.001)
  p[select]=q
 tri=p[f];normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
 normal*=np.where((normal*normals[f[:,0]]).sum(1)<0,-1,1)[:,None]
 result=np.zeros_like(normals)
 for j in range(3):np.add.at(result,f[:,j],normal)
 length=np.linalg.norm(result,axis=1)
 valid=length>1.e-8
 normals[valid]=result[valid]/length[valid,None]
 assert after==0 and np.isfinite(p).all()
 (dest/filename).write_bytes(gzip.compress(bytes(b),compresslevel=7,mtime=0))
 report[key]=dict(islands=int(num),entirely_above_grid_before=before,entirely_above_grid_after=after,bounds=[*map(float,p.min(0)),*map(float,p.max(0))])
 print(key,num,before,after)
(app.parents[1]/'output/timeline-evolution/drone-v18/grounding.json').write_text(json.dumps(report,indent=2))
