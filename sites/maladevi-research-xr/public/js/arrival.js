import * as T from "three";

// Estimated from DJI_0004. Join the last surveyed mesh tread to the upper path.
const V=T.Vector3, up=new V(0,1,0);
const route=new T.CatmullRomCurve3([
 [24.85,9.638,-19.92],[27,9.82,-20.3],[29,10.2,-21.65],
 [30,10.8,-24],[29.8,11.6,-27],[28,12.7,-31],[25,14,-36],
 [21,15.5,-41],[15,17,-46]
].map(p=>new V(...p)));
export const track=route.getSpacedPoints(52);
export function gradeExit(points){
 for(let i=0;i<points.length;i+=3){
  const x=points[i],z=points[i+2];
  if(x<4||x>42||z> -9||z< -58)continue;
  let d=11,h;
  for(const p of track){
   const q=Math.hypot(x-p.x,z-p.z);
   if(q<d){d=q;h=p.y;}
  }
  if(d===11)continue;
  const w=(1-T.MathUtils.smoothstep(d,2,11))*
    T.MathUtils.smoothstep(Math.max(x-24,-z-21),0,1.4);
  points[i+1]+=w*(h-.12-.035*d-points[i+1]);
 }
}
function batch(parent,items){
 if(!parent||!items.length)return;
 const m=new T.InstancedMesh(new T.BoxGeometry(),new T.MeshStandardMaterial({roughness:.82}),items.length);
 items.forEach(([p,s,color,q=new T.Quaternion()],i)=>{
   m.setMatrixAt(i,new T.Matrix4().compose(p,q,s));
   m.setColorAt(i,new T.Color(color));
 });
 m.receiveShadow=true;m.computeBoundingSphere();parent.add(m);
}
function upperPath(stairs,rails){
 const paving=[],iron=[];
 function bar(a,b,r){
   iron.push([a.clone().lerp(b,.5),new V(r,a.distanceTo(b),r),0xe2e3de,
    new T.Quaternion().setFromUnitVectors(up,b.clone().sub(a).normalize())]);
 }
 for(let i=0;i<52;i++){
   const a=track[i],b=track[i+1],dir=b.clone().sub(a);
   const side=new V(-dir.z,0,dir.x).normalize();
   const q=new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(
     dir.normalize(),side.clone().cross(dir),side));
   const center=a.clone().lerp(b,.5);
   center.y-=.22;
   paving.push([center,new V(a.distanceTo(b)+.05+Math.abs(route.getTangentAt(i/52).angleTo(route.getTangentAt((i+1)/52)))*1.22,.44,2.42),i%3?0xbdab91:0xb4a28a,q]);
 }
 for(const sign of [-1,1]){
   let last;
   for(let i=0;i<=14;i++){
     const t=route.getTangentAt(i/52);
     const p=track[i].clone().addScaledVector(new V(-t.z,0,t.x).normalize(),sign*1.14);
     if(i%2===0)bar(p.clone().add(new V(0,-.15,0)),p.clone().add(up),.055);
     if(last)for(const h of [.42,.72,1])bar(last.clone().addScaledVector(up,h),p.clone().addScaledVector(up,h),.04);
     last=p;
   }
 }
 batch(stairs,paving);batch(rails,iron);
}
export function modernCourt(engine){
 const mesh=id=>engine._v2ArchComponents.get(id)?.mesh;
 upperPath(mesh("rest-1990-asi-ne-stairs"),mesh("rest-1992-asi-gi-railings"));
 const root=mesh("rest-2026-stone-numbering-plaques");
 if(!root)return;
 const g=root.geometry,p=g.attributes.position;
 // Only the booth shares this region of the mixed numbering mesh.
 for(let i=0;i<p.count;i++)if(p.getX(i)>11&&p.getZ(i)<0){
   p.setX(i,p.getX(i)+3.15);p.setZ(i,p.getZ(i)+1.85);
 }
 p.needsUpdate=true;g.computeBoundingBox();g.computeBoundingSphere();
 const items=[],box=(x,y,z,w,h,d,c)=>items.push([new V(x,y,z),new V(w,h,d),c]);
 const white=0xece9db;
 box(18.42,2.36,-2.55,2.47,.085,1.95,white);
 for(let i=0;i<3;i++){
   box(17.26,1.54,-2.99+i*.44,.05,.69,.395,0x475f66);
   box(18.03+i*.49,1.54,-1.66,.455,.69,.05,0x475f66);
 }
 for(const h of [1.16,1.92]){
   box(17.25,h,-2.55,.08,.08,1.43,white);
   box(18.52,h,-1.65,1.56,.08,.08,white);
 }
 box(19.1,.12,2.1,.62,.26,1.72,0x947159);
 box(19.1,.74,2.1,.36,1,1.48,0xb38e70);
 box(19.1,1.29,2.1,.48,.13,1.63,0xcaa889);
 box(18.91,.77,2.1,.045,.74,1.24,0x292f31);
 batch(root,items);
 if(typeof document==="undefined")return;
 // Identification only. The original inscription is illegible in the aerial.
 const c=document.createElement("canvas");c.width=768;c.height=448;
 const ctx=c.getContext("2d");
 ctx.fillStyle="#282f31";ctx.fillRect(0,0,768,448);
 ctx.strokeStyle=ctx.fillStyle="#e6d7af";ctx.lineWidth=4;ctx.strokeRect(16,16,736,416);
 ctx.textAlign="center";ctx.font='bold 72px "Nirmala UI",sans-serif';
 ctx.fillText("मालादेवी मंदिर",384,150);
 ctx.font="bold 54px serif";ctx.fillText("MALADEVI TEMPLE",384,247);
 ctx.font="40px serif";ctx.fillText("Gyaraspur · Vidisha",384,340);
 const map=new T.CanvasTexture(c);map.colorSpace=T.SRGBColorSpace;
 const label=new T.Mesh(new T.PlaneGeometry(1.22,.72),new T.MeshStandardMaterial({map}));
 label.rotation.y=-Math.PI/2;label.position.set(18.88,.77,2.1);root.add(label);
}

