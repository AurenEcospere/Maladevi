import {registerHooks} from "node:module";
import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
const root=new URL("../../maladevi-explore/node_modules/three/",import.meta.url);
registerHooks({resolve(s,c,next){
 if(s==="three"||s.startsWith("three/addons/"))return {shortCircuit:true,url:new URL(s==="three"?"build/three.module.js":s.replace("three/addons/","examples/jsm/"),root).href};
 return next(s,c);
}});
const {MaladeviSceneEngine}=await import("../public/js/scene3d.js");
const {ContinuousTimelineEngine}=await import("../public/js/timeline_engine.js");
const {QUEST_VR_VIEWPOINTS}=await import("../public/js/webxr_quest_controller.js");
const manifest=name=>JSON.parse(readFileSync(new URL("../public/assets/timeline-v2/"+name+"/manifest.json",import.meta.url)));
const env=manifest("environment");
const e=Object.create(MaladeviSceneEngine.prototype);
e.timeline=new ContinuousTimelineEngine();
const T=await import("three"),{gunzipSync}=await import("node:zlib");
const {widenCourt}=await import("../public/js/terrace.js");
const parts=new Map();
for(const id of ["arch-courtyard-paving-original","arch-terrace-revetment-base","rest-1968-asi-5m-retaining-wall"]){
 const b=gunzipSync(readFileSync(new URL("../public/assets/timeline-v2/architecture/components/"+id+".mxr.gz",import.meta.url)));
 const n=b.readUInt32LE(4),g=new T.BufferGeometry();
 g.setAttribute("position",new T.BufferAttribute(new Float32Array(b.buffer,b.byteOffset+12,3*n),3));
 g.setIndex(new T.BufferAttribute(new Uint32Array(b.buffer,b.byteOffset+12+24*n,b.readUInt32LE(8)),1));
 parts.set(id,{mesh:new T.Mesh(g,new T.MeshBasicMaterial({side:T.DoubleSide}))});
}
widenCourt({_v2ArchComponents:parts});
const meshes=[...parts.values()].map(o=>o.mesh);
for(const m of meshes)m.updateMatrixWorld();

for(const x of [-5,0,5,9,10,11,12,13,14,15,16,17,18,19,20,21]){
 const values=[];
 for(const y of [.24,-.3,-1.5,-3,-5,-7]){
 const ray=new T.Raycaster(new T.Vector3(x,y,23),new T.Vector3(0,0,-1));
 values.push(meshes.map(m=>ray.intersectObject(m,false)[0]?.point.z.toFixed(1)||'-').join('/'));
 }
 console.log(x,values.join(' '));
}