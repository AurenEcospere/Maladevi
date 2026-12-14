from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parents[1]/'public/assets/family31'
for group,names in dict(base='1200 6500 C0 D10 column0 spur0 mask',near='36000 C1 D11 column1 spur1',fine='190000').items():
 data=bytearray()
 index={}
 for name in names.split():
  raw=(root/(name+'.bin.gz')).read_bytes()
  index[name]=[len(data),len(data)+len(raw)]
  data.extend(raw)
 header=json.dumps(index).encode()
 blob=len(header).to_bytes(4,'little')+header+data
 path=root/(group+'-31b.bin')
 path.write_bytes(blob)
 check=path.read_bytes()[4+len(header):]
 for name,(a,b) in index.items():assert check[a:b]==(root/(name+'.bin.gz')).read_bytes()
 print(path.name,len(blob),hashlib.sha256(blob).hexdigest())

# These later revisions are absent from the original landscape bundles.
timeline=root.parent/'timeline-v2'
for mesh in [timeline/'architecture/components/sanctum-jina-26.mxr.gz',*(timeline/'environment/grounded').glob('*.mxr.gz')]:
 out=root/(mesh.name.removesuffix('.mxr.gz')+'-31c.bin')
 out.write_bytes(mesh.read_bytes())
 assert out.read_bytes()==mesh.read_bytes()
for rel in ('quest30b/quest','timeline-v2/architecture/orbit-27','timeline-v2/environment/rock-colour-21','timeline-v2/environment/surface-20','relief29/collar','relief29/tower'):
 src=root.parent/(rel+'.bin.gz')
 out=root/(Path(rel).name+'-31c.bin')
 out.write_bytes(src.read_bytes())
 assert out.read_bytes()==src.read_bytes()
src=timeline/'architecture/falls-25.json.gz'
out=root/'falls-31c.bin'
out.write_bytes(src.read_bytes())
assert out.read_bytes()==src.read_bytes()
