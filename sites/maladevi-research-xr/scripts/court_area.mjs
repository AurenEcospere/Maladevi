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
const steps=gunzipSync(readFileSync(new URL("../public/assets/timeline-v2/environment/grounded/rest-1990-asi-ne-stairs.mxr.gz",import.meta.url)));
const g=new T.BufferGeometry();
g.setAttribute("position",new T.BufferAttribute(new Float32Array(steps.buffer,steps.byteOffset+12,steps.readUInt32LE(4)*3),3));
parts.set("rest-1990-asi-ne-stairs",{mesh:new T.Mesh(g)});
for(const part of parts.values())part.spec={};
const site={_v2ArchComponents:parts};
(await import("../public/js/arrival.js")).fitFlight(site);
(await import("../public/js/restored-court.js")).restoreCourt(site,()=>-5);
const meshes=[...parts.values()].map(o=>o.mesh);
for(const m of meshes)m.updateMatrixWorld();
for(const t of [.475,1]){
 e.timeline.t=t;e.variantMode=t===1?"evidence":"restored";
 const snap=e.timeline.evaluate(t);
 e._v2ArchComponents=new Map(manifest("architecture").components.map(a=>[a.id,{mesh:{visible:e.timeline.evaluateComponentState(a,snap).visible}}]));
 e._v2EnvItems=new Map(env.geology.map(a=>[a.id,{object:{visible:e.timeline.evaluateEnvironmentItem(a,snap,{vegDensity:1}).visible}}]));

 for(const [key,part] of parts){
   part.mesh.visible=e._v2ArchComponents.get(key).mesh.visible;
   e._v2ArchComponents.set(key,part);
 }
 const active=meshes.filter(o=>o.visible);
 const {hasCell}=await import("../public/js/clearance.js");
 const spans=(await import("../public/js/clearance-data.js")).default;
 const ids=[];
 const nav=JSON.parse(readFileSync(new URL("../../../output/web-hostinger-release/site/cdn/quest/model.json",import.meta.url))).navigation;
 e.navGrid=nav;

 let count=0;
 for(let i=-100;i<=220;i++)for(let j=56;j<=170;j++){
   if(e._floorHeightAt(i/10,j/10)===.0525)count++;
 }
 const before=t===1?89.63:95.82;
 const gain=count/100/before-1;
 console.log("active",t,count/100,gain);
 assert.ok(gain>.30&&gain<.40);
 let missed=[],tested=0;
 for(let x=-5.5;x<=11;x+=1)for(let z=7;z<13.5;z+=1){
  if(e._floorHeightAt(x,z)!==.0525)continue;
  const ray=new T.Raycaster(new T.Vector3(x,.45,z),new T.Vector3(0,-1,0),0,.55);
  tested++;
  if(!ray.intersectObjects(active).length)missed.push([x,z]);
 }
 if(t===.475)for(let x=11;x<=21;x+=.25)for(let z=-3.5;z<12.5;z+=.25){
   if(e._floorHeightAt(x,z)!==.0525)continue;
   const ray=new T.Raycaster(new T.Vector3(x,.45,z),new T.Vector3(0,-1,0),0,.55);
   tested++;
   if(!ray.intersectObject(parts.get("arch-courtyard-paving-original").mesh).length)missed.push([x,z]);
 }
 console.log(t,count/100,gain,tested,missed);
 assert.equal(missed.length,0);
}