// DJI_0004 shows continuous flights. The old DEM fit introduced a 1.82 m
// riser. Preserve both landing heights and distribute ascent across flights.
export function fitFlight(engine){
 const get=id=>engine._v2ArchComponents.get(id)?.mesh;
 const g=get("rest-1990-asi-ne-stairs")?.geometry;
 const pos=g?.attributes.position;
 if(pos?.count!==38*612 || g.userData.flight)return;
 const rail=get("rest-1992-asi-gi-railings"),path=[],items=[];
 for(let i=0;i<38;i++){
   const chunk=pos.array.subarray(i*1836,(i+1)*1836);
   const box=new T.Box3().setFromArray(chunk),center=box.getCenter(new V());
   const h=.05+9.58788*Math.min(1,i/34);
   const dy=h+.24-box.max.y;
   for(let j=1;j<chunk.length;j+=3)chunk[j]+=dy;
   center.y=h;
   path.push(center);
 }
 pos.needsUpdate=true;g.computeBoundingBox();g.computeBoundingSphere();g.userData.flight=true;g.userData.centres=path;
 if(!rail)return;
 function beam(a,b,w){
   const dir=b.clone().sub(a);
   items.push([a.clone().lerp(b,.5),new V(w,dir.length()+.018,w),0xd5d4cb,
     new T.Quaternion().setFromUnitVectors(up,dir.normalize())]);
 }
 for(const sign of [-1,1]){
   let prev;
   for(let i=0;i<path.length;i++){
     const d=path[Math.min(37,i+1)].clone().sub(path[Math.max(0,i-1)]);
     const pt=path[i].clone().addScaledVector(new V(-d.z,0,d.x).normalize(),sign*1.19);
     if(i%2===0||i===37)beam(pt.clone().addScaledVector(up,-.06),pt.clone().addScaledVector(up,1.06),.057);
     if(prev)for(const h of [.42,.74,1.06])beam(prev.clone().addScaledVector(up,h),pt.clone().addScaledVector(up,h),.04);
     prev=pt;
   }
 }
 rail.geometry.setDrawRange(0,0);
 batch(rail,items);
}
