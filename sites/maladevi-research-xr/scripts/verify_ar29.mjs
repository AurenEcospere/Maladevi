import {GLTFLoader} from '../../maladevi-explore/node_modules/three/examples/jsm/loaders/GLTFLoader.js';
import {Box3,Vector3} from '../../maladevi-explore/node_modules/three/build/three.module.js';
import fs from 'node:fs/promises';
import assert from 'node:assert/strict';
for(const era of ["current","complete"]){
 const data=await fs.readFile("public/assets/temple-ar-29/"+era+".glb");
 const {scene}=await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),"");
 const box=new Box3().setFromObject(scene),size=box.getSize(new Vector3());
 assert.ok(Math.abs(box.min.y)<.0001&&Math.abs(size.z-.8)<.001);
 let count=0;
 scene.traverse(m=>{
  if(!m.isMesh)return;
  const g=m.geometry;count+=g.index.count/3;
  for(const i of g.index.array)assert.ok(i<g.attributes.position.count);
  for(const a of [g.attributes.normal,g.attributes.position])assert.ok(a.array.every(Number.isFinite));
 });
 assert.ok(count>0&&count<100000);
 console.log(era,count,size.toArray());
}

