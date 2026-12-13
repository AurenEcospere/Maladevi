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

 const {hasCell}=await import("../public/js/clearance.js");
 const spans=(await import("../public/js/clearance-data.js")).default;
 const ids=[];
 const nav=JSON.parse(readFileSync(new URL("../../../output/web-hostinger-release/site/cdn/quest/model.json",import.meta.url))).navigation;
 e.navGrid=nav;
 let before=0,after=0;
 for(let i=-20;i<180;i++)for(let j=20;j<90;j++){
   const x=i/10,z=j/10;
   const h=e._floorHeightAt(x,z);
   if(!Number.isFinite(h))continue;
   after++;
   if(x>17.35||z>8.38-Math.max(0,x-10.1)*.68||(x<=7.42&&z>3.55&&z<6.45))continue;
   if(x<9.55&&z<6.45 && (x>=8.12||z>=5.62)){
     const v=nav.heights[Math.round((z-nav.origin[1])/nav.step)*nav.width+Math.round((x-nav.origin[0])/nav.step)];
     if(!Number.isFinite(v)||Math.abs(v-.0525)>.42)continue;
   }
   before++;
 }
 console.log("SE floor sample",t,before/100,after/100);
 for(let z=9;z>=1;z-=.25){
 let row="";
 for(let x=4;x<18;x+=.25){
 const k=Math.round((x+11)*20)+600*Math.round((z+5)*20);
 const hit=Object.keys(spans).find(id=>hasCell(spans[id],k)&&(e._v2ArchComponents.get(id)?.mesh.visible||e._v2EnvItems.get(id)?.object.visible));
 if(hit&&!ids.includes(hit))ids.push(hit);
 row+=hit?ids.indexOf(hit).toString(16):e._floorHeightAt(x,z)===null?"-":"."
 }
 console.log(z.toFixed(2),row)
 }
 console.log(ids)
}
