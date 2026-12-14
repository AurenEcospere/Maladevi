import {registerHooks} from "node:module";
import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
const root=new URL("../../maladevi-explore/node_modules/three/",import.meta.url);
registerHooks({resolve(s,c,next){
 if(s==="three"||s.startsWith("three/addons/"))return {shortCircuit:true,url:new URL(s==="three"?"build/three.module.js":s.replace("three/addons/","examples/jsm/"),root).href};
 return next(s,c);
}});
import {gunzipSync} from "node:zlib";
import {fitRidge} from "../public/js/ridge.js";
const THREE=await import("three");
const {surfaceSampler,rebuildSite}=await import("../public/js/site.js");
const read=file=>gunzipSync(readFileSync(new URL("../public/assets/timeline-v2/environment/"+file,import.meta.url)));
function mesh(id){
  const b=read(id+".mxr.gz"),n=b.readUInt32LE(4);
  const g=new THREE.BufferGeometry();
  g.setAttribute("position",new THREE.BufferAttribute(new Float32Array(b.buffer,b.byteOffset+12,n*3),3));
  g.setIndex(new THREE.BufferAttribute(new Uint32Array(b.buffer,b.byteOffset+12+24*n,b.readUInt32LE(8)),1));
  return new THREE.Mesh(g);
}
for(const mobile of [false,true]){
  const env=new Map(),carrier=new THREE.Group();
  const e={_v2EnvItems:env,_v2ArchComponents:new Map([["rest-1968-asi-5m-retaining-wall",{mesh:carrier}]]),
    _envUniforms:{uTerrainNormal:{},uFieldAvailable:{}},questProfile:{isQuestOrMobileXr:mobile},
    _applyContinuousStateForRender(){},markDirty(){},timeline:{t:1}};
  const land=mesh("gyaraspur-terrain-real"),s=mesh("grounded/rest-1990-asi-ne-stairs").geometry.attributes.position.array;
  e._v2ArchComponents.set("rest-1990-asi-ne-stairs",{mesh:mesh("grounded/rest-1990-asi-ne-stairs")});
  const flight=e._v2ArchComponents.get("rest-1990-asi-ne-stairs").mesh;
  const rails=mesh("grounded/rest-1992-asi-gi-railings");
  e._v2ArchComponents.set("rest-1992-asi-gi-railings",{mesh:rails});
  (await import("../public/js/arrival.js")).fitFlight(e);
  const low=gunzipSync(readFileSync(new URL("../public/assets/timeline-v2/architecture/orbit-27.bin.gz",import.meta.url)));
  const meta=JSON.parse(low.subarray(0,4096).toString().replace(/\0+$/,""));
  (await import("../public/js/orbit_lod.js")).prepareOrbit(e,{b:low.buffer.slice(low.byteOffset,low.byteOffset+low.length),meta});
  assert.ok(!rails.userData.orbitLod && !flight.userData.orbitLod);
  s.set(flight.geometry.attributes.position.array);
  assert.ok(rails.children[0].instanceMatrix.array.every(Number.isFinite));
  let last=-.01;
  for(let i=0;i<38;i++){
    const y=new THREE.Box3().setFromArray(s.subarray(i*1836,(i+1)*1836)).max.y-.24;
    assert.ok(y-last<.29 && y>=last-1e-5);
    last=y;
  }
  fitRidge(land.geometry.attributes.position.array,s);
  env.set("gyaraspur-terrain-real",{meshes:[land]});
  const rocks=["cliff-strata-north","cliff-strata-west-rock33","slope-outcrops-scree"].map(id=>{
    const m=mesh("grounded/"+id);
    env.set(id,{meshes:[m]});
    const p=m.geometry.attributes.position.array,indices=m.geometry.index.array;
    const parent=Int32Array.from({length:p.length/3},(_,i)=>i),seen=new Map();
    function root(i){while(parent[i]!==i)i=parent[i]=parent[parent[i]];return i;}
    for(let i=0;i<parent.length;i++){
      const key=[0,1,2].map(k=>Math.round(p[3*i+k]*1e4)).join(",");
      if(seen.has(key))parent[i]=seen.get(key);else seen.set(key,i);
    }
    for(let i=0;i<indices.length;i+=3)for(let j=1;j<3;j++)parent[root(indices[i+j])]=root(indices[i]);
    return {p,parent,root,id};
  });
  for(const id of ["arch-terrace-revetment-base","arch-courtyard-paving-original"]){
    e._v2ArchComponents.set(id,{mesh:new THREE.Mesh(),spec:{}});
  }
  const bytes=read("surface-20.bin.gz");
  rebuildSite(e,bytes.buffer.slice(bytes.byteOffset,bytes.byteOffset+bytes.length));
  const shelf=env.get("cliff-strata-west-rock33").meshes[0].getObjectByName("Southwest bedrock");
  shelf.geometry.computeBoundingBox();assert.ok(shelf.geometry.boundingBox.max.y<10);
  for(let x=-15;x< -9.4;x+=.45)for(let y=2;y<=7.6;y+=.55){
    const hit=new THREE.Raycaster(new THREE.Vector3(x,y,8),new THREE.Vector3(0,0,-1)).intersectObject(shelf)[0];
    assert.ok(hit && hit.distance<7.3 && hit.distance>3.6);
  }
  const at=surfaceSampler(land.geometry.attributes.position.array);
  for(const [x,z,h] of [[27,-20.3,9.82],[30,-24,10.8],[28,-31,12.7],[25,-36,14],[21,-41,15.5]]){
    const depth=h-at(x,z);
    assert.ok(depth>-.06 && depth<.44,"exit pavement outside support at "+[x,z,depth]);
  }
  const early=e._v2ArchComponents.get("arch-courtyard-paving-original").mesh;
  const centres=flight.geometry.userData.centres;
  const path=centres.flatMap((v,i)=>i+1===centres.length?[v]:[v,v.clone().lerp(centres[i+1],.5)]);
  path.push(...(await import("../public/js/arrival.js")).track);
  for(const c of path){
    const ray=new THREE.Raycaster(new THREE.Vector3(c.x,c.y+.45,c.z),new THREE.Vector3(0,-1,0));
    const hit=ray.intersectObject(early)[0];
    assert.ok(hit && Math.abs(hit.point.y-c.y)<.03,"missing original approach at "+c.toArray());
    assert.ok(at(c.x,c.z)<c.y+.06,"buried approach at "+c.toArray());
  }
  if(process.env.PROFILE_BENCH&&!mobile)for(let z=-6;z>=-26;z-=2)console.log(z,Array.from({length:13},(_,i)=>+at(-4+i*2,z).toFixed(1)).join(" "));
  if(process.env.PROFILE_EXIT&&!mobile)for(let z=-17;z>=-31;z-=2)console.log(z,Array.from({length:9},(_,i)=>+at(19+i*2,z).toFixed(1)).join(" "));
  if(process.env.WRITE_ROCK_POS && !mobile){
    const {writeFileSync}=await import("node:fs");
    for(const {p,id} of rocks)writeFileSync(new URL("../../../output/timeline-evolution/drone-v18/"+id+".xyz",import.meta.url),Buffer.from(p.buffer,p.byteOffset,p.byteLength));
  }
  let count=0,air=0;
  for(const {p,parent,root,id} of rocks){
    const gaps=new Map();
    for(let i=0;i<parent.length;i++){
      const r=root(i);
      gaps.set(r,Math.min(gaps.get(r)??Infinity,p[i*3+1]-at(p[i*3],p[i*3+2])));
    }
    count+=gaps.size;
    air+=[...gaps.values()].filter(v=>!(v<=.001)).length;
  }
  const facing=carrier.children[0];
  assert.ok(facing.count<=facing.instanceMatrix.count);
  assert.ok(facing.instanceMatrix.array.every(Number.isFinite));
  for(const y of [-.35,-1.25,-2.5,-3.4]){
    for(const x of [10,11.1,12,12.9,13.8,15.5,18.5]){
      const hit=new THREE.Raycaster(new THREE.Vector3(x,y,17),new THREE.Vector3(0,0,-1)).intersectObject(facing)[0];
      assert.ok(hit && hit.point.z>4,"corner opening "+[x,y]);
    }
  }
  const depths=[];
  for(let k=0;k<38;k++){
    const box=new THREE.Box3().setFromArray(s.subarray(k*s.length/38,(k+1)*s.length/38));
    const {x,z}=box.getCenter(new THREE.Vector3());
    depths.push(at(x,z)-box.min.y);
    assert.ok(at(x,z)<box.max.y,"Buried step "+k);
  }
  console.log({mobile,count,air,min:Math.min(...depths),max:Math.max(...depths),blocks:carrier.children[0].count});
  if(air||count!==230||Math.min(...depths)<0||Math.max(...depths)>1.65)process.exitCode=1;
}
