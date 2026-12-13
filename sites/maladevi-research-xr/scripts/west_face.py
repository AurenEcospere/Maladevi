"""Sample vertex colours between manually registered fracture lines in DJI_0004."""
from pathlib import Path
from PIL import Image
import numpy as np
root=Path(__file__).resolve().parents[1]
im=np.asarray(Image.open(root.parents[1]/'output/timeline-evolution/survey-audit/video-frames/DJI_0004_f04_t035.6s.jpg'))
out=[]
for j in range(81):
 for i in range(145):
  u=i/144
  x=round(156+u*(262+21*np.clip((j-49)/15,0,1)))
  y=round(np.interp(j,[0,13,26,48,65,80],[809,802,746,629,572,510+8*u]))
  c=im[y-1:y+2,x-1:x+2,:3].mean((0,1))
  if c[1]>c[0]*1.09:c=np.array([90,81,76])
  out.append(c)
(root/'public/assets/timeline-v2/environment/west-face.bin').write_bytes(np.array(out,dtype='u1').tobytes())
