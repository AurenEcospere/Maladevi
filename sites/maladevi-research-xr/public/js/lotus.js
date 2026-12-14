import * as THREE from "three";
import {renderOrbit} from "./orbit_lod.js?v=31a";

// Only the completed reconstruction gets the interpretive floral design.
const root="/assets/family31/";
const levels=[1200,6500,36000,190000];
const packs=new Map();
async function fetchPack(group){
  const url=root+group+"-31b.bin";
  for(let attempt=0;attempt<3;attempt++){
    const response=await fetch(url);
    if(response.ok){
      const buf=await response.arrayBuffer();
      const start=4+new DataView(buf).getUint32(0,true);
      const index=JSON.parse(new TextDecoder().decode(buf.slice(4,start)));
      return {buf,start,index};
    }
    if(attempt===2||![429,503].includes(response.status))throw Error(group+" HTTP "+response.status);
    const delay=Number(response.headers.get("Retry-After"))||2**attempt;
    await new Promise(resolve=>setTimeout(resolve,delay*1000));
  }
}
async function bytes(name){
  const group=name===190000?"fine":[36000,"C1","D11","column1","spur1"].includes(name)?"near":"base";
  if(!packs.has(group))packs.set(group,fetchPack(group).catch(err=>{packs.delete(group);throw err}));
  const {buf,start,index}=await packs.get(group);
  const [a,b]=index[name];
  if(!(a>=0&&b>a&&start+b<=buf.byteLength))throw Error("Invalid geometry range");
  let data=buf.slice(start+a,start+b);
  if(new Uint8Array(data)[0]===31 && new Uint8Array(data)[1]===139)
    data=await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
  return data;
}
async function model(level){
  const data=await bytes(levels[level]??level),[n,k]=new Uint32Array(data,0,2);
  const T=n<65536?Uint16Array:Uint32Array, end=8+n*6+k*T.BYTES_PER_ELEMENT;
  if(!n||!k||k%3||end+n*3!==data.byteLength)throw Error("Invalid lotus geometry");
  const g=new THREE.BufferGeometry();
  g.setAttribute("position",new THREE.BufferAttribute(Float32Array.from(new Int16Array(data,8,n*3),x=>x/10000),3));
  g.setAttribute("color",new THREE.BufferAttribute(new Uint8Array(data,end,n*3),3,true));
  // Quantized xyz occupies six bytes. Odd vertex counts can put 32-bit indices off alignment.
  const offset=8+n*6;
  const indices=offset%T.BYTES_PER_ELEMENT ? new T(data.slice(offset,end)) : new T(data,offset,k);
  g.setIndex(new THREE.BufferAttribute(indices,1));
  g.computeVertexNormals();g.computeBoundingSphere();
  return g;
}
function filtered(g,mask,start){
  const src=g.index.array, dst=new src.constructor(src.length);
  let count=0;
  for(let i=0;i<src.length;i+=3){
    const v=src[i];
    // Reduced indices may join components. Reject a triangle if any of
    // its three corners was owned by a retired component.
    const b=src[i+1],c=src[i+2];
    if((mask[start+(v>>3)]&(1<<(v&7)))||
       (mask[start+(b>>3)]&(1<<(b&7)))||
       (mask[start+(c>>3)]&(1<<(c&7))))continue;
    dst[count++]=v;dst[count++]=src[i+1];dst[count++]=src[i+2];
  }
  if(!count||count===src.length)throw Error("Unexpected pillar selection");
  const result=new THREE.BufferGeometry();
  result.attributes=g.attributes;
  result.boundingBox=g.boundingBox;result.boundingSphere=g.boundingSphere;
  result.setIndex(new THREE.BufferAttribute(dst.slice(0,count),1));
  return result;
}
// sculpt_jina.py appends the entire statue after the surviving shell.
// Split by vertex ownership, never by a box through the figure.
const statueStart=176450;
function withoutStatue(g){
  const src=g.index.array,dst=new src.constructor(src.length);
  let n=0;
  for(let i=0;i<src.length;i+=3){
    if(src[i]>=statueStart||src[i+1]>=statueStart||src[i+2]>=statueStart)continue;
    dst[n++]=src[i];dst[n++]=src[i+1];dst[n++]=src[i+2];
  }
  const shell=new THREE.BufferGeometry();
  shell.attributes=g.attributes;shell.boundingSphere=g.boundingSphere;shell.boundingBox=g.boundingBox;
  shell.setIndex(new THREE.BufferAttribute(dst.slice(0,n),1));
  return shell;
}
function prepareStatue(group){
  const src=group.rest, pos=src.attributes.position;
  if(pos.count!==201344)return;
  const indices=src.index.array.subarray(-48712*3);
  if(indices.some(i=>i<statueStart))return;
  const geo=new THREE.BufferGeometry();
  for(const key of ['position','normal']){
    geo.setAttribute(key,new THREE.BufferAttribute(src.attributes[key].array.subarray(statueStart*3),3));
  }
  geo.setIndex(new THREE.BufferAttribute(Uint16Array.from(indices,i=>i-statueStart),1));
  const p=geo.attributes.position,uv=new Float32Array(p.count*2);
  for(let i=0;i<p.count;i++){
    const depth=p.getX(i)+6.36;
    uv[2*i]=.5+1.35*p.getZ(i)+.53*depth;
    uv[2*i+1]=1.35*(p.getY(i)-2.85)+.38*depth;
  }
  geo.setAttribute('uv',new THREE.BufferAttribute(uv,2));
  const mat=new THREE.MeshLambertMaterial({color:0xfff3df,emissive:0x241c14,side:THREE.DoubleSide});
  const m=new THREE.Mesh(geo,mat);
  m.name='Seated Jina · carved sandstone';m.visible=false;m.receiveShadow=true;
  group.shell=withoutStatue(src);group.statue=m;group.mesh.add(m);
}
// Register the modular studies to the existing reconstructed openings.
// The historical shell, floor, devotional image and circulation stay in place.
function addFamily(group,state,key,x,y,z,sx,sy,sz,rotation,range){
  const m=new THREE.Mesh(state.parts.get(key+'0'),state.material);
  m.name='Lotus family '+key;
  m.position.set(x,y,z);m.rotation.y=rotation;m.scale.set(sx,sy,sz);
  m.receiveShadow=true;m.castShadow=group.places[0].m.castShadow;
  m.visible=false;m.updateMatrix();m.matrixAutoUpdate=false;
  group.places.push({m,x,y,z,top:y+sy*(key==='spur'?3.05:1.5),key,range});
}
function engrave(e,p,stone){
  // Carve the ink into the shaft material itself. There is only one depth
  // surface, even at grazing angles or when the geometry changes detail.
  new THREE.TextureLoader().load(root+'EP03.png',map=>{
    const ink=stone.clone();
    ink.name='EP03 inscription';
    ink.onBeforeCompile=shader=>{
      shader.uniforms.ep03={value:map};
      shader.vertexShader='varying vec3 shaftPoint;\n'+shader.vertexShader.replace(
        '#include <begin_vertex>', '#include <begin_vertex>\n shaftPoint=position;');
      shader.fragmentShader='uniform sampler2D ep03; varying vec3 shaftPoint;\n'+shader.fragmentShader.replace(
        '#include <color_fragment>', `#include <color_fragment>
        if(shaftPoint.y>1.431 && shaftPoint.y<1.68){
          vec2 q=vec2(shaftPoint.x,-shaftPoint.z);
          for(int j=0;j<3;j++){
            float a=(2.0*float(j)-5.0)*0.3926990817;
            vec2 normal2=vec2(cos(a),sin(a));
            float u=dot(q,vec2(-normal2.y,normal2.x));
            if(abs(u)<0.039 && dot(q,normal2)>0.198){
              vec2 uvInk=vec2(float(j)*2730.0+1350.0+31000.0*u,8192.0-(1.68-shaftPoint.y)*32200.0)/8192.0;
              diffuseColor.rgb*=1.0-0.82*texture2D(ep03,uvInk).r;
            }
          }
        }`);
    };
    p.ink=ink;p.m.name='Lotus EP03 entrance shaft';e.markDirty();
  },undefined,()=>console.warn('EP03 unavailable'));
}

