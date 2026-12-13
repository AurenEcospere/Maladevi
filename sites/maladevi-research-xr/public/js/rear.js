// DJI_0010 and DJI_0021. Profile within the current tower bounds. Rib count
// follows the component record. Hidden stone and the exact depth are inferred.
import * as THREE from "three";
import courses from "./west-courses.js?v=22";
export function crown(){
  const rings=[
    [14.478,1.04,0],[14.53,1.11,0],[14.55,1.11,0],[14.56,1.02,0],
    [14.61,1.12,.055],[14.68,1.22,.1],[14.8,1.265,.11],[14.866,1.26,.11],
    [14.88,1.226,.105],[14.896,1.26,.11],[14.99,1.257,.11],[15.09,1.21,.1],
    [15.17,1.07,.085],[15.19,.96,.02],[15.2,.84,0],[15.24,.84,0],
    [15.26,.79,0],[15.31,.6,0],[15.33,.38,0],[15.36,.38,.036],
    [15.4,.39,.038],[15.43,.36,.028],[15.44,.26,0],[15.48,.21,0],
    [15.56,.298,0],[15.68,.344,0],[15.79,.316,0],[15.89,.208,0],
    [15.91,.098,0],[16.02,.067,0],[16.06,.01,0]
  ];
  const pos=[],rgb=[],faces=[],n=288;
  rings.forEach(([y,r,amp],j)=>{
    for(let i=0;i<n;i++){
      const angle=i*Math.PI*2/n;
      const lobe=Math.pow(Math.abs(Math.cos(angle*12)),.52);
      const radius=r+amp*lobe;
      const worn=.5+.24*Math.sin(angle*15+y*22)+.21*Math.sin(i*1.73+j*3.2);
      const seam=j===8?.53:1;
      const shade=seam*(amp>0?.48+.52*lobe:.93);
      const moss=amp>0&&worn>.63?.38:0;
      rgb.push(shade*(.77+.32*worn),shade*(.84+.25*worn+moss),shade*(.91+.27*worn+moss));
      pos.push(-4.9445+radius*Math.cos(angle),y,.0903+radius*Math.sin(angle));
      if(j){
        const a=(j-1)*n+i,b=(j-1)*n+(i+1)%n;
        faces.push(a,a+n,b,b,a+n,b+n);
      }
    }
  });
  const last=(rings.length-1)*n;
  for(let i=1;i<n-1;i++)faces.push(0,i,i+1,last,last+i+1,last+i);
  const geo=new THREE.BufferGeometry();
  geo.setAttribute("position",new THREE.Float32BufferAttribute(pos,3));
  geo.setAttribute("color",new THREE.Float32BufferAttribute(rgb,3));
  geo.setIndex(faces);geo.computeVertexNormals();geo.computeBoundingBox();geo.computeBoundingSphere();
  return geo;
}
export function shapeWest(geo){
  if(geo.attributes.position.count!==240920)throw Error("West course index mismatch");
  const p=geo.attributes.position,colors=new Float32Array(p.array.length).fill(1);
  for(const [x,z,shift,tilt,tone,indices] of courses){
    for(const i of indices){
      const a=p.getX(i)-x,b=p.getZ(i)-z;
      // Preserve the rear contact of each block while altering the exposed face.
      const front=THREE.MathUtils.smoothstep(-a,-.23,.29);
      p.setX(i,p.getX(i)+(tone<.1?.22:front*shift));
      p.setY(i,p.getY(i)+front*b*tilt);
      colors.set([tone*1.12,tone*.85,tone*.88],3*i);
    }
  }
  geo.setAttribute("color",new THREE.BufferAttribute(colors,3));
  geo.computeBoundingSphere();geo.computeBoundingBox();
}
