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
for(const t of [.475,1]){
 e.timeline.t=t;e.variantMode=t===1?"evidence":"restored";
 const snap=e.timeline.evaluate(t);
 e._v2ArchComponents=new Map(manifest("architecture").components.map(a=>[a.id,{mesh:{visible:e.timeline.evaluateComponentState(a,snap).visible}}]));
 e._v2EnvItems=new Map(env.geology.map(a=>[a.id,{object:{visible:e.timeline.evaluateEnvironmentItem(a,snap,{vegDensity:1}).visible}}]));
 for(const vp of QUEST_VR_VIEWPOINTS){
   const q=e._safeSpot(vp.x,vp.z);
   console.log(t,vp.id,q);
   assert.ok(q&&Number.isFinite(e._floorHeightAt(q.x,q.z)));
 }
 for(const [x,h] of [[9.32,.0525],[9,.255],[8.7,.46],[8.25,.665],[8.1,.87]])assert.equal(e._floorHeightAt(x,0),h);
 assert.equal(e._sweep(9.5,0,.0525,7.2,0),t===1?null:1.28);
 const axis=[];
 for(let i=-50;i<=140;i++)if(e._floorHeightAt(i/10,0)===null)axis.push(i/10);
 if(t===.475)assert.deepEqual(axis,[]);
 else {
   assert.ok(axis.includes(7.8),"closed present-day grille");
   assert.equal(e._floorHeightAt(3.6,0),1.28);
 }
 for(const [x,z] of [[8.8,3.4],[8.8,5.3],[9,6.1],[4,6.1],[12.35,7.0],[15,4.58]]){
   assert.equal(e._floorHeightAt(x,z),.0525,"paving "+[x,z,t]);
 }
 assert.equal(e._sweep(13,3.4,.0525,8.8,3.4),.0525);
 assert.equal(e._sweep(8.8,3.4,.0525,8.8,6.1),.0525);
 assert.equal(e._sweep(8.8,6.1,.0525,4,6.1),.0525);
 assert.equal(e._sweep(13,3.4,.0525,16.5,6.2),null);
 const {Vector3}=await import("three");
 Object.assign(e,{interactionMode:"walk",yaw:0,playerPos:new Vector3(13,.0525,3.4),
   camera:{position:new Vector3()},_governProximityHeroPacks(){},_updateVisibleInstances(){},markDirty(){}});
 for(const [fwd,side,steps] of [[0,-1,42],[-1,0,27],[0,-1,48]]){
   for(let i=0;i<steps;i++)assert.ok(e.stepWalkDirection(fwd,side,0,.1));
 }
 assert.ok(e.playerPos.distanceTo(new Vector3(4,.0525,6.1))<.0001);
 assert.equal(e._sweep(4,9.8,.0525,-5.5,9.8),.0525);
 assert.equal(e._sweep(4,9.8,.0525,4,14.1),null);
 assert.equal(e._sweep(14,0,.0525,20,0),.0525);
 assert.equal(e._sweep(20,0,.0525,21.3,0),null);
 const mat=new Float32Array(16);mat[0]=1;
 e._walkObstacles=[{x:12,z:1,r2:.45,mesh:{instanceMatrix:{array:mat}},i:0,root:{visible:true}}];
 assert.equal(e._sweep(11,1,.0525,13,1),null);
 assert.equal(e._floorHeightAt(12,1),null);
 e._walkObstacles=[];
 for(const [x,z] of [[-8,11.3],[-4,14.4],[10,14.5],[-6.3,9.8],[12,-4.35],[6,4],[1.83,1.67],[-9,0],[21,0],[5.22,-1.67]])assert.equal(e._floorHeightAt(x,z),null);
 assert.equal(e._sweep(2,0,1.28,2,7),null);
 assert.equal(e._sweep(1,1.67,1.28,2.6,1.67),null);
}

// Compare the actual transformed tread surfaces with locomotion.
const T=await import("three"),{gunzipSync}=await import("node:zlib");
const {fitEntry,entryHeight}=await import("../public/js/entry.js");
const parts=new Map();
for(const id of ["arch-foundation-plinth","arch-porch-pillars","rest-1936-rescued-sculptures","rest-2026-east-grille-frame","rest-2026-grille-mesh-fixtures"]){
 const b=gunzipSync(readFileSync(new URL("../public/assets/timeline-v2/architecture/components/"+id+".mxr.gz",import.meta.url)));
 const n=b.readUInt32LE(4),g=new T.BufferGeometry();
 g.setAttribute("position",new T.BufferAttribute(new Float32Array(b.buffer,b.byteOffset+12,3*n),3));
 g.setIndex(new T.BufferAttribute(new Uint32Array(b.buffer,b.byteOffset+12+24*n,b.readUInt32LE(8)),1));
 parts.set(id,{mesh:new T.Mesh(g,new T.MeshStandardMaterial({side:T.DoubleSide}))});
}
fitEntry({_v2ArchComponents:parts});
const meshes=[...parts.values()].map(o=>o.mesh);
for(const m of meshes)m.updateMatrixWorld();
for(const x of [8,8.3,8.7,9.1])for(const z of [-.5,0,.5]){
 const hit=new T.Raycaster(new T.Vector3(x,1.9,z),new T.Vector3(0,-1,0)).intersectObjects(meshes)[0];
 assert.ok(hit&&Math.abs(hit.point.y-entryHeight(x))<.01,[x,z,hit?.point.y]);
}
console.log("12 tread samples within 1 cm of walk surface");
