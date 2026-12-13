import * as THREE from "three";
// Fractured inner masonry behind the east opening. Depth and courses inferred.
export function recess(){
  const pos=[],colors=[],box=new THREE.BoxGeometry().toNonIndexed().attributes.position;
  const v=new THREE.Vector3(),o=new THREE.Object3D();
  for(let i=0;i<12;i++){
    const y=8.52+i*.298,split=.06+.31*Math.sin(i*17.2);
    for(const side of [-1,1]){
      const outer=side<0?-.62:.74;
      const depth=.43+.19*Math.cos(4*i+side);
      o.position.set(-2.61+depth/2,y,(outer+split)/2);
      o.scale.set(depth,.296,Math.abs(outer-split)-.009);
      o.rotation.set(.038*Math.sin(i+side),.072*Math.cos(i*9),.04*Math.sin(i*7));
      o.updateMatrix();
      const shade=.32+.14*Math.cos(i*17+side);
      for(let k=0;k<box.count;k++){
        v.fromBufferAttribute(box,k).applyMatrix4(o.matrix);
        pos.push(v.x,v.y,v.z);colors.push(shade,shade*.88,shade*.79);
      }
    }
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute("position",new THREE.Float32BufferAttribute(pos,3));
  g.setAttribute("color",new THREE.Float32BufferAttribute(colors,3));
  g.computeVertexNormals();g.computeBoundingSphere();return g;
}
export async function loadFalls(){
  const response=await fetch("/assets/timeline-v2/architecture/falls-25.json.gz",{priority:"low"});
  if(!response.ok)throw Error("Missing fall tracks");
  const bytes=await response.arrayBuffer();
  const data=new Uint8Array(bytes)[0]===31?await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer():bytes;
  const parts=JSON.parse(new TextDecoder().decode(data));
  if(parts.length!==211||parts.some(p=>!p.frames.length||p.frames.length%7||!p.frames.every(Number.isFinite)))throw Error("Invalid fall tracks");
  return parts;
}
export function createFalls(parts,stone){
  const g=new THREE.BoxGeometry(1,1,1,2,2,2),p=g.attributes.position;
  for(let i=0;i<p.count;i++){
    const x=p.getX(i),y=p.getY(i),z=p.getZ(i);
    const cut=Math.abs(x*y*z)>.1?.86+.088*Math.sin(33*x+19*y+11*z):1;
    p.setXYZ(i,x*cut,y*cut,z*cut);
  }
  g.computeVertexNormals();
  const mesh=new THREE.InstancedMesh(g,stone||new THREE.MeshStandardMaterial({roughness:.96}),parts.length);
  mesh.name="Fallen masonry · inferred motion";mesh.frustumCulled=false;mesh.castShadow=mesh.receiveShadow=true;
  mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  mesh.userData.baseMaterial=mesh.material;
  const o=new THREE.Object3D(),q=new THREE.Quaternion(),c=new THREE.Color(),obstacles=[];
  let last;
  function sample(snapshot){
    const {t,layers}=snapshot;
    const key=[t,layers.deterioration,layers.originalArchitecture,layers.asiRestoration].join("/");
    if(key===last)return;
    last=key;
    mesh.count=0;obstacles.length=0;mesh.visible=false;
    if(!layers.deterioration||!layers.originalArchitecture||t<.645||(layers.asiRestoration&&t>=.885))return;
    for(let j=0;j<parts.length;j++){
      const a=parts[j];
      if(a.start>t)break;
      if(layers.asiRestoration&&t>=a.clear)continue;
      const f=a.frames,u=Math.min((t-a.start)*3000,f.length/7-1),i=Math.floor(u)*7,b=Math.min(i+7,f.length-7),r=u%1;
      o.position.fromArray(f,i);
      o.position.x+=(f[b]-f[i])*r;o.position.y+=(f[b+1]-f[i+1])*r;o.position.z+=(f[b+2]-f[i+2])*r;
      o.quaternion.fromArray(f,i+3).normalize().slerp(q.fromArray(f,b+3).normalize(),r);
      o.scale.set(a.w,a.h,a.d);o.updateMatrix();
      mesh.setMatrixAt(mesh.count,o.matrix);
      mesh.setColorAt(mesh.count++,c.setHex([0xdbc7b6,0xe6d5c7,0xb6ab9e,0xf1dfcc,0xc8b6a5][j%5]));
      if(o.position.y<3.3)obstacles.push({x:o.position.x,z:o.position.z,r2:(.22+.5*Math.hypot(a.w,a.d,a.h))**2});
    }
    mesh.visible=mesh.count>0;
    mesh.instanceMatrix.needsUpdate=true;if(mesh.instanceColor)mesh.instanceColor.needsUpdate=true;
  }
  return {mesh,obstacles,sample};
}
