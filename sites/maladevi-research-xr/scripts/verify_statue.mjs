import {readFileSync} from "node:fs";
import {gunzipSync} from "node:zlib";
import assert from "node:assert/strict";

const load=name=>readFileSync(new URL("../public/assets/family31/"+name,import.meta.url));
const mesh=gunzipSync(load("sanctum-jina-26-31c.bin"));
const id="arch-sanctum-doorway-rock-ceiling";
const slot=JSON.parse(load("slots.json"))[id];
const mask=gunzipSync(load("mask.bin.gz"));
const n=mesh.readUInt32LE(4),count=mesh.readUInt32LE(8);
assert.equal(n,201344);
assert.equal(slot.count,n);
const first=176450,split=count-48712*3;
for(let i=0;i<count;i++){
  const v=mesh.readUInt32LE(12+n*24+i*4);
  assert.ok(v<n && (v>=first)===(i>=split),"Recheck statue boundary after exporting the sanctum");
  if(v>=first)assert.equal(mask[slot.offset+(v>>3)]&(1<<(v&7)),0,"Statue vertex marked for removal");
}
console.log("Verified 48,712 complete statue triangles and disjoint shell indices.");
