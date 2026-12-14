import * as THREE from "three";
export const terraceEdge=[[-6.3,14.15],[10,14.15],[11.95,12.54],[14.52,6.32],[21.56,4.62],[21.56,-1.9]];
export const restoredEdge=[[-6.3,6.12],...terraceEdge,[19.05,-4.34]];
export function nearRestoredEdge(x,z){
  for(let i=1;i<restoredEdge.length;i++){
    const [a,b]=restoredEdge[i-1],dx=restoredEdge[i][0]-a,dz=restoredEdge[i][1]-b;
    const t=Math.min(1,Math.max(0,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)));
    if((x-a-dx*t)**2+(z-b-dz*t)**2<.52**2)return true;
  }
  return false;
}
// Estimated extensions in scene metres. Hold the NE stairs and south return fixed.
function east(z){return 3.2*Math.max(0,Math.min(1,(z+5)/3,(8-z)/3));}
// DJI_0004 at 24.7s. The return meets the tower bay before the cliff.
const retreat=z=>4.15*Math.max(0,Math.min(1,(z-4.5)/1.35));
export function originalX(x,z){
  if(x<0)return x/(1-retreat(z)/10.6);
  const d=east(z);
  if(x<=14)return x;
  return x>=17.6+d?x-d:14+(x-14)*3.6/(3.6+d);
}
export function extension(x){
  return 5.08*Math.max(0,Math.min(1,(14-x)/4,(x+13)/2.4));
}
export function originalZ(x,z){
  const d=extension(x);
  if(z<=5.8)return z;
  return z>=8.4+d?z-d:5.8+(z-5.8)*2.6/(2.6+d);
}
export function widenCourt(engine){
  for(const id of ["arch-courtyard-paving-original","arch-terrace-revetment-base","rest-1968-asi-5m-retaining-wall"]){
    const g=engine._v2ArchComponents.get(id)?.mesh?.geometry;
    if(!g || g.userData.widened)continue;
    if(id==="rest-1968-asi-5m-retaining-wall"){
      const wall=engine._v2ArchComponents.get(id).mesh;
      const cap=new THREE.InstancedMesh(new THREE.BoxGeometry(.36,.16,.69),new THREE.MeshStandardMaterial({color:0x998473,roughness:.98}),33);
      const obj=new THREE.Object3D();
      for(let i=0;i<33;i++){
        obj.position.set(-6.18,.08+.16*Math.floor(i/11),6.41+.70*(i%11));
        obj.rotation.y=.012*Math.sin(i*8);obj.updateMatrix();cap.setMatrixAt(i,obj.matrix);
      }
      cap.name="South terrace west return (estimated)";cap.receiveShadow=cap.castShadow=true;wall.add(cap);
    }
    const p=g.attributes.position;
    for(let i=0;i<p.count;i++){
      const z=p.getZ(i),x=p.getX(i);
      if(x<0)p.setX(i,x*(1-retreat(z)/10.6));
      if(x>14)p.setX(i,x+east(z)*Math.min(1,(x-14)/3.6));
      if(z>5.8)p.setZ(i,z+extension(p.getX(i))*Math.min(1,(z-5.8)/2.6));
    }
    p.needsUpdate=true;g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
    g.userData.widened=true;
  }
}
