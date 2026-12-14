import * as THREE from "three";
export async function loadOrbit(quest=false){
  const res=await fetch(quest?"/assets/quest30b/quest.bin.gz":"/assets/timeline-v2/architecture/orbit-27.bin.gz?v=27b",{priority:"low"});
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
    if(id.startsWith("hill-")||id==="cliff-strata-north"){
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
    for(let i=0;i<size-1;i+=(engine.questProfile.leanStereo?5:3))rows.push(i);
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
const sky=new THREE.ShaderMaterial({
  side:THREE.BackSide,depthWrite:false,
  vertexShader:"varying float h;void main(){h=normalize(position).y;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}",
  fragmentShader:`varying float h;void main(){
    gl_FragColor=vec4(mix(vec3(.72,.77,.83),vec3(.084,.23,.56),smoothstep(-.04,.54,h)),1.);
    #include <colorspace_fragment>
  }`
});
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
// Keep the timeline's authoritative materials intact between submissions.
const diffuseCache=new WeakMap();
function diffuse(m){
  const src=m.material;
  if(!src?.isMeshStandardMaterial || src.transparent || src.alphaTest || src.map || src.wireframe || src.clippingPlanes?.length)return;
  let mat=diffuseCache.get(src);
  if(!mat){
    mat=new THREE.MeshLambertMaterial({side:src.side,vertexColors:src.vertexColors,flatShading:src.flatShading});
    diffuseCache.set(src,mat);
    src.addEventListener("dispose",()=>{mat.dispose();diffuseCache.delete(src);});
  }
  mat.color.copy(src.color);
  mat.emissive.copy(src.emissive);
  mat.emissiveIntensity=src.emissiveIntensity;
  return mat;
}
export function renderOrbit(engine){
  const xr=engine.renderer.xr.isPresenting;
  const cam=xr?engine.playerPos:engine.camera.position,pool=engine._orbitScratch??={changed:[],counts:[],materials:[],hidden:[]};
  const {changed,counts,materials,hidden}=pool;
  function swap(m,near){
    const pair=m?.userData.orbitLod;
    if(!pair||!m.visible||m.geometry!==pair.high)return;
    const s=pair.high.boundingSphere;
    if(s && cam.distanceTo(s.center)<near+s.radius*.6)return;
    changed.push(m);m.geometry=pair.low;
  }
  const lean=engine.questProfile.leanStereo;
  const pressure=lean && (xr ? engine._xrCostly || performance.now()<engine._walkUntil : engine._inMotion);
  const shadows=engine.renderer.shadowMap;
  const enabled=shadows?.enabled;
  function simplify(m){
    if(!lean || !m?.visible)return;
    const mat=diffuse(m);
    if(mat){materials.push(m,m.material);m.material=mat;}
  }
  try{
  if(lean && shadows)shadows.enabled=false;
  function hide(m){
    if(m?.visible){m.visible=false;hidden.push(m);}
  }
  if(lean){
    if(engine.skyDome?.visible){materials.push(engine.skyDome,engine.skyDome.material);engine.skyDome.material=sky;}
    // Use the same lightweight instanced material from entry through the hall.
    // A first draw at the doorway can otherwise stall the stereo pipeline.
    if(engine.hallStudy?.visible){
      for(const o of engine.hallStudy.children)if(o.isInstancedMesh)simplify(o);
    }
  }
  const mobile=engine.limitedGpu;
  const stressed=xr ? !engine.questProfile.isQuest3 || engine._xrCostly : engine._motionAvg>32 || mobile;
  for(const {mesh} of engine._v2ArchComponents.values()){
    const broad=(mesh?.userData.orbitLod?.high.boundingSphere?.radius||0)>2;
    swap(mesh,lean && (pressure||broad)?-Infinity:lean?1:stressed?2.5:7);
    simplify(mesh);
  }
  const wide=xr||stressed||Math.hypot(cam.x,cam.y-4,cam.z)>29;
  if(wide)swap(engine._v2EnvItems.get("gyaraspur-terrain-real")?.meshes[0],-Infinity);
  for(const [id,e] of engine._v2EnvItems){
    if(lean && e.object?.visible && (xr||pressure)){
      if(id.includes("scree")||id.includes("scrub")||id.startsWith("gravel-")){hide(e.object);continue;}
      if(id.startsWith("hill-") && cam.x<7.4 && Math.abs(cam.z)<3.4){hide(e.object);continue;}
    }
    if(lean)for(const m of e.meshes||[]){
      if(m.isInstancedMesh)continue;
      if(id.startsWith("hill-")||id==="cliff-strata-north")swap(m,-Infinity);
      if(["rock","soil","bark"].includes(m.userData.matKind))simplify(m);
    }
    for(const {imesh:m} of e.instancedGroups){
      if(!m.visible)continue;
      if(lean && id.startsWith("hill-") && !m.userData.cover){
        counts.push(m,m.count);m.count=Math.ceil(m.count*(pressure ? .10 : .23));
      }
      if(wide && (id.endsWith("-foliage") || id.startsWith("hill-")))swap(m,-Infinity);
      if(wide && id.endsWith("-foliage")){
        const mat=movingLeaf(m,engine);
        if(mat){materials.push(m,m.material);m.material=mat;}
      }
      if(m.userData.cover){
        counts.push(m,m.count);m.count=lean?0:Math.ceil(m.count*(stressed?.12:wide?.28:.6));
      }else if(id.startsWith("gravel-")&&wide){
        counts.push(m,m.count);m.count=0;
      }
    }
  }
  engine.renderer.render(engine.scene,engine.camera);
  }
  finally{
    for(const m of hidden)m.visible=true;
    if(lean && shadows)shadows.enabled=enabled;
    for(const m of changed)m.geometry=m.userData.orbitLod.high;
    for(let i=0;i<materials.length;i+=2)materials[i].material=materials[i+1];
    for(let i=0;i<counts.length;i+=2)counts[i].count=counts[i+1];
    changed.length=counts.length=hidden.length=materials.length=0;
  }
}