function updateFamily(e,state,p,d,busy){
  const {key,m,range}=p;
  const high=key+'1';
  const close=d<range && !busy;
  if(close && !state.requested.has(high)){
    state.requested.add(high);
    model(high).then(g=>{state.parts.set(high,g);e.markDirty();})
      .catch(()=>console.warn('Using base detail for '+key));
  }
  m.geometry=(close && state.parts.get(high))||state.parts.get(key+'0');
  m.visible=true;
}

async function prepare(e,state){
  const keys=['C0','D10','column0','spur0'];
  const [layout,data,far,mid,...parts]=await Promise.all([fetch(root+"slots.json").then(r=>r.json()),bytes("mask"),model(0),model(1),...keys.map(model)]);
  state.parts=new Map(keys.map((k,i)=>[k,parts[i]]));
  const mask=new Uint8Array(data);
  const groups=Object.entries(layout).map(([id,{places,count,offset}])=>{
    const mesh=e._v2ArchComponents.get(id)?.mesh,original=mesh?.geometry;
    if(original?.attributes.position.count!==count||offset+Math.ceil(count/8)>mask.length)throw Error("Source changed: "+id);
    return {id,mesh,original,mask,offset,rest:filtered(original,mask,offset),places:places.map(([x,z,y,top,width])=>{
      const m=new THREE.Mesh(mid,state.material);
      m.name="Lotus "+id+" "+x+","+z;
      m.position.set(x,y,z);m.scale.set(width,(top-y)/3.25,width);
      m.castShadow=!e.limitedGpu;m.receiveShadow=true;m.visible=false;
      m.updateMatrix();m.matrixAutoUpdate=false;
      return {m,x,z,y,top,width};
    })};
  });
  const groupFor=prefix=>groups.find(g=>g.id.startsWith('arch-'+prefix));
  const porch=groupFor('porch').places.find(p=>p.x===10.57 && p.z<0);
  engrave(e,porch,state.material);
  addFamily(groupFor('balconies'),state,'C',1.22,3.31,5.36,.88,1.26,.747,-Math.PI/2,8);
  addFamily(groupFor('lower'),state,'D1',3.55,2.025,4.607,1.03,1.25,.335,-Math.PI/2,6);
  const sanctuary=groupFor('sanctum');
  prepareStatue(sanctuary);
  for(const p of sanctuary.places){
    p.key='column';p.range=5;p.m.name='Lotus family column';
    p.m.scale.set(1,(p.top-p.y)/3.05,1);p.m.updateMatrix();
  }
  addFamily(sanctuary,state,'spur',-5.38,1.28,-.70,.77,1.10,.83,0,5);
  for(const group of groups)for(const {m} of group.places)group.mesh.add(m);
  state.trim=e.hallStudy?.getObjectByName("Legacy hall pillar trim");
  state.levels=[far,mid];state.groups=groups;
  e._shadowDirty=true;e.markDirty();
}
function requestLevel(e,s,n){
  if(s.requested.has(n))return;
  s.requested.add(n);
  model(n).then(g=>{s.levels[n]=g;e.markDirty();}).catch(err=>console.warn("Keeping lighter lotus mesh",err));
}
function stress(e,s,xr){
  const now=performance.now(),dt=now-s.last;
  s.last=now;
  if(!xr&&!e._inMotion){s.busy=false;s.avg=0;return false;}
  if(dt>0&&dt<500)s.avg=s.avg ? .9*s.avg+.1*dt : dt;
  if(s.avg>(xr?17:36)){s.busy=true;s.until=now+900;}
  if(now>s.until&&s.avg<(xr?15:28))s.busy=false;
  return s.busy;
}
export function renderTemple(e,t,moving=false){
  const draw=()=>moving?renderOrbit(e):e.renderer.render(e.scene,e.camera);
  const active=e.lotusMedium && t>=.455 && t<.54 && !e._v2StartupInProgress;
  if(!active)return draw();
  if(!e._lotus){
    const state=e._lotus={levels:[],requested:new Set(),last:0,avg:0,until:0,
      material:new THREE.MeshLambertMaterial({vertexColors:true,side:THREE.FrontSide,emissive:0x241b14})};
    prepare(e,state).catch(err=>console.warn("Lotus unavailable, retaining original pillars",err));
  }
  const s=e._lotus;
  if(!s.groups)return draw();
  const xr=e.renderer.xr.isPresenting,limited=e.limitedGpu||xr;
  const cam=xr?e.playerPos:e.camera.position, busy=stress(e,s,xr) || (e.questProfile.leanStereo && (xr ? e._xrCostly || performance.now()<e._walkUntil : e._inMotion));
  const hidden=[];
  s.material.wireframe=!!e._materials.sandstone.wireframe;
  s.material.clippingPlanes=e.sectionEnabled?[e._clipY,e._clipX,e._clipZ]:null;
  s.material.transparent=e.xrayEnabled;
  s.material.opacity=e.xrayEnabled ? .32 : 1;
  s.material.depthWrite=!e.xrayEnabled;
  try{
    if(s.trim?.visible){hidden.push(s.trim);s.trim.visible=false;}
    for(const [id,m] of e.loadedHeroes){
      if(m.visible&&/porch-p[13]|pillar|balcon|interior-hall-sanctum|niche/.test(id)){hidden.push(m);m.visible=false;}
    }
    for(const group of s.groups){
      const {mesh,rest,places}=group;
      const pair=mesh.userData.orbitLod;
      if(limited && pair && !group.fast){
        group.fast=filtered(pair.low,group.mask,group.offset);
      }
      // The distance mesh collapses the Jina's eyes, lips and nimbus.
      // Hysteresis avoids flicker when a visitor pauses near the threshold.
      if(group.statue){
        const distance=Math.hypot(cam.x+6.36,cam.y-2.85,cam.z);
        group.nearStatue=distance<(group.nearStatue?6.3:5.8);
      }
      mesh.geometry=limited && group.fast ? group.fast : rest;
      if(group.statue && (!limited||group.nearStatue)){
        mesh.geometry=mesh.geometry===rest ? group.shell : (group.fastShell??=withoutStatue(group.fast));
        const mat=group.statue.material,map=e._eraUniforms.uFreshDiff.value;
        if(map?.image && mat.map!==map){mat.map=map;mat.needsUpdate=true;}
        mat.wireframe=s.material.wireframe;mat.clippingPlanes=s.material.clippingPlanes;
        mat.transparent=s.material.transparent;mat.opacity=s.material.opacity;mat.depthWrite=s.material.depthWrite;
        group.statue.visible=true;
      }
      if(!mesh.visible)continue;
      for(const p of places){
        const {m,x,z,y,top,width}=p;
        const dy=Math.max(0,y-cam.y,cam.y-top);
        const distance=Math.hypot(cam.x-x,cam.z-z,dy);
        if(p.key){updateFamily(e,s,p,distance,busy);continue;}
        const d=distance/width;
        if(p.ink)m.material=(e.xrayEnabled||e.sectionEnabled||s.material.wireframe)?s.material:p.ink;
        let level=d<3.6?3:d<8?2:d<21?1:0;
        if(limited)level=Math.min(level,busy?1:2);
        if(limited&&d>(busy?3.4:6))level=0;
        if(moving&&!limited)level=Math.min(level,2);
        if(e.ultraPillarDetail===false)level=Math.min(level,2);
        if(level>1)requestLevel(e,s,level);
        while(!s.levels[level])level--;
        m.geometry=s.levels[level];m.visible=true;
      }
    }
    return draw();
  }finally{
    for(const {mesh,original,places,statue} of s.groups){
      if(statue)statue.visible=false;
      mesh.geometry=original;
      for(const {m} of places)m.visible=false;
    }
    for(const m of hidden)m.visible=true;
  }
}
