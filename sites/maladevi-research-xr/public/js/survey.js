import * as THREE from "three";

// Repeated miniature shrine registers after user reference 5.jpeg. These are
// interpretive architectural motifs, not recovered individual iconography.
export function hallStudy(lean=false){
  const root=new THREE.Group();
  root.name="Mandapa • inferred completion study";
  root.userData={source:"5.jpeg",confidence:"interpretive",period:"c. 900 CE"};
  const batch=[[],[],[]],pillarTrim=[];
  let onPillar=false;
  function part(kind,x,y,z,a,b,c,angle=0){
    const o=new THREE.Object3D();
    o.position.set(x,y,z);o.scale.set(a,b,c);o.rotation.x=angle;o.updateMatrix();
    if(onPillar)pillarTrim.push(o.matrix);else batch[kind].push(o.matrix);
  }
  for(const [x,base,count] of [[-.697,4.36,6],[.866,5.446,7],[2.269,5.446,7],[5.52,5.446,7]]){
    part(0,x-.041,base+.19,0,.09,.398,2*count*.173+.18);
    for(const y of [base,base+.19,base+.38]) part(0,x,y,0,.075,.022,2*count*.173+.21);
    for(let j=0;j<2;j++)for(let i=-count;i<=count;i++){
      const z=i*.173,y=base+.019+j*.19;
      part(0,x+.016,y,z,.085,.019,.157);
      for(const s of [-1,1]){
        part(2,x+.027,y+.05,z+s*.057,.031,.09,.021);
        part(0,x+.028,y+.118,z+s*.036,.055,.019,.094,s*.62);
        part(1,x+.035,y+.094,z+s*.061,.022,.018,.018);
      }
      part(1,x+.025,y+.036,z,.026,.015,.047);
      part(1,x+.028,y+.063,z,.021,.032,.024);
      part(1,x+.029,y+.096,z,.017,.016,.016);
      part(1,x+.033,y+.156,z,.018,.022,.017);
    }
    for(let i=-count*5;i<=count*5;i++) part(1,x+.037,base+.006,i*.035,.022,.022,.016);
  }
  // Paired fluted cushions, vase panels, petal collar and jamb vines.
  for(const side of [-1,1]){
    onPillar=true;
    for(const axis of [.565,1.83]){
      const z=side*1.67;
      for(const y of [4.675,4.99]){
        for(let k=-10;k<=10;k++){
          const t=k*.036;
          part(1,axis+.393-.08*(t*t),y,z+t,.061,.112,.019);
          part(1,axis+t,y,z-side*.395,.019,.112,.059);
        }
      }
      for(const d of [-1,1]){
        for(let k=0;k<9;k++)part(1,axis+.31,3.79+k*.069,z+d*(.196+.026*Math.sin(k*1.6)),.04,.054,.024,d*Math.sin(k*1.6)*.8);
      }
      part(1,axis+.283,3.96,z,.092,.142,.127);
      part(1,axis+.292,4.086,z,.073,.027,.116);
      part(1,axis+.292,3.825,z,.065,.029,.101);
      for(let k=-5;k<=5;k++){
        part(1,axis+.313,4.19,z+k*.025,.032,.105,.023,-k*.22);
        part(1,axis+.289,3.67,z+k*.049,.04,.062,.027,k*.13);
      }
    }
    onPillar=false;
    for(let i=0;i<30;i++){
      const y=1.79+i*.085,z=side*(.82+.038*Math.sin(i*1.08));
      part(1,-.705,y,z,.047,.069,.026,-side*Math.cos(i*1.08)*.58);
      part(1,-.692,y,z+side*.069,.038,.055,.026,side*.63);
    }
  }
  const mat=new THREE.MeshStandardMaterial({color:0xab7c58,roughness:.87});
  [new THREE.BoxGeometry(),lean ? new THREE.OctahedronGeometry(1) : new THREE.SphereGeometry(1,8,6),new THREE.CylinderGeometry(.44,.55,1,8)].forEach((geo,i)=>{
    const mesh=new THREE.InstancedMesh(geo,mat,batch[i].length);
    batch[i].forEach((m,k)=>mesh.setMatrixAt(k,m));mesh.receiveShadow=true;root.add(mesh);
  });
  const trim=new THREE.InstancedMesh(root.children[1].geometry,mat,pillarTrim.length);
  trim.name="Legacy hall pillar trim";
  pillarTrim.forEach((m,k)=>trim.setMatrixAt(k,m));
  trim.receiveShadow=true;root.add(trim);
  const fill=new THREE.PointLight(0xffd5a3,12,7,2);
  fill.position.set(4.1,4.2,.72);root.add(fill);
  return root;
}

