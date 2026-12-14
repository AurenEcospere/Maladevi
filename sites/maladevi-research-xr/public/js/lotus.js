import * as THREE from "three";
import {renderOrbit} from "./orbit_lod.js?v=30d";

// Only the completed reconstruction gets the interpretive floral design.
const root="/assets/lotus30/";
const levels=[1200,6500,36000,190000];
async function bytes(name){
  const response=await fetch(root+name+".bin.gz");
  if(!response.ok)throw Error(name+" HTTP "+response.status);
  let data=await response.arrayBuffer();
  if(new Uint8Array(data)[0]===31 && new Uint8Array(data)[1]===139)
    data=await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
  return data;
}
async function model(level){
  const data=await bytes(levels[level]),[n,k]=new Uint32Array(data,0,2);
  const T=n<65536?Uint16Array:Uint32Array, end=8+n*6+k*T.BYTES_PER_ELEMENT;
  if(!n||!k||k%3||end+n*3!==data.byteLength)throw Error("Invalid lotus geometry");
  const g=new THREE.BufferGeometry();
  g.setAttribute("position",new THREE.BufferAttribute(Float32Array.from(new Int16Array(data,8,n*3),x=>x/10000),3));
  g.setAttribute("color",new THREE.BufferAttribute(new Uint8Array(data,end,n*3),3,true));
  g.setIndex(new THREE.BufferAttribute(new T(data,8+n*6,k),1));
  g.computeVertexNormals();g.computeBoundingSphere();
  return g;
}
function filtered(g,mask,start){
  const src=g.index.array, dst=new src.constructor(src.length);
  let count=0;
  for(let i=0;i<src.length;i+=3){
    const v=src[i];
    if(mask[start+(v>>3)]&(1<<(v&7)))continue;
    dst[count++]=v;dst[count++]=src[i+1];dst[count++]=src[i+2];
  }
  if(!count||count===src.length)throw Error("Unexpected pillar selection");
  const result=new THREE.BufferGeometry();
  result.attributes=g.attributes;
  result.boundingBox=g.boundingBox;result.boundingSphere=g.boundingSphere;
  result.setIndex(new THREE.BufferAttribute(dst.slice(0,count),1));
  return result;
}
async function prepare(e,state){
  const [layout,data,far,mid]=await Promise.all([fetch(root+"slots.json").then(r=>r.json()),bytes("mask"),model(0),model(1)]);
  const mask=new Uint8Array(data);
  const groups=Object.entries(layout).map(([id,{places,count,offset}])=>{
    const mesh=e._v2ArchComponents.get(id)?.mesh,original=mesh?.geometry;
    if(original?.attributes.position.count!==count||offset+Math.ceil(count/8)>mask.length)throw Error("Source changed: "+id);
    return {mesh,original,mask,offset,rest:filtered(original,mask,offset),places:places.map(([x,z,y,top,width])=>{
      const m=new THREE.Mesh(mid,state.material);
      m.name="Lotus "+id+" "+x+","+z;
      m.position.set(x,y,z);m.scale.set(width,(top-y)/3.25,width);
      m.castShadow=!e.limitedGpu;m.receiveShadow=true;m.visible=false;
      m.updateMatrix();m.matrixAutoUpdate=false;
      return {m,x,z,y,top,width};
    })};
  });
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
      if(m.visible&&/porch-p[13]|pillars|interior-hall-sanctum/.test(id)){hidden.push(m);m.visible=false;}
    }
    for(const group of s.groups){
      const {mesh,rest,places}=group;
      const pair=mesh.userData.orbitLod;
      if(limited && pair && !group.fast){
        group.fast=filtered(pair.low,group.mask,group.offset);
      }
      mesh.geometry=limited && group.fast ? group.fast : rest;
      if(!mesh.visible)continue;
      for(const {m,x,z,y,top,width} of places){
        const dy=Math.max(0,y-cam.y,cam.y-top);
        const d=Math.hypot(cam.x-x,cam.z-z,dy)/width;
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
    for(const {mesh,original,places} of s.groups){
      mesh.geometry=original;
      for(const {m} of places)m.visible=false;
    }
    for(const m of hidden)m.visible=true;
  }
}
