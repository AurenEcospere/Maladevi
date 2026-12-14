"""Run from app folder with usd-core and NumPy. No landscape in either export."""
import sys,json,gzip,struct,zipfile
from pathlib import Path
import numpy as np
sys.path.insert(0,"../../output/timeline-evolution/usdlib")
from pxr import Usd,UsdShade,UsdGeom,Sdf,Vt,Gf
d=Path("public/assets/timeline-v2/architecture")
out=Path("public/assets/temple-ar-29")
out.mkdir(exist_ok=True)
buf=gzip.decompress((d/"orbit-27.bin.gz").read_bytes())
lod=json.loads(buf[:4096].rstrip(b"\0"))
core="foundation-plinth porch-pillars sanctum-doorway-rock-ceiling hall-pillars-and-beams lower-janga-walls balconies-south-north upper-entablature-cornice mandapa-roof-surviving shikhara-surviving-body shikhara-amalaka-kalasa sculptural-reliefs".split()
def part(key):
 name="sanctum-jina-26" if key=="arch-sanctum-doorway-rock-ceiling" else key
 b=gzip.decompress((d/"components"/(name+".mxr.gz")).read_bytes())
 n,m=struct.unpack_from("<II",b,4)
 p=np.frombuffer(b,"<f4",3*n,12).reshape(-1,3)
 if key in lod:
  off,size,count,*_=lod[key];assert count==n
  f=np.frombuffer(buf,"<u4",size,4096+4*off).reshape(-1,3)
 else:f=np.frombuffer(b,"<u4",m,12+24*n).reshape(-1,3)
 q=p[f];a=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
 f=f[np.linalg.norm(a,axis=1)>1e-8]
 idx,inv=np.unique(f,return_inverse=True)
 return p[idx],inv.reshape(-1,3)
def build(era):
 keys=["arch-"+key for key in core]
 if era=="complete":keys+=sorted(f.name.split(".")[0] for f in (d/"components").glob("detach-*.mxr.gz"))
 pts=[];faces=[];offset=0
 for key in keys:
  v,f=part(key);pts.append(v);faces.append(f+offset);offset+=len(v)
 v=np.concatenate(pts);f=np.concatenate(faces).astype("<u4")
 # Floor at y=0, tabletop footprint of 80 cm. Orient entrance toward viewer.
 v=v[:,[2,1,0]].copy();v[:,0]*=-1
 v-=(v.max(0)+v.min(0))/2;v[:,1]-=v[:,1].min();v*=.8/np.ptp(v[:,2])
 q=v[f];norm=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0])
 normals=np.zeros_like(v)
 for i in range(3):np.add.at(normals,f[:,i],norm)
 ln=np.linalg.norm(normals,axis=1);normals[ln<1e-12]=[0,1,0]
 normals/=np.linalg.norm(normals,axis=1)[:,None]
 tint=[.61,.394,.232] if era=="complete" else [.337,.222,.157]
 data=v.tobytes()+normals.tobytes()+f.tobytes()
 gl={"asset":{"version":"2.0","generator":"Maladevi XR / interpretive temple miniature"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"Maladevi "+era}],"buffers":[{"byteLength":len(data)}],"bufferViews":[],"accessors":[],"materials":[{"doubleSided":True,"pbrMetallicRoughness":{"baseColorFactor":tint+[1],"metallicFactor":0,"roughnessFactor":.91}}],"meshes":[{"primitives":[{"attributes":{"POSITION":0,"NORMAL":1},"indices":2,"material":0}]}]}
 off=0
 for i,a in enumerate([v,normals,f]):
  gl["bufferViews"].append(dict(buffer=0,byteOffset=off,byteLength=a.nbytes,target=34963 if i==2 else 34962));off+=a.nbytes
  gl["accessors"].append(dict(bufferView=i,componentType=5125 if i==2 else 5126,count=a.size if i==2 else len(a),type="SCALAR" if i==2 else "VEC3"))
 gl["accessors"][0].update(min=v.min(0).tolist(),max=v.max(0).tolist())
 js=json.dumps(gl,separators=(",",":")).encode();js+=b" "*(-len(js)%4)
 glb=struct.pack("<4sIII4s",b"glTF",2,28+len(js)+len(data),len(js),b"JSON")+js+struct.pack("<I4s",len(data),b"BIN\0")+data
 (out/(era+".glb")).write_bytes(glb)
 src=Path("../../output/timeline-evolution")/(era+".usdc")
 stage=Usd.Stage.CreateNew(str(src.resolve()))
 UsdGeom.SetStageUpAxis(stage,UsdGeom.Tokens.y);UsdGeom.SetStageMetersPerUnit(stage,1)
 root=UsdGeom.Xform.Define(stage,"/Temple");stage.SetDefaultPrim(root.GetPrim())
 mesh=UsdGeom.Mesh.Define(stage,"/Temple/Stone")
 mesh.CreatePointsAttr(Vt.Vec3fArray.FromNumpy(v));mesh.CreateFaceVertexCountsAttr(Vt.IntArray.FromNumpy(np.full(len(f),3,dtype="i")))
 mesh.CreateFaceVertexIndicesAttr(Vt.IntArray.FromNumpy(f.ravel().astype("i")))
 mesh.CreateNormalsAttr(Vt.Vec3fArray.FromNumpy(normals));mesh.SetNormalsInterpolation("vertex")
 mesh.CreateSubdivisionSchemeAttr("none");mesh.CreateDoubleSidedAttr(True)
 mat=UsdShade.Material.Define(stage,"/Temple/Sandstone");shader=UsdShade.Shader.Define(stage,"/Temple/Sandstone/Shader")
 shader.CreateIdAttr("UsdPreviewSurface");shader.CreateInput("diffuseColor",Sdf.ValueTypeNames.Color3f).Set(Gf.Vec3f(*tint))
 shader.CreateInput("roughness",Sdf.ValueTypeNames.Float).Set(.91)
 mat.CreateSurfaceOutput().ConnectToSource(shader.ConnectableAPI(),"surface")
 UsdShade.MaterialBindingAPI.Apply(mesh.GetPrim()).Bind(mat);stage.GetRootLayer().Save()
 usdz=out/(era+".usdz")
 with zipfile.ZipFile(usdz,"w",compression=zipfile.ZIP_STORED) as z:
  info=zipfile.ZipInfo("Temple.usdc");info.extra=struct.pack("<HH",0x1986,19)+bytes(19)
  z.writestr(info,src.read_bytes())
 test=Usd.Stage.Open(str(usdz.resolve()));assert test.GetDefaultPrim() and len(UsdGeom.Mesh.Get(test,"/Temple/Stone").GetPointsAttr().Get())==len(v)
 assert int.from_bytes(glb[8:12],"little")==len(glb) and f.max()<len(v) and np.isfinite(normals).all()
 print(era,len(f),len(glb),usdz.stat().st_size)
for era in ["current","complete"]:build(era)

