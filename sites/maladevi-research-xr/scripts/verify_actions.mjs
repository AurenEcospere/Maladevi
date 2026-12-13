import assert from "node:assert/strict";
process.env.MALADEVI_TEST_DB="memory";
process.env.MALADEVI_ADMIN_KEY=crypto.randomUUID();
const {server}=await import("../server/server.mjs");
await new Promise(resolve=>server.listen(0,"127.0.0.1",resolve));
const base="http://127.0.0.1:"+server.address().port+"/api/";
const userId="test-visit";
async function post(path,data={},code=200){
 const res=await fetch(base+path,{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({userId,...data})});
 const value=await res.json();
 assert.equal(res.status,code,JSON.stringify(value).slice(0,200));
 return value;
}
try{
 assert.equal((await fetch(base+"gpu/status")).status,403);
 assert.equal((await fetch(base+"gpu/optix-render",{method:"POST"})).status,403);
 assert.equal((await fetch(base+"admin",{headers:{authorization:"Bearer "+process.env.MALADEVI_ADMIN_KEY}})).status,200);
 const boot=await (await fetch(base+"bootstrap?userId="+userId)).json();
 assert.equal(boot.consent.consented,false);
 assert.equal((await post("telemetry")).recorded,false);
 assert.equal((await post("recommend")).personalized,false);
 assert.equal((await post("xai/feedback")).recorded,false);
 await post("consent",{consented:true},409);
 const policyVersion=boot.privacy_policy.version;
 assert.equal((await post("consent",{consented:true,policyVersion})).consent.consented,true);
 assert.equal((await post("telemetry",{events:[{eventType:"dwell",poiId:"gudhamandapa-hall",value:41}]})).recorded,1);
 for(const method of ["SHAP","LIME"]){
   const b=await post("recommend",{method,lang:"hi"});
   assert.equal(b.personalized,true);
   assert.equal(b.recommendations.length,9);
   const r=b.recommendations[0];
   assert.equal(r.xai.method,method);
   assert.match(r.xai.active_explanation,/[\u0900-\u097F]/);
   const key=b.user_features[0].key;
   const f=await post("xai/feedback",{method,poiId:r.poi_id,helpful:true,topFeatures:[key]});
   assert.ok(f.updated_modifiers[key]>0);
 }
 await post("consent",{consented:false,policyVersion});
 assert.equal((await post("telemetry")).recorded,false);
 assert.equal((await post("recommend")).personalized,false);
 console.log("Private baseline, version gate, consent, telemetry, Hindi SHAP and LIME, feedback and opt out passed.");
}finally{server.close();}
