import {originalX,originalZ,nearRestoredEdge} from "./terrace.js?v=28a";
import spans from "./clearance-data.js?v=19e";
// 5 cm XZ cells, 20 cm clearance. The cliff and court outline follows the
// visible paving break in DJI_0140/0151. Endpoints remain approximate.
export function inCourt(x,z) {
  const worldX=x;
  x=originalX(x,z);
  z=originalZ(worldX,z);
  if(x>=-9.4 && worldX< -2.18 && z>=5.95 && z<=8.18)return true;
  return Number.isFinite(x+z) && x<=17.62 && worldX>=-5.35 && z>=-3.78 &&
    z<=8.38 && z<=(x<=11.4 ? 8.38 : x<=14 ? 8.55-(x-11.4)*3.4/2.6 : 5.15-(x-14)*.35) &&
    (z<3.55 || worldX>=-2.18) && (worldX>=-2.18 || Math.abs(z)<=2.85);
}
export function hasCell(list,k) {
  let a=0,b=list.length;
  while(a<b){const i=(a+b)>>1;if(list[i]<=k)a=i+1;else b=i;}
  return Boolean(a%2);
}
export function blocksBody(engine,x,z){
  if(!inCourt(x,z))return true;
  if(engine._v2ArchComponents.get("rest-2026-stone-numbering-plaques")?.mesh.visible &&
     ((Math.abs(x-18.42)<1.35 && Math.abs(z+2.55)<1.06) ||
      (Math.abs(x-19.1)<.51 && Math.abs(z-2.1)<1.06)))return true;
  if(engine._v2ArchComponents.get("rest-1968-asi-5m-retaining-wall")?.mesh.visible && Math.hypot(x-10.53,z-13.58)<.96)return true;
  const k=Math.round((x+11)*20)+600*Math.round((z+5)*20);
  const oldK=Math.round((originalX(x,z)+11)*20)+600*Math.round((originalZ(x,z)+5)*20);
  for(const key in spans){
    const obj=engine._v2ArchComponents.get(key)?.mesh || engine._v2EnvItems.get(key)?.object;
    if(!obj?.visible)continue;
    if(key==="arch-courtyard-paving-original" && obj.geometry?.userData?.restoredCourt){
      if(nearRestoredEdge(x,z))return true;
      continue;
    }
    // Bridge the walkable risers with the continuous stair profile.
    if(key==="arch-foundation-plinth" && Math.abs(z)<.56 && x>7.35)continue;
    if(key==="rest-1936-rescued-sculptures" && x>7.54 && x<9.61 && Math.abs(z)<.74)continue;
    const moved=key==="arch-courtyard-paving-original" || key==="rest-1968-asi-5m-retaining-wall";
    if((moved || x<18.975) && hasCell(spans[key],moved?oldK:k))return true;
  }
  for(const stone of engine.falls?.obstacles||[]){
    if((x-stone.x)**2+(z-stone.z)**2<stone.r2)return true;
  }
  for(const t of engine._walkObstacles||[]){
    if(!t.root.visible || (x-t.x)**2+(z-t.z)**2>t.r2)continue;
    const m=t.mesh.instanceMatrix.array;
    if(Math.hypot(m[t.i],m[t.i+1],m[t.i+2])>.025)return true;
  }
  return false;
}
export function indexSolids(engine){
  const result=[];
  for(const [id,e] of engine._v2EnvItems){
    if(!/bark|scree|boulder/.test(id))continue;
    for(const {imesh,baseMats:m} of e.instancedGroups){
      const g=imesh.geometry;g.computeBoundingBox();
      const box=g.boundingBox,stone=id.includes("scree");
      for(let i=0;i<m.length;i+=16){
        const x=m[i+12],y=m[i+13],z=m[i+14];
        if(x< -8||x>20||z< -7||z>11||y>3.1)continue;
        const scale=Math.hypot(m[i+4],m[i+5],m[i+6]);
        if(y+scale*box.max.y<.22)continue;
        const r=.24+Math.min(2,scale*(stone?Math.max(box.max.x,box.max.z):.33));
        result.push({root:e.object,mesh:imesh,x,z,i,r2:r*r});
      }
    }
  }
  return result;
}
export function sweep(floor,x,z,y,nx,nz){
  const steps=Math.max(1,Math.ceil(Math.hypot(nx-x,nz-z)/.04));
  for(let i=1;i<=steps;i++){
    const h=floor(x+(nx-x)*i/steps,z+(nz-z)*i/steps);
    if(!Number.isFinite(h)||Math.abs(h-y)>.42)return null;
    y=h;
  }
  return y;
}
export function safeSpot(floor,x,z){
  for(let ring=0;ring<=48;ring++){
    const count=1+ring*7;
    for(let j=0;j<count;j++){
      const a=j*2*Math.PI/count,px=x+.1*ring*Math.cos(a),pz=z+.1*ring*Math.sin(a);
      const y=floor(px,pz);
      if(Number.isFinite(y))return {x:px,y,z:pz};
    }
  }
  return null;
}
