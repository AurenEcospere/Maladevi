"""Drone-only height recovery. Undistorted working images stay outside the viewer."""
from pathlib import Path
import subprocess
base=Path(__file__).resolve().parents[3]
out=base/'output/timeline-evolution/drone-v18'
exe=base/'output/blender-reconstruction/tools/colmap-3.12.6/bin/colmap.exe'
d=out/'dense-site'
d.mkdir(exist_ok=True)
def run(task,*args):
 print(task,flush=True)
 with (d/(task+'.log')).open('w') as f:subprocess.run([exe,task,*args],stdout=f,stderr=subprocess.STDOUT,check=True)
run('image_undistorter','--image_path',base/'Real/model photo/Video','--input_path',out/'sparse/0','--output_path',d,'--max_image_size','1280')
run('model_converter','--input_path',d/'sparse','--output_path',d/'sparse','--output_type','TXT')
ids=[151,152,153,140,141,137,154,155,127,8,9,10,11,12,13,18,19,20,21,22]
cfg=d/'stereo/patch-match.cfg'
cfg.write_text(''.join('DJI_%04d.JPG\n__auto__, 8\n'%i for i in ids))
run('patch_match_stereo','--workspace_path',d,'--PatchMatchStereo.gpu_index','0','--PatchMatchStereo.geom_consistency','0','--PatchMatchStereo.filter','1','--PatchMatchStereo.filter_min_num_consistent','2','--PatchMatchStereo.num_samples','7','--PatchMatchStereo.num_iterations','4','--PatchMatchStereo.cache_size','1')
