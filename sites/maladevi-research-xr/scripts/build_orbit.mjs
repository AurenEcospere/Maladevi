import {MeshoptSimplifier as S} from "../../../output/timeline-evolution/drone-v18/meshlib/node_modules/meshoptimizer/index.js";
import fs from "node:fs";
import {gunzipSync,gzipSync} from "node:zlib";
await S.ready;
const base="public/assets/timeline-v2/",meta={},buffers=[];
let offset=0,total=0;
for(const file of fs.readdirSync(base+"architecture/components")){
 if(!file.endsWith(".mxr.gz") || file==="arch-sanctum-doorway-rock-ceiling.mxr.gz")continue;
 const b=gunzipSync(fs.readFileSync(base+"architecture/components/"+file)),n=b.readUInt32LE(4),size=b.readUInt32LE(8);
 if(size<12000)continue;
 const p=new Float32Array(b.buffer,b.byteOffset+12,n*3),idx=new Uint32Array(b.buffer,b.byteOffset+12+n*24,size);
 const [low,error]=S.simplifySloppy(idx,p,3,null,Math.max(1500,Math.floor(size*.018)*3),.009);
 if(!low.length||low.length>=size)continue;
 const nor=new Float32Array(b.buffer,b.byteOffset+12+12*n,n*3);
 for(let i=0;i<low.length;i+=3){
   const a=low[i]*3,b=low[i+1]*3,c=low[i+2]*3;
   const dx=p[b]-p[a],dy=p[b+1]-p[a+1],dz=p[b+2]-p[a+2],ex=p[c]-p[a],ey=p[c+1]-p[a+1],ez=p[c+2]-p[a+2];
   if((dy*ez-dz*ey)*nor[a]+(dz*ex-dx*ez)*nor[a+1]+(dx*ey-dy*ex)*nor[a+2]<0)[low[i+1],low[i+2]]=[low[i+2],low[i+1]];
 }
 const id=file==="sanctum-jina-26.mxr.gz"?"arch-sanctum-doorway-rock-ceiling":file.split(".")[0];
 meta[id]=[offset,low.length,n,error];
 offset+=low.length;total+=size;
 buffers.push(Buffer.from(low.buffer,low.byteOffset,low.byteLength));
}
for(const file of fs.readdirSync(base+"environment/veg")){
 if(!file.endsWith("bark.mxri.gz")||!file.startsWith("hill-"))continue;
 const b=gunzipSync(fs.readFileSync(base+"environment/veg/"+file)),n=b.readUInt32LE(4),size=b.readUInt32LE(8);
 const p=new Float32Array(b.buffer,b.byteOffset+20,n*3),idx=new Uint32Array(b.buffer,b.byteOffset+20+n*24,size);
 const [low,error]=S.simplifySloppy(idx,p,3,null,Math.floor(size*.04)*3,.06);
 if(!low.length||low.length>=size)continue;
 meta[file.split(".")[0]]=[offset,low.length,n,error];
 offset+=low.length;total+=size;
 buffers.push(Buffer.from(low.buffer,low.byteOffset,low.byteLength));
}
const json=Buffer.from(JSON.stringify(meta).padEnd(4096)),result=gzipSync(Buffer.concat([json,...buffers]));
if(json.length!==4096)throw Error("overflow");
fs.writeFileSync(base+"architecture/orbit-27.bin.gz",result);
console.log(Object.keys(meta).length,total/3,offset/3,result.length);