// Use the same terrain triangles as the viewer. Reconstructed cover is a
// distribution, not a tree inventory. Preserve historical vegetation density.
export async function addSurveyCover(engine,pos){
  const entry=engine._v2EnvItems.get("hill-scrub-foliage");
  if(!entry)return;
  const res=await fetch("/assets/timeline-v2/environment/cover-v20.json?v=20b",{priority:"low"});
  if(!res.ok)throw Error("Canopy survey "+res.status);
  const all=await res.json();
  const samples=engine.questProfile.isQuestOrMobileXr?all.filter((_,i)=>i%4===0):all;
  // A count reduction during orbit should thin the whole slope evenly.
  let seed=151;
  if(engine._v2EnvItems.get("cliff-strata-west-rock33")?.meshes[0]?.getObjectByName("Southwest bedrock")){
    for(const patch of [[-18,1,.54],[-16.8,1.8,.24],[-15.9,.6,.19],[-14.6,-.4,.67],[-13.6,.1,.48],[-15.1,.5,.36],[-12,-3,.22],[-18.4,3.9,.86]])samples.push(patch);
  }
  for(let i=samples.length-1;i>0;i--){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    const j=seed%(i+1);[samples[i],samples[j]]=[samples[j],samples[i]];
  }
  const n=Math.sqrt(pos.length/3);
  const axis=Array.from({length:n},(_,i)=>pos[i*3]);
  // Accumulate ground shade from the surveyed foliage footprint on the
  // existing terrain grid. Keep the stairs and paved terrace clear.
  const land=engine._v2EnvItems.get("gyaraspur-terrain-real").meshes[0];
  const shade=new Float32Array(n*n);
  for(const [x,z,d] of all){
    const a=axis.findIndex(t=>t>x),b=axis.findIndex(t=>t>z);
    for(let row=b-5;row<=b+4;row++)for(let col=a-5;col<=a+4;col++){
      const dist2=(axis[col]-x)**2+(axis[row]-z)**2;
      shade[row*n+col]+=(.07+.19*d)*Math.exp(-dist2/1.95);
    }
  }
  const colors=new Float32Array(pos.length);
  for(let i=0;i<shade.length;i++){
    const f=1-Math.exp(-shade[i]);
    colors.set([1-.46*f,1-.36*f,1-.50*f],3*i);
  }
  land.geometry.setAttribute("color",new THREE.BufferAttribute(colors,3));
  land.material.vertexColors=true;
  land.material.needsUpdate=true;
  const source=entry.instancedGroups[0]?.imesh;
  if(!source)return;
  const geo=source.geometry;
  geo.computeBoundingBox();
  const extent=geo.boundingBox.getSize(new THREE.Vector3());
  const center=geo.boundingBox.getCenter(new THREE.Vector3());
  const trees=new THREE.InstancedMesh(geo,source.material,samples.length);
  trees.frustumCulled=false;trees.userData.cover=true;
  trees.castShadow=!engine.questProfile.isQuestOrMobileXr && engine.qualityPreset.key==="ultra";
  if(source.customDepthMaterial)trees.customDepthMaterial=source.customDepthMaterial;
  const o=new THREE.Object3D();
  const shelf=engine._v2EnvItems.get("cliff-strata-west-rock33")?.meshes[0]?.getObjectByName("Southwest bedrock");
  const ray=new THREE.Raycaster();
  samples.forEach(([x,z,d],i)=>{
    const a=axis.findIndex(t=>t>x)-1,b=axis.findIndex(t=>t>z)-1;
    const u=(x-axis[a])/(axis[a+1]-axis[a]),v=(z-axis[b])/(axis[b+1]-axis[b]);
    const k=3*(a+n*b)+1;
    let y=pos[k]*(1-Math.max(u,v))+pos[k+3*n+3]*Math.min(u,v)+pos[k+(u>v?3:n*3)]*Math.abs(u-v);
    const h=(.35+2.65*d*d)*(.82+.24*Math.sin(i*19.7));
    o.rotation.y=i*2.4;
    o.scale.set((1.46+h*1.72)/extent.x,(1.03+h*2.1)/extent.y,(1.41+h*1.77)/extent.z);
    if(shelf && x< -9.3 && x> -20 && z<3 && z> -6){
      ray.set(new THREE.Vector3(x,15,z),new THREE.Vector3(0,-1,0));
      const hit=ray.intersectObject(shelf)[0];
      if(hit)y=Math.max(y,hit.point.y);
    }
    if(x> -10.5 && x<12 && z>6 && z<11.85)y-=20;
    o.position.set(x,y+h*.81,z).sub(center.clone().multiply(o.scale).applyQuaternion(o.quaternion));
    o.updateMatrix();
    trees.setMatrixAt(i,o.matrix);
  });
  trees.name="DJI_0151 • approximate canopy"; trees.receiveShadow=true;
  entry.object.add(trees);
  entry.instancedGroups.push({imesh:trees,totalCount:samples.length,baseMats:trees.instanceMatrix.array.slice(),ranks:engine._buildDeterministicInstanceRanks("survey",samples.length),lastAppliedDensity:-1});
  engine._applyContinuousStateForRender(engine.timeline.t);
  engine.markDirty();
}
