import * as THREE from "three";
export async function loadOrbit(){
  const res=await fetch("/assets/timeline-v2/architecture/orbit-27.bin.gz?v=27b",{priority:"low"});
  if(!res.ok)throw Error("Orbit indices unavailable");
  let b=await res.arrayBuffer();
  if(new Uint8Array(b)[0]===31)b=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
  return {b,meta:JSON.parse(new TextDecoder().decode(new Uint8Array(b,0,4096)))};
}
function reduced(mesh,index){
  const g=mesh.geometry,l=new THREE.BufferGeometry();
  // Share original attributes, including the late cavity bake.
  l.attributes=g.attributes;l.boundingSphere=g.boundingSphere;l.boundingBox=g.boundingBox;
  l.setIndex(new THREE.BufferAttribute(index,1));
  g.computeBoundingSphere();
  mesh.userData.orbitLod={low:l,high:g};
}
export function prepareOrbit(engine,{b,meta}){
  for(const [id,[offset,length,n]] of Object.entries(meta)){
    if(id.startsWith("hill-")){
      for(const m of engine._v2EnvItems.get(id)?.meshes||[]){
        if(m.geometry.attributes.position.count===n)reduced(m,new Uint32Array(b,4096+4*offset,length));
      }
      continue;
    }
    const mesh=engine._v2ArchComponents.get(id)?.mesh;
    // Coarse triangles cross the bent terrace and expose gaps while orbiting.
    // The replacement flight has its own rails. Never revive the original
    // discontinuous rail indices when switching to a moving view.
    if(mesh?.geometry?.drawRange.count===0 || mesh?.geometry?.userData.flight)continue;
    if(mesh?.geometry?.userData.widened || id==="rest-1936-rescued-sculptures" || id==="arch-foundation-plinth")continue;
    if(mesh?.geometry?.attributes.position.count===n)reduced(mesh,new Uint32Array(b,4096+4*offset,length));
  }
  // Thin the individual leaf cards while keeping whole crowns in place.
  for(const [id,e] of engine._v2EnvItems){
    if(!id.endsWith("-foliage"))continue;
    for(const {imesh:m} of e.instancedGroups){
      const index=m.geometry.index?.array;
      if(!index||index.length<180||!m.geometry.attributes.uv)continue;
      const cards=[];
      for(let i=0;i+5<index.length;i+=12)for(let k=0;k<6;k++)cards.push(index[i+k]);
      reduced(m,new Uint32Array(cards));
    }
  }
  const land=engine._v2EnvItems.get("gyaraspur-terrain-real")?.meshes[0];
  if(land){
    const size=Math.sqrt(land.geometry.attributes.position.count),rows=[];
    for(let i=0;i<size-1;i+=3)rows.push(i);
    rows.push(size-1);
    const idx=[];
    for(let j=1;j<rows.length;j++)for(let i=1;i<rows.length;i++){
      const a=rows[j-1]*size+rows[i-1],c=rows[j]*size+rows[i];
      idx.push(a,rows[j]*size+rows[i-1],c,a,c,rows[j-1]*size+rows[i]);
    }
    reduced(land,new Uint32Array(idx));
  }
}
const leaves=new WeakMap();
function movingLeaf(m,engine){
  const source=m.material,atlas=source.userData.foliageAlbedoUniform?.value;
  if(!m.geometry.attributes.uv||!atlas?.image||!source.userData.hasCustomAlbedoUniform?.value)return;
  let mat=leaves.get(source);
  if(!mat){
    const mask=source.userData.hasCustomAlphaUniform?.value?source.userData.foliageAlphaUniform.value:null;
    mat=new THREE.MeshBasicMaterial({map:atlas,alphaMap:mask,alphaTest:.38,side:THREE.DoubleSide});
    leaves.set(source,mat);
    source.addEventListener("dispose",()=>mat.dispose());
  }
  const light=Math.min(1.1,.15+.26*engine.sunLight.intensity+.38*engine.hemiLight.intensity);
  mat.color.setRGB(.47*light,.59*light,.44*light);
  return mat;
}
export function renderOrbit(engine){
  const cam=engine.camera.position,changed=[],counts=[],materials=[];
  function swap(m,near){
    const pair=m?.userData.orbitLod;
    if(!pair||!m.visible)return;
    const s=pair.high.boundingSphere;
    if(s && cam.distanceTo(s.center)<near+s.radius*.6)return;
    changed.push(m);m.geometry=pair.low;
  }
  for(const {mesh} of engine._v2ArchComponents.values())swap(mesh,7);
  const wide=Math.hypot(cam.x,cam.y-4,cam.z)>29;
  if(wide)swap(engine._v2EnvItems.get("gyaraspur-terrain-real")?.meshes[0],-Infinity);
  for(const [id,e] of engine._v2EnvItems){
    for(const {imesh:m} of e.instancedGroups){
      if(!m.visible)continue;
      if(wide && id.startsWith("hill-"))swap(m,-Infinity);
      if(wide && id.endsWith("-foliage")){
        const mat=movingLeaf(m,engine);
        if(mat){materials.push([m,m.material]);m.material=mat;}
      }
      if(m.userData.cover){
        counts.push([m,m.count]);m.count=Math.ceil(m.count*(wide?.28:.6));
      }else if(id.startsWith("gravel-")&&wide){
        counts.push([m,m.count]);m.count=0;
      }
    }
  }
  try{engine.renderer.render(engine.scene,engine.camera);}
  finally{
    for(const m of changed)m.geometry=m.userData.orbitLod.high;
    for(const [m,mat] of materials)m.material=mat;
    for(const [m,c] of counts)m.count=c;
  }
}
