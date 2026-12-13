import * as THREE from "three";
// IMG-168. Keep the inner floor fixed. The two inner rises sit behind the grille.
export const rises=[[9.28,.0525],[8.9,.255],[8.52,.46],[8.14,.665],[7.65,.87],[7.4,1.075]];
export function entryHeight(x){
  for(const [edge,h] of rises)if(x>=edge)return h;
  return 1.28;
}
export function fitEntry(engine){
  for(const id of ["rest-1936-rescued-sculptures","arch-foundation-plinth","arch-porch-pillars","rest-2026-east-grille-frame","rest-2026-grille-mesh-fixtures"]){
    const mesh=engine._v2ArchComponents.get(id)?.mesh,g=mesh?.geometry;
    if(!g||g.userData.entry)continue;
    const p=g.attributes.position;
    // Four modern overlaid blocks in a mixed conservation batch. Keep the side fragments.
    if(id==="rest-1936-rescued-sculptures"){
      const keep=[],a=g.index.array;
      const tread=i=>p.getX(i)>7.79&&p.getX(i)<9.38&&Math.abs(p.getZ(i))<.94;
      for(let i=0;i<a.length;i+=3){
        if(!tread(a[i])||!tread(a[i+1])||!tread(a[i+2]))keep.push(a[i],a[i+1],a[i+2]);
      }
      g.setIndex(keep);g.userData.entry=true;continue;
    }
    if(id==="arch-foundation-plinth"){
      const keep=[],a=g.index.array;
      const old=i=>p.getX(i)>7.96&&p.getY(i)<1.29&&Math.abs(p.getZ(i))<.97&&Math.abs(Math.abs(p.getZ(i))-.84935)>.001;
      for(let i=0;i<a.length;i+=3){
        if(!old(a[i])||!old(a[i+1])||!old(a[i+2]))keep.push(a[i],a[i+1],a[i+2]);
      }
      g.setIndex(keep);
    }
    for(let i=0;i<p.count;i++){
      const x=p.getX(i),y=p.getY(i),z=Math.abs(p.getZ(i));
      if(id.startsWith("rest-")){
        if(x>7.7&&x<7.85&&z<1.11&&y>=1.61){
          p.setY(i,.87+(y-1.62)*4.08/3.33);
          p.setZ(i,p.getZ(i)*.81);
        }
      }else if(x>7.67&&x<9.31&&y<1.304&&Math.abs(z-.84935)<.001){
        p.setY(i,.0525+(y-.0525)*.654);
      }
    }
    if(id==="rest-2026-east-grille-frame"){
      // Separate ironwork from the shared white railing material.
      const mat=mesh.material.clone();mat.color.setHex(0x71614c);
      mat.onBeforeCompile=mesh.material.onBeforeCompile;
      mat.customProgramCacheKey=mesh.material.customProgramCacheKey;
      mesh.material=mat;mesh.userData.baseMaterial=mat;
    }
    if(id==="arch-foundation-plinth"){
      const step=new THREE.Mesh(new THREE.BoxGeometry(.26,.21,1.64),mesh.material);
      step.position.set(7.52,.97,0);step.name="Inner threshold (estimated)";
      step.receiveShadow=true;mesh.add(step);
    }
    p.needsUpdate=true;g.computeBoundingBox();g.computeBoundingSphere();g.userData.entry=true;
  }
}
