"""Reconstruct a separate research candidate using only original DJI stills."""
from pathlib import Path
import json, subprocess, sqlite3
base = Path(__file__).resolve().parents[3]
out = base/'output/timeline-evolution/drone-v18'
out.mkdir(exist_ok=True)
exe = base/'output/blender-reconstruction/tools/colmap-3.12.6/bin/colmap.exe'
img = base/'Real/model photo/Video'
db=out/'drone.db'
photos = json.loads((base/'output/timeline-evolution/survey-audit/raw-inventory.json').read_text(encoding='utf8'))['photos']
names=[p['filename'] for p in photos if p.get('dji_xmp') and p['dji_xmp']['AbsoluteAltitude']>535 and p['dji_xmp']['GimbalPitchDegree']<-14]
(out/'source-list.txt').write_text('\n'.join(names)+'\n')
def run(task, *args):
    print(task, flush=True)
    with (out/(task+'.log')).open('w') as f:
        subprocess.run([exe,task,*args],check=True,stdout=f,stderr=subprocess.STDOUT)
if not db.exists():
    run('feature_extractor','--database_path',db,'--image_path',img,'--image_list_path',out/'source-list.txt','--ImageReader.single_camera','1','--SiftExtraction.max_image_size','2304','--SiftExtraction.max_num_features','7200','--SiftExtraction.use_gpu','0','--SiftExtraction.num_threads','4')
with sqlite3.connect(db) as sql:
    found={row[0] for row in sql.execute('SELECT name FROM images JOIN keypoints USING(image_id) WHERE rows>0')}
    assert found==set(names),set(names)-found
print(len(names),'images with keypoints',flush=True)
run('exhaustive_matcher','--database_path',db,'--SiftMatching.use_gpu','1','--SiftMatching.max_num_matches','8192')
sparse=out/'sparse'
sparse.mkdir(exist_ok=True)
run('mapper','--database_path',db,'--image_path',img,'--output_path',sparse,'--Mapper.num_threads','5')
for sub in sparse.iterdir():
    if sub.is_dir():
        run('model_converter','--input_path',sub,'--output_path',sub,'--output_type','TXT')
        print((sub/'images.txt').read_text().splitlines()[3])
