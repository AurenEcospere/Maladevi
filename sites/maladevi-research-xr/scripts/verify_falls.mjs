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

const {createFalls,recess}=await import("../public/js/falls.js");
const {gunzipSync}=await import("node:zlib");
const parts=JSON.parse(gunzipSync(readFileSync(new URL("../public/assets/timeline-v2/architecture/falls-25.json.gz",import.meta.url))));
const sim=createFalls(parts),timeline=new ContinuousTimelineEngine();
const sample=t=>{sim.sample(timeline.evaluate(t));return sim.mesh.count};
assert.equal(sample(.61),0);
assert.ok(sample(.7)>0);
const state=sim.mesh.instanceMatrix.array.slice(0,16*sim.mesh.count);
assert.equal(sample(.85),211);
assert.equal(sample(1),0);
sample(.7);
assert.deepEqual(state,sim.mesh.instanceMatrix.array.slice(0,state.length));
for(const a of manifest("architecture").components.filter(a=>a.id.startsWith("detach-"))){
 const [lo,hi]=a.detachRange;
 const st=timeline.evaluateComponentState(a,timeline.evaluate((lo+hi)/2),true);
 assert.ok(st.visible&&st.detachFrontier===2&&st.fadeAlpha===1&&st.offsetY===0&&st.detachClipMax<a.bounds[4],a.id);
}
timeline.setLayers({asiRestoration:false});assert.equal(sample(1),211);
timeline.setLayers({deterioration:false});assert.equal(sample(.75),0);
assert.equal(recess().attributes.position.count,864);
console.log("211 bodies, reverse playback, retirement, layer switches, opaque course release and recess passed");
