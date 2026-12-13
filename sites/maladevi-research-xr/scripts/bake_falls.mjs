import R from "../../../output/timeline-evolution/physics/node_modules/@dimforge/rapier3d-compat/dist/rapier.mjs";
import {readFileSync,writeFileSync} from "node:fs";
import {gzipSync,gunzipSync} from "node:zlib";
await R.init();
const root=new URL("../public/assets/timeline-v2/architecture/",import.meta.url);
const world=new R.World({x:0,y:-9.81,z:0});
world.timestep=1/60;
let seed=168;
const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
function fixed(x,top,z,w,h,d){
 world.createCollider(R.ColliderDesc.cuboid(w/2,h/2,d/2).setTranslation(x,top-h/2,z).setFriction(.85));
}
// Simplified surviving envelopes. Open hall centre and solid perimeter.
fixed(1,.0525,0,40,1,28);
fixed(-1,1.28,0,17,1.24,8);
for(const side of [-1,1]){
 fixed(2.9,6,side*4.15,9.6,5.95,1.05);
 fixed(2.9,6.75,side*3.5,8.7,.77,1.35);
 fixed(-5,6.1,side*3.48,6.5,6,.9);
 for(const x of [8.58,10.57])fixed(x,3.64,side*1.39,.6,3.6,.58);
}
fixed(-5.1,8.25,0,6.5,7,5.4);
fixed(-5,11,0,4,2.75,3.85);
fixed(-5,14.7,0,2.3,3.7,2.32);
fixed(7.35,5.68,0,.5,4.4,5.4);
fixed(-1.87,5.7,0,.33,4.4,6);
fixed(9.53,4.18,0,3.8,.54,3.55);
const jobs=[];
for(const c of JSON.parse(readFileSync(new URL("manifest.json",root))).components){
 if(!c.id.startsWith("detach-"))continue;
 const [a,b]=c.detachRange,id=c.id;
 const buf=gunzipSync(readFileSync(new URL(c.file,root)));
 const p=new Float32Array(buf.buffer,buf.byteOffset+12,buf.readUInt32LE(4)*3);
 const count=id.includes("spire")?6:id.includes("mandapa")?49:id.includes("hole")?32:23;
 for(let i=0;i<count;i++){
  const u=(i+rand())/count,y=c.bounds[4]-(c.bounds[4]-c.bounds[1])*u;
  let x,z,vx=rand()-.5,vz=rand()-.5;
  if(id.includes("porch")){x=11.5;z=rand()*3-1.5;vx=1.5+rand();}
  else if(id.includes("mandapa")){x=rand()*7;z=4.98;vz=1.85+rand();}
  else if(id.includes("hole")){x=id.includes("hole1")?1.5+rand()*4:-1.1+rand()*2;z=rand()*3-1.5;}
  else if(id.includes("east")){x=-1.44;z=rand()*2-1;vx=1.25;}
  else if(id.includes("south")){x=-5+rand()*1.7;z=4.32;vz=1.7;}
  else if(id.includes("west")){x=-8.85;z=rand()*2-1;vx=-1.05;}
  else{x=-4.9;z=1.26;vz=2.25;}
  // Anchor release to the closest surviving sample of the lost course.
  let best=Infinity,k=0;
  for(let j=0;j<p.length;j+=3){
    const d=(x-p[j])**2+3*(y-p[j+1])**2+(z-p[j+2])**2;
    if(d<best){best=d;k=j;}
  }
  const h=.16+rand()*.23,w=.28+rand()*.45,d=.23+rand()*.31;
  const start=a+Math.max(0,Math.min(1,(c.bounds[4]-p[k+1])/(c.bounds[4]-c.bounds[1])))*(b-a)*.79;
  const px=p[k]+(id.includes("porch")?.12:0);
  const pz=p[k+2]+(vz>1?.09:0);
  jobs.push({id,start,x:px,y:p[k+1],z:pz,vx,vz,w,h,d,frames:[],clear:.855+.029*rand()});
 }
}
jobs.sort((a,b)=>a.start-b.start);
const pack=[],live=[];
for(let step=0;step<=2040;step++){
 const t=.645+step/9000;
 while(jobs.length&&jobs[0].start<=t){
  const j=jobs.shift();
  const body=world.createRigidBody(R.RigidBodyDesc.dynamic().setTranslation(j.x,j.y,j.z)
    .setLinvel(j.vx,-.15,j.vz).setAngvel({x:rand()*4-2,y:rand()*3-1.5,z:rand()*4-2})
    .setAngularDamping(.42).setLinearDamping(.09).setCcdEnabled(true));
  world.createCollider(R.ColliderDesc.cuboid(j.w/2,j.h/2,j.d/2).setFriction(.82).setRestitution(.13).setDensity(2200),body);
  live.push({j,body,step});pack.push(j);
 }
 for(const {j,body,step:s} of live){
   if((step-s)%3)continue;
   const p=body.translation(),q=body.rotation();
   j.frames.push(...[p.x,p.y,p.z,q.x,q.y,q.z,q.w].map(v=>Math.round(v*10000)/10000));
 }
 world.step();
}
for(const j of pack){
 const f=j.frames;
 while(f.length>14&&f.slice(-7).every((v,i)=>v===f[f.length-14+i]))f.length-=7;
}
const data=gzipSync(JSON.stringify(pack),{level:9});
writeFileSync(new URL("falls-25.json.gz",root),data);
console.log(pack.length,data.length,Math.min(...pack.map(j=>j.frames.at(-6))),Math.max(...pack.map(j=>j.frames.at(-6))));
