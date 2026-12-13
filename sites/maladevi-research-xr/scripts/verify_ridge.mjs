import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {gunzipSync} from "node:zlib";
import {fitRidge} from "../public/js/ridge.js";
const read = file => readFileSync(new URL("../public/assets/timeline-v2/"+file, import.meta.url));
const mesh = file => {
  const bytes=gunzipSync(read(file+".mxr.gz"));
  return new Float32Array(bytes.buffer,bytes.byteOffset+12,bytes.readUInt32LE(4)*3);
};
const bin=read("architecture/cavity-v17.bin");
const start=4+bin.readUInt32LE(0);
const ranges=JSON.parse(bin.toString("utf8",4,start));
let size=0;
for (const [id,[offset,count]] of Object.entries(ranges)) {
  assert.equal(offset,size);
  assert.equal(mesh("architecture/components/"+id).length, count*3);
  const data=bin.subarray(start+offset,start+offset+count);
  assert.ok(data.some(v=>v>60) && data.some(v=>v<25), id);
  size+=count;
}
assert.equal(start+size,bin.length);
console.log(Object.keys(ranges).length,"components,",size,"cavity samples");
const grid=mesh("environment/gyaraspur-terrain-real");
const before=grid.slice();
const stair=mesh("architecture/components/rest-1990-asi-ne-stairs");
const change=fitRidge(grid,stair);
let changed=0;
for(let i=0;i<grid.length;i+=3){
  const [x,y,z]=grid.subarray(i,i+3);
  assert.ok(Number.isFinite(y));
  if(y===before[i+1]) continue;
  assert.ok(x>=-17 && x<=46 && z>=-37 && z<=6);
  assert.ok(z < -5 || x>18.2);
  assert.ok(Math.abs(change(x,z)-(y-before[i+1]))<.0001);
  changed++;
}
assert.ok(changed>100);
console.log(changed,"modified grid points");
function sample(g,x,z){
 const n=Math.sqrt(g.length/3);
 let i=0,j=0;
 while(g[3*(i+1)]<x)i++;
 while(g[3*n*(j+1)+2]<z)j++;
 const k=(i+n*j)*3;
 const u=(x-g[k])/(g[k+3]-g[k]),v=(z-g[k+2])/(g[k+3*n+2]-g[k+2]);
 return g[k+1]*(1-Math.max(u,v))+g[k+3*n+4]*Math.min(u,v)+g[k+1+(u>v?3:3*n)]*Math.abs(u-v);
}
for(const g of [before,grid]){
 let gaps=0,buried=0;
 for(let k=0;k<38;k++){
  const vs=stair.slice(k*1836,(k+1)*1836);
  const [x,base,z]=[0,1,2].map(axis=>{
   const a=vs.filter((_,i)=>i%3===axis);
   return axis===1 ? Math.min(...a) : (Math.min(...a)+Math.max(...a))/2;
  });
  const h=sample(g,x,z);
  if(h<base)gaps++;
  if(h>=base+1.65)buried++;
 }
 console.log({gaps,buried,shelf:sample(g,0,-12.58),plateau:sample(g,0,-30)});
 if(g===grid)assert.equal(gaps+buried,0);
}
