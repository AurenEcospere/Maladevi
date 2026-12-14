// Run after build_temple_ar.py. Keep the USDZ files at their original density.
import {MeshoptSimplifier as S} from "../../../output/timeline-evolution/drone-v18/meshlib/node_modules/meshoptimizer/index.js";
import fs from "node:fs";
await S.ready;
for(const era of ["current","complete"]){
 const path="public/assets/temple-ar-29/"+era+".glb";
 const b=fs.readFileSync(path),len=b.readUInt32LE(12),g=JSON.parse(b.subarray(20,20+len));
 const [p,n,f]=g.accessors.map((a,i)=>new (i===2?Uint32Array:Float32Array)(b.buffer,b.byteOffset+28+len+g.bufferViews[i].byteOffset,a.count*(i===2?1:3)));
 if(f.length<=285000)continue;
 const [tri,error]=S.simplifySloppy(f,p,3,null,270000,.018);
 if(!tri.length||tri.length>300000)throw Error("AR simplification failed "+tri.length);
 const idx=new Map(),v=[],norm=[];
 for(let i=0;i<tri.length;i++){
   const k=tri[i];
   if(!idx.has(k)){idx.set(k,idx.size);v.push(...p.subarray(3*k,3*k+3));norm.push(...n.subarray(3*k,3*k+3));}
   tri[i]=idx.get(k);
 }
 const chunks=[new Float32Array(v),new Float32Array(norm),tri];
 let offset=0;
 for(let i=0;i<3;i++){
  const a=chunks[i];Object.assign(g.bufferViews[i],{byteOffset:offset,byteLength:a.byteLength});offset+=a.byteLength;
  g.accessors[i].count=i===2?tri.length:idx.size;
 }
 for(let j=0;j<3;j++){
  let lo=Infinity,hi=-Infinity;
  for(let i=j;i<v.length;i+=3){lo=Math.min(lo,v[i]);hi=Math.max(hi,v[i])}
  g.accessors[0].min[j]=lo;g.accessors[0].max[j]=hi;
 }
 g.buffers[0].byteLength=offset;
 const json=JSON.stringify(g),js=Buffer.from(json.padEnd(Math.ceil(json.length/4)*4)),head=Buffer.from(b.subarray(0,20)),bin=Buffer.from(b.subarray(20+len,28+len));
 head.writeUInt32LE(js.length,12);head.writeUInt32LE(28+js.length+offset,8);bin.writeUInt32LE(offset,0);
 fs.writeFileSync(path,Buffer.concat([head,js,bin,...chunks.map(a=>Buffer.from(a.buffer,a.byteOffset,a.byteLength))]));
 console.log(era,tri.length/3,error);
}
