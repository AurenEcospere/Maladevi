import * as T from "three";
import {track} from "./arrival.js?v=28a";

// Shared site control points. Only the modern works are visible in the drone
// record. The earlier masonry, access and course heights are interpretive.
import {terraceEdge,restoredEdge} from "./terrace.js?v=28a";
const outline=[...terraceEdge,[19.05,-4.34],[14.55,-4.34],[12.8,-5.1],[-10.58,-5.1],[-10.58,4.65],[-6.3,6.12]];
const V=T.Vector3;
function masonry(){
  const xyz=[],rgb=[],cube=new T.BoxGeometry().toNonIndexed();
  const pt=new V(),matrix=new T.Matrix4();
  function emit(g,tone){
    const p=g.attributes.position;
    for(let i=0;i<p.count;i++){
      pt.fromBufferAttribute(p,i).applyMatrix4(matrix);
      xyz.push(pt.x,pt.y,pt.z);
      rgb.push(tone,tone*1.025,tone*1.05);
    }
  }
  function slab(top,bottom,shade){
    const shape=new T.Shape(outline.map(([x,z])=>new T.Vector2(x,-z)));
    const geo=new T.ExtrudeGeometry(shape,{depth:top-bottom,bevelEnabled:false});
    matrix.makeRotationX(-Math.PI/2).setPosition(0,bottom,0);
    emit(geo,shade);geo.dispose();
  }
  function block(x,y,z,w,h,d,angle,tone){
    matrix.makeRotationY(angle).scale(pt.set(w,h,d)).setPosition(x,y,z);
    emit(cube,tone);
  }
  function finish(entry){
    cube.dispose();
    const g=new T.BufferGeometry();
    g.setAttribute("position",new T.Float32BufferAttribute(xyz,3));
    g.setAttribute("color",new T.Float32BufferAttribute(rgb,3));
    g.computeVertexNormals();g.computeBoundingBox();g.computeBoundingSphere();
    g.userData.widened=true;g.userData.restoredCourt=true;
    const {mesh,spec}=entry;
    mesh.geometry.dispose();mesh.geometry=g;
    mesh.material.vertexColors=true;mesh.material.needsUpdate=true;
    mesh.userData.triangles=xyz.length/9;
    mesh.userData.confidence="inferred";
    spec.bounds=[...g.boundingBox.min.toArray(),...g.boundingBox.max.toArray()];
    if(entry.pivot)g.boundingBox.getCenter(entry.pivot);
  }
  return {slab,block,finish};
}
export function restoreCourt(engine,ground){
  const get=id=>engine._v2ArchComponents.get(id);
  const base=get("arch-terrace-revetment-base"),court=get("arch-courtyard-paving-original");
  const path=get("rest-1990-asi-ne-stairs")?.mesh.geometry.userData.centres;
  if(!base||!court||!path||court.mesh.geometry.userData.restoredCourt)return;
  const wall=masonry(),floor=masonry();
  // Set the backing below the individual modern slabs. Their bevels and joints
  // must not leave direct views through to the valley.
  const modern=get("rest-1968-asi-5m-retaining-wall")?.mesh;
  if(modern){
    const shape=new T.Shape(outline.map(([x,z])=>new T.Vector2(x,-z)));
    const g=new T.ExtrudeGeometry(shape,{depth:.12,bevelEnabled:false});
    g.rotateX(-Math.PI/2);g.translate(0,-.12,0);
    const fill=new T.Mesh(g,modern.material);
    fill.name="Courtyard bedding below modern flagstones";
    fill.receiveShadow=true;modern.add(fill);
  }
  // A continuous core prevents daylight through the joints at the concave bend.
  wall.slab(-.065,-12,.57);
  floor.slab(.05,-.07,.87);
  const edge=restoredEdge;
  for(let j=1;j<edge.length;j++){
    const [x,z]=edge[j-1],dx=edge[j][0]-x,dz=edge[j][1]-z;
    const len=Math.hypot(dx,dz),a=Math.atan2(-dz,dx);
    // Continue each course through the outside corner as the wall widens.
    function mitre(i){
      if(i<=0||i>=edge.length-1)return 0;
      const [a,b]=edge[i],u=a-edge[i-1][0],v=b-edge[i-1][1];
      const r=edge[i+1][0]-a,s=edge[i+1][1]-b;
      return Math.max(0,(v*r-u*s)/(Math.hypot(u,v)*Math.hypot(r,s)+u*r+v*s));
    }
    const start=mitre(j-1),end=mitre(j);
    for(let row=0;row<42;row++){
      const y=.475-row*.3;
      const pitch=row===0?1.14:.94+.13*Math.sin(row*2.7);
      // Keep the battered face inside the hillside at the exposed ends.
      const spread=Math.min(.53,Math.max(0,-y)*.09);
      const reach=row<2?.21:.305+2*spread;
      const limit=len+end*Math.min(.31,reach);
      for(let d=-start*Math.min(.31,reach);d<limit-.001;){
        const w=Math.min(limit-d,d<=0&&row%2?pitch*.5:pitch);
        const u=(d+w*.5)/len;
        const px=x+dx*u,pz=z+dz*u;
        d+=w;
        const toe=ground(px-dz/len*reach,pz+dx/len*reach);
        if(y<Math.min(ground(px,pz),toe)-.16)continue;
        const k=.72+.11*Math.sin(32*u+57*j+row*7.32);
        wall.block(px-dz/len*spread,y,pz+dx/len*spread,w+.02,.296,
          row===0?.5:row===1?.42:.61+spread*2,a,row===0?.97:k);
      }
    }
  }
  // Follow the same fitted landing centres as the present stairs. Use narrower
  // split sandstone treads without steelwork, poles, signs or the modern booth.
  const runs=[];
  for(let i=0;i<path.length-1;i++){
    const a=path[i],b=path[i+1];
    runs.push(a,a.clone().lerp(b,.5));
  }
  runs.push(path.at(-1),...track);
  for(let i=0;i<runs.length;i++){
    const c=runs[i],prev=runs[Math.max(0,i-1)],next=runs[Math.min(runs.length-1,i+1)];
    const yaw=Math.atan2(prev.z-next.z,next.x-prev.x);
    const run=Math.max(.29,Math.hypot(next.x-c.x,next.z-c.z),Math.hypot(c.x-prev.x,c.z-prev.z));
    const right=new V(Math.sin(yaw),0,Math.cos(yaw));
    const foot=Math.min(...[-.92,0,.92].map(d=>ground(c.x+d*right.x,c.z+d*right.z)));
    const depth=Math.max(.56,c.y-foot+.42);
    const upper=i>=75;
    floor.block(c.x,c.y-.076-depth/2,c.z,run+.02,depth,1.88,yaw,.60);
    floor.block(c.x,c.y-.042,c.z,run+.035,.092,2.02,yaw,(upper?.74:.84)+.065*Math.sin(i*3.7));
  }
  wall.finish(base);floor.finish(court);
}
