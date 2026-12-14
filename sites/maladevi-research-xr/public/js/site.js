import {restoreCourt} from "./restored-court.js?v=28c";
import {gradeExit} from "./arrival.js?v=28a";
import * as THREE from "three";
import {originalZ,terraceEdge} from "./terrace.js?v=28a";
const N=385,base="/assets/timeline-v2/environment/";
export async function shadeRocks(engine){
  const ids=["cliff-strata-north","cliff-strata-west-rock33","slope-outcrops-scree"];
  const meshes=ids.map(id=>engine._v2EnvItems.get(id)?.meshes[0]);
  if(meshes.some(m=>!m))return;
  const res=await fetch("/assets/family31/rock-colour-21-31c.bin",{priority:"low"});
  if(!res.ok)throw Error("Rock colour unavailable");
  let b=await res.arrayBuffer();
  if(new Uint8Array(b)[0]===31)b=await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
  if(b.byteLength!==meshes.reduce((sum,m)=>sum+m.geometry.attributes.position.array.length,0))throw Error("Rock colour version mismatch");
  let start=0;
  for(const m of meshes){
    const length=m.geometry.attributes.position.array.length;
    const data=new Uint8Array(b,start,length);
    m.geometry.setAttribute("color",new THREE.BufferAttribute(data,3,true));
    m.material.vertexColors=true;m.material.needsUpdate=true;start+=length;
  }
  engine.markDirty();
}
export async function fetchField(){
  const res=await fetch("/assets/family31/surface-20-31c.bin",{priority:"low"});
  if(!res.ok)throw Error("Landscape field "+res.status);
  let bytes=await res.arrayBuffer();
  if(new Uint8Array(bytes)[0]===31 && new Uint8Array(bytes)[1]===139)
    bytes=await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer();
  if(bytes.byteLength!==4*(N*N+1024*1024))throw Error("Incomplete landscape");
  return bytes;
}
function locate(axis,x){
  let lo=0,hi=axis.length-1;
  while(hi-lo>1){const mid=(hi+lo)>>1;if(axis[mid]<=x)lo=mid;else hi=mid;}
  return lo;
}
export function surfaceSampler(p){
  const n=Math.sqrt(p.length/3),a=Array.from({length:n},(_,i)=>p[3*i]);
  return (x,z)=>{
    const i=locate(a,x),j=locate(a,z);
    const u=(x-a[i])/(a[i+1]-a[i]),v=(z-a[j])/(a[j+1]-a[j]),k=3*(i+j*n)+1;
    return p[k]*(1-Math.max(u,v))+p[k+3*(n+1)]*Math.min(u,v)+p[k+(u>v?3:n*3)]*Math.abs(u-v);
  };
}
const smooth=(v,a,b)=>{const t=Math.min(1,Math.max(0,(v-a)/(b-a)));return t*t*(3-2*t);};
// Lower, curved retaining bank visible in DJI_0127 and the nadir DJI_0151.
// The radial fit and course sizes are estimates. The upper terrace remains separate.
function arcHeight(theta){return -5.15-4.55*smooth(theta,.47,1.55);}
function bank(x,z,h){
  const a=Math.atan2(z-2,x-5),r=Math.hypot(x-5,z-2);
  const end=smooth(a,-.08,.21)*(1-smooth(a,1.54,1.94));
  if(end===0||r<13||r>25)return h;
  const cap=arcHeight(a);
  const bed=cap-.24-.12*Math.sin(x*1.4-z)-4.95*smooth(r,18.15,19.45);
  return h+(bed-h)*end*smooth(r,13.3,16.65)*(1-smooth(r,20,25));
}
// Shallow bevels and dark bed joints on a single shared ashlar mesh.
function ashlar(){
  const pos=[],colors=[],indices=[];
  for(const [y,w,d,k] of [[-.5,.465,.46,.54],[-.413,.5,.5,.91],[.41,.497,.5,1],[.5,.464,.46,1.09]]){
    for(const [x,z] of [[-w,-d],[w,-d],[w,d],[-w,d]]){
      pos.push(x,y,z);colors.push(k,k,k);
    }
  }
  for(let j=4;j<=12;j+=4)for(let i=0;i<4;i++){
    const a=j+i,b=j+(i+1)%4;
    indices.push(a-4,a,b,b,b-4,a-4);
  }
  indices.push(0,1,2,0,2,3,12,14,13,12,15,14);
  const g=new THREE.BufferGeometry();
  g.setAttribute("position",new THREE.Float32BufferAttribute(pos,3));
  g.setAttribute("color",new THREE.Float32BufferAttribute(colors,3));g.setIndex(indices);
  const flat=g.toNonIndexed();flat.computeVertexNormals();return flat;
}
function retainingArc(engine,ground){
  const carrier=engine._v2ArchComponents.get("rest-1968-asi-5m-retaining-wall")?.mesh;
  if(!carrier)return;
  // Weathering and vegetation at the base of the visible modern courses.
  const surface=carrier.geometry?.attributes.position;
  if(surface){
    const rgb=new Float32Array(surface.count*3);
    for(let i=0;i<surface.count;i++){
      const x=surface.getX(i),y=surface.getY(i),z=surface.getZ(i);
      const variation=.5+.2*Math.sin(x*2.4+z*2.7+y)+.15*Math.sin(y*8-z+x)+.15*Math.sin(x*11+y*6+z*9);
      const moss=smooth(variation+.14*Math.sin(x+z*.72),.54,.83)*smooth(-y,.1,3.6);
      const light=(.39+.41*variation)*(1-.32*smooth(-y,3.8,5.4));
      rgb.set([light*(.86-.62*moss),light*(.89+.08*moss),light*(.99-.64*moss)],3*i);
    }
    carrier.geometry.setAttribute("color",new THREE.BufferAttribute(rgb,3));
    carrier.material.vertexColors=true;
    carrier.material.needsUpdate=true;
  }
  const wall=new THREE.InstancedMesh(ashlar(),new THREE.MeshStandardMaterial({color:0xb5aea3,vertexColors:true,roughness:.98}),4600);
  const o=new THREE.Object3D(),color=new THREE.Color();
  let seed=151;
  const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  let idx=0;
  for(let course=0;course<24;course++){
    let a=.025;
    while(a<1.76){
      const length=.36+random()*.54,mid=a+length/38;
      const radius=18.5+course*.052+random()*.14+.26*Math.sin(mid*8)+.11*Math.cos(mid*19);
      const x=5+radius*Math.cos(mid),z=2+radius*Math.sin(mid);
      const cap=arcHeight(mid),ends=smooth(mid,0,.23)*(1-smooth(mid,1.49,1.79));
      const y=cap*ends+(1-ends)*ground(x,z)-.276*course;
      o.position.set(x,y,z);o.rotation.set(.028*(random()-.5),Math.PI/2-mid,.021*(random()-.5));
      o.scale.set(length+.026,.295+.026*random(),.91+random()*.15);o.updateMatrix();
      wall.setMatrixAt(idx,o.matrix);
      color.setHex([0x70574b,0x75665c,0x635853,0x6e604d,0x887566][Math.floor(random()*5)]).multiplyScalar(.74+.3*random()+(course===0?.16:0));
      wall.setColorAt(idx++,color);
      a+=length/19;
    }
  }
  // DJI_0004 at 4.0 and 13.8s. Bonded courses follow the south parapet,
  // turn through the recessed corner and spread at the foot of the wall.
  const path=terraceEdge;
  const tones=[0x806b61,0x715a54,0x867569,0x6d625d,0x90776a,0x785f59,0x816e65];
  const place=(x,y,z,length,height,width,angle,tone)=>{
    o.position.set(x,y,z);
    o.rotation.set((random()-.5)*.047,angle,(random()-.5)*.039);
    o.scale.set(length,height,width);o.updateMatrix();
    wall.setMatrixAt(idx,o.matrix);color.setHex(tone).multiplyScalar(.91+.18*random());
    wall.setColorAt(idx++,color);
  };
  let top=.57;
  for(let row=0;row<30;row++){
    const height=row===0?.145:row<4?.158:.235+.112*random();
    const y=top-height/2,spread=Math.max(0,-y)*.29+(row>3?.24:0);
    for(let edge=1;edge<path.length;edge++){
      const start=path[edge-1],end=path[edge];
      const dx=end[0]-start[0],dz=end[1]-start[1],len=Math.hypot(dx,dz);
      const a=Math.atan2(-dz,dx),ux=dx/len,uz=dz/len;
      const from=edge===1?0:edge===3?-.4*spread:-.28*spread;
      const to=len+(edge===1?.41:edge===2?.53:edge===4?1:.12)*spread;
      for(let dist=from;dist<to;){
        let w=Math.min(to-dist,.36+random()*(row<4?.45:.78));
        if(to-dist-w<.26)w=to-dist;
        const mid=dist+w/2;
        dist+=w;
        const width=row===0?.49:row<4?.38:.74+random()*.28;
        const off=spread-width*.35+random()*.125;
        const x=start[0]+ux*mid-uz*off,z=start[1]+uz*mid+ux*off;
        if(y<ground(x,z)-.48)continue;
        const moss=row>5&&Math.sin(x*1.4+z*.67+y*.75)+random()>.99;
        const tone=row===0?0xb39f89:moss?0x626048:tones[Math.floor(random()*tones.length)];
        place(x,y,z,w+.016,height+.009,width,a,tone);
      }
    }
    top-=height;
  }
  // Short square pier at the outer bend, capped by a wider cover stone.
  for(let i=0;i<6;i++)place(10.53,.16+i*.24,13.58,i===5?1.18:1,.255,i===5?1.09:.94,.65,i===5?0xa08d77:tones[i]);
  wall.count=idx;wall.castShadow=true;wall.receiveShadow=true;
  wall.name="Southeast revetment · estimated from DJI_0127 / 0151";
  wall.userData={baseMaterial:wall.material,source:"DJI_0127 / DJI_0151",confidence:"inferred",componentId:"rest-1968-asi-5m-retaining-wall"};
  carrier.add(wall);
}
// Broken horizontal bedding seen in DJI_0010/0127. Fit the back of each
// ledge into the slope. Joint spacing and hidden depth remain interpretive.
function bedding(parent,ground){
  if(!parent)return;
  const pos=[],rgb=[],idx=[];
  let seed=127;
  const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296);
  for(let y=3.4;y<12;y+=.38+rand()*.58){
    for(let left=-16;left<16;){
      const width=.49+rand()*1.86,x=left+width/2;
      left+=width-.04;
      const edge=t=>{
        const limit=t< -11?-1.4:-5.75;
        for(let z=limit;z> -15;z-=.125)if(ground(t,z)>y+.16)return z;
        return -16;
      };
      const z=edge(x);
      if(z< -14||ground(x,z+.75)>y-.27||ground(x,z-1)<y)continue;
      const thick=.44+rand()*.78,lip=.19+rand()*.48;
      const tone=.46+.45*rand();
      const start=pos.length/3;
      const ring=[[-1.27,.04],[.04,.05],[.86,0],[1,-.18],[.92,-.77],[.66,-.96],[-1.27,-1]];
      for(let j=0;j<=6;j++){
        const u=j/6-.5,t=x+u*width;
        const zz=z+Math.min(.27,Math.max(-.27,edge(t)-z));
        const level=y+.13*Math.sin(1.43*t+.34*z)+.10*rand();
        const protrusion=lip*(1-1.38*u*u+.39*rand());
        for(let k=0;k<ring.length;k++){
          const [a,b]=ring[k];
          const shade=(tone+.16)*(k<2?1:k<5?.87:.48);
          pos.push(t,level+b*thick+.026*rand(),zz+(a<0?a:a*protrusion)+.055*rand());
          rgb.push(shade,shade*.9,shade*.81);
          if(j&&k){
            const i=pos.length/3-1;
            idx.push(i-8,i,i-7,i-8,i-1,i);
          }
        }
      }
      for(let k=1;k<6;k++)idx.push(start,start+k,start+k+1,start+42,start+43+k,start+42+k);
    }
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute("position",new THREE.Float32BufferAttribute(pos,3));
  g.setAttribute("color",new THREE.Float32BufferAttribute(rgb,3));g.setIndex(idx);
  g.computeVertexNormals();g.computeBoundingSphere();
  const mat=parent.material.clone();
  mat.onBeforeCompile=parent.material.onBeforeCompile;mat.customProgramCacheKey=parent.material.customProgramCacheKey;
  mat.vertexColors=true;mat.side=THREE.DoubleSide;mat.flatShading=true;
  const mesh=new THREE.Mesh(g,mat);
  mesh.name="Exposed beds · DJI_0010 and DJI_0127";
  mesh.userData={baseMaterial:mat,matKind:"rock",confidence:"inferred"};
  mesh.receiveShadow=true;mesh.castShadow=true;parent.add(mesh);
}
// DJI_0004 35.6s. Interpreted west shelf, with the joints cut into the face.
// Broken slabs on the natural apron in DJI_0004 at 24.7 and 35.6 seconds.
// One mesh, each foot embedded below the local terrain.
function apronStones(parent,ground){
  if(!parent)return;
  const points=[],indices=[],colors=[];
  const rim=[[-1,-.36],[-.73,-.92],[.21,-1],[.93,-.63],[1,.13],[.56,.84],[-.48,1],[-.91,.58]];
  for(const [x,z,w,d,h,angle] of [
    [-11.1,4.25,1.45,.78,.75,.36],[-13.6,4.8,1.16,.83,.5,-.24],
    [-10.1,5.56,.76,.46,.4,-.6],[-12.3,5.66,.54,.36,.35,.43],
    [-9.26,6.17,.66,.36,.31,.08],[-8.15,6.46,.57,.38,.27,-.28],
    [-7.55,7.1,.72,.48,.29,.2],[-8.55,7.48,.48,.35,.36,.71],
    [-11.4,6.32,.51,.37,.24,.5],[-14.7,5.4,.88,.62,.53,-.47]
  ]){
    const start=points.length/3,base=ground(x,z);
    for(let j=0;j<3;j++)rim.forEach(([a,b],i)=>{
      const n=Math.sin(x*14+i*71+j*41),scale=[.93,1,.82][j]+n*.07;
      const u=a*w*scale,v=b*d*scale;
      const px=x+u*Math.cos(angle)-v*Math.sin(angle),pz=z+u*Math.sin(angle)+v*Math.cos(angle);
      const y=j===0?Math.min(base,ground(px,pz))-.26:base+h*(j===1?.61:1)+.11*u-.09*v+n*.04;
      points.push(px,y,pz);
      const k=.39+.11*j+.085*n;colors.push(k,k*.88,k*.85);
      const l=start+8*j+i,q=start+8*j+(i+1)%8;
      if(j)indices.push(l-8,l,q,q,q-8,l-8);
      if(i>0&&i<7&&j===2)indices.push(start+16,q,l);
      if(i>0&&i<7&&!j)indices.push(start,l,q);
    });
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute("position",new THREE.Float32BufferAttribute(points,3));
  g.setAttribute("color",new THREE.Float32BufferAttribute(colors,3));g.setIndex(indices);g.computeVertexNormals();
  const m=new THREE.Mesh(g,parent.material);m.receiveShadow=m.castShadow=true;
  m.name="West apron slabs";m.userData={...parent.userData};parent.add(m);
}
function westShelf(parent){
  if(!parent)return;
  const pos=[],rgb=[],idx=[],nx=144,ny=108;
  const {sin,cos,abs,max,min}=Math;
  for(let j=0;j<=ny;j++)for(let i=0;i<=nx;i++){
    const t=i/nx,depth=max(0,j-80)*.31,cap=smooth(j,80,85);
    // Western end retreats into the layered bank. Retain the registered face near the tower.
    const flank=1-smooth(t,.03,.44);
    const x=-19.6+10.44*t+.29*cap*t*sin(1.35*depth)+.16*t*sin(depth*2.3)
      +flank*(.46*sin(j*.12)+.62*smooth(j,35,49)+.34*sin(depth*1.7));
    // Traced principal breaks at frame rows 802, 746, 629, 572 and 510.
    const y0=j<13?-1.4+j*.2:1.2+(min(j,80)-13)*.102;
    const n=sin(73.17*i+27.69*j)*cos(15.12*i-j*9.2);
    const split=smooth(depth,1.2,2.5)*(1-smooth(depth,3.8,4.6));
    const broken=flank*(1.7*smooth(j,51,75)+.41*sin(18*t+.3*depth)*smooth(j,37,64));
    const y=y0-broken-.55*split*(.65+.35*cos(x*2.1))+.09*sin(x*1.26)+.028*n+.12*(1-cap)*sin(.72*x+y0)
      +cap*(.09*depth+.11*cos(x*2.4+depth*2)+.14*sin(x+depth)+.74*smooth(depth+.38*sin(x),5,5.7));
    const crack=abs(t-.635-.012*(y-5)-.006*n);
    const notch=abs(t-.326+.009*(y-3)+.005*n);
    const lip=6.5+.12*sin(x*.9)+.09*(x+12)+.038*n;
    const mid=2.71-.09*(x+14)+.047*n;
    const joint=(d,w)=>max(0,1-abs(d)/w);
    const cut=.23*joint(y-lip,.15)*smooth(t,.47,.67)+.16*joint(y-mid,.12)
      +.34*joint(y-1.32,.23)+.23*joint(crack,.014)*(1-smooth(y,5.4,6.7))
      +.18*joint(notch,.012)*(1-smooth(y,3.6,4.2));
    const shoulder=smooth(t,.26,.49)*(1-smooth(t,.57,.67));
    const front=3.04+.46*shoulder+.26*smooth(y,lip-.08,lip+.14)
      +.41*(1-smooth(y,1.1,1.49))-.32*smooth(t,.81,1)
      +.15*sin(.94*x+.26*y)+.033*n+.045*sin(3.2*x+y)-cut;
    const z=front-depth+.27*cap*sin(x*1.1)-.54*smooth(t,.78,1)*cap
      -flank*(1.15+.6*smooth(j,55,67))-.74*smooth(j,60,80)*(1-smooth(t,.4,.9))
      -.39*joint(t-.38,.055)*smooth(j,31,62);
    pos.push(x,y,z);
    const turf=smooth(depth+.42*sin(x*2)+.15*n,.55,1.42)*(1-smooth(depth,4.8,5.48));
    const k=(.82+.14*n+.1*cos(x*4+depth*3))*(1-cut)*(1+.43*split);
    rgb.push(k*(.125-.042*turf),k*(.092+.063*turf),k*(.082-.048*turf));
    const a=j*(nx+1)+i;
    if(i&&j)idx.push(a-nx-2,a-nx-1,a,a-nx-2,a,a-1);
  }
  for(const i of [0,nx])for(let j=0;j<80;j++){
    const a=j*(nx+1)+i,b=a+nx+1,c=108*(nx+1)+i;
    idx.push(a,b,c);
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute("position",new THREE.Float32BufferAttribute(pos,3));
  g.setAttribute("color",new THREE.Float32BufferAttribute(rgb,3));g.setIndex(idx);g.computeVertexNormals();
  const mat=parent.material.clone();
  mat.onBeforeCompile=parent.material.onBeforeCompile;mat.customProgramCacheKey=parent.material.customProgramCacheKey;
  mat.vertexColors=true;mat.side=THREE.DoubleSide;
  const colors=g.attributes.color.array;
  for(let i=0;i<colors.length;i++)colors[i]*=5;
  const m=new THREE.Mesh(g,mat);m.receiveShadow=m.castShadow=true;
  m.name="Southwest bedrock";m.userData={baseMaterial:mat,matKind:"rock",confidence:"inferred"};
  parent.add(m);
  return m;
}
async function westColour(m,engine){
  const res=await fetch(base+"west-face.bin?v=22e",{priority:"low"});
  if(!res.ok)return;
  const b=new Uint8Array(await res.arrayBuffer());
  if(b.length!==145*81*3)return;
  const c=m.geometry.attributes.color;
  for(let i=0;i<b.length;i++)c.array[i]=3.45*(b[i]/255)**2.15;
  c.needsUpdate=true;engine.markDirty();
}
// Broad split outcrop east of the north bank. Inferred fracture depths.
function eastOutcrop(parent){
  if(!parent)return;
  const pos=[],colors=[],index=[];
  const rim=[[.56,-1],[.92,-.78],[1,-.39],[.94,.05],[1,.54],[.78,.93],[.26,1],[-.68,.98],[-1,.66],[-1,-.72],[-.64,-1]];
  for(const [x,z,w,d,h] of [[6.93,-7.16,2.07,1.98,5.92],[7.26,-10.08,1.47,.98,4.23],[7.72,-12.08,1.36,1.04,4.61],[8.75,-6.7,.81,1.38,.59]]){
    const base=pos.length/3,n=rim.length;
    const beds=[[-.24,.84],[.04,.92],[.26,1],[.51,1.03],[.56,.975],[.585,1.025],[.82,1],[.94,.89],[1,.69]];
    beds.forEach(([v,r],j)=>{
      rim.forEach(([a,b],i)=>{
        const rough=Math.sin(i*42+j*19+x);
        const fissure=i===3?.21*(1-v):0;
        const u=a*r+.064*rough-.13*v-fissure;
        pos.push(x+w*u,h*(v+.054*b+.036*rough+.053*a*b),z+d*(b*r+.045*Math.cos(i*27+j*3)+.055*v));
        const k=(.54+.13*rough+.09*b)*(j===4?.79:1);
        colors.push(k,k*.91,k*.98);
        const l=base+j*n+i,q=base+j*n+(i+1)%n;
        if(j)index.push(l-n,l,q,q,q-n,l-n);
        if(i>0&&i<n-1){
          if(!j)index.push(base,l,q);
          if(j===beds.length-1)index.push(base+j*n,q,l);
        }
      });
    });
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute("position",new THREE.Float32BufferAttribute(pos,3));
  g.setAttribute("color",new THREE.Float32BufferAttribute(colors,3));g.setIndex(index);g.computeVertexNormals();
  const mat=parent.material.clone();mat.onBeforeCompile=parent.material.onBeforeCompile;
  mat.customProgramCacheKey=parent.material.customProgramCacheKey;mat.vertexColors=true;
  mat.flatShading=true;mat.side=THREE.DoubleSide;
  const m=new THREE.Mesh(g,mat);m.name="East bank fracture";m.castShadow=m.receiveShadow=true;
  m.userData={baseMaterial:mat,matKind:"rock",confidence:"inferred"};parent.add(m);
}
export function rebuildSite(engine,bytes){
  const get=id=>engine._v2EnvItems.get(id)?.meshes[0];
  const land=get("gyaraspur-terrain-real");
  if(!land || !bytes)return;
  const orig=land.geometry.attributes.position.array,old=surfaceSampler(orig);
  const data=new Int16Array(bytes,0,N*N*2);
  const far=Array.from({length:Math.sqrt(orig.length/3)},(_,i)=>orig[i*3]).filter(x=>Math.abs(x)>48);
  const step=engine.questProfile.isQuestOrMobileXr?2:1;
  const axis=[...far,...Array.from({length:(N-1)/step+1},(_,i)=>-48+.25*i*step)].sort((a,b)=>a-b);
  const size=axis.length,points=new Float32Array(size*size*3),indices=new Uint32Array(6*(size-1)**2);
  let t=0;
  for(let j=0;j<size;j++)for(let i=0;i<size;i++){
    const k=j*size+i,x=axis[i],z=axis[j];
    let y=old(x,z);
    if(Math.max(Math.abs(x),Math.abs(z))<=48){
      const b=2*((x+48)*4+N*(z+48)*4);
      y+=(data[b]/100-y)*(data[b+1]/10000);
      y=bank(x,z,y);
      // DJI_0008–0022. The exposed shelf drops to the west. Constrain
      // isolated canopy peaks with the cross-view median sections at x=-13/-10.
      const rear=smooth(-x,10.8,12.3)*(1-smooth(-x,14.4,17.3))*smooth(z,-11,-8)*(1-smooth(z,1.5,3.8));
      if(rear>0){
        const line=z+.31*(-x-11)+.18*Math.sin(2*x);
        const shelf= .05+.18*Math.sin(1.8*x+z)+7.6*(1-smooth(line,-3.8,-1.35))+
          1.35*(1-smooth(line,-6.3,-4.7))+3.1*(1-smooth(line,-8.4,-6.4));
        y+=(shelf-y)*rear*.76;
      }
      const sw=smooth(x,-23,-18.8)*(1-smooth(x,-10.6,-9.5))*smooth(z,-5,-1.5);
      y-=sw*Math.max(0,y-6.95+7.35*smooth(z,.7,2.5)-.17*Math.sin(x+z));
      const entrance=smooth(x,5,7)*(1-smooth(x,11,13))*smooth(z,-14,-11);
      y-=entrance*Math.max(0,y-.06);
      // Broad grass shelf over the broken escarpment west of the stairs.
      const lip=-11.45-.21*Math.sin(x*1.6)-.13*Math.cos(x*3.7);
      const shelf=smooth(x,2,7)*(1-smooth(x,14,18))*smooth(lip-z,-1.7,.2)*(1-smooth(lip-z,3.5,7.5));
      y+=shelf*(5.15+.092*(x-8)+.09*Math.sin(x*1.8+z)+.1*(lip-z)-y);
      // Break up the cliff face without moving landings or the court.
      const face=smooth(-z,5.8,8)*(1-smooth(-z,12,16))*(1-smooth(x,10,14));
      y+=face*(.18*Math.sin(1.8*x+.63*z)+.09*Math.sin(4*z-x)+.12*Math.cos(5*x+z));
      // Low stony apron beyond the shorter return. Merge it with the natural slope.
      const apron=smooth(x,-16,-11)*(1-smooth(x,-6.7,-5.9))*smooth(z,2.4,4.5)*(1-smooth(z,11,15));
      y+=apron*(-.31-.23*Math.max(0,z-6)**1.55+.14*Math.sin(2*x+z)-y);
      // Support the splayed southeast return and merge the two terrace levels.
      const ledge=smooth(x,-8,-6.3)*(1-smooth(x,15.2,18))*smooth(z,6.5,8)*(1-smooth(z,15,18.5));
      const full=originalZ(x,z)+.7*Math.max(0,x-11);
      const toe=-.21-4.55*smooth(full,8.15,9.8)-.24*smooth(z,10,12)+.11*Math.sin(x*2.2+z);
      y+=(toe-y)*ledge;
    }
    points[3*k]=x;points[3*k+1]=y;points[3*k+2]=z;
    if(i<size-1 && j<size-1){
      indices[t++]=k;indices[t++]=k+size;indices[t++]=k+size+1;
      indices[t++]=k;indices[t++]=k+size+1;indices[t++]=k+1;
    }
  }
  // Interpolate gaps where the NE stair fit ends under tree cover.
  // Preserve the measured tread profile and leave the courtyard unchanged.
  const stairs=engine._v2ArchComponents.get("rest-1990-asi-ne-stairs")?.mesh?.geometry.attributes.position;
  if(stairs){
    const path=[];
    for(let i=0;i<38;i++){
      const part=stairs.array.subarray(i*stairs.array.length/38,(i+1)*stairs.array.length/38);
      path.push(new THREE.Box3().setFromArray(part).getCenter(new THREE.Vector3()));
    }
    const before=points.slice(),radius=12/step;
    for(let j=radius;j<size-radius;j++)for(let i=radius;i<size-radius;i++){
      const x=axis[i],z=axis[j];
      if(x<9||x>36||z> -4||z< -34)continue;
      let d2=Infinity,grade=0;
      for(const pt of path){
        const gap=(pt.x-x)**2+(pt.z-z)**2;
        if(gap<d2){d2=gap;grade=pt.y-.17;}
      }
      const bank=1-smooth(Math.sqrt(d2),1.55,4.1);
      const offset=3*(j*size+i)+1;
      points[offset]+=bank*(grade-points[offset]);
      if(bank>.99)continue;
      const strength=smooth(Math.sqrt(d2),1.05,3.2)*smooth(x,9,15)*(1-smooth(x,31,36))*smooth(-z,5,10)*(1-smooth(-z,29,34));
      if(!strength)continue;
      let total=0,w=0;
      for(let a=-radius;a<=radius;a+=2)for(let b=-radius;b<=radius;b+=2){
        const weight=Math.exp(-(a*a+b*b)*step*step/92);
        total+=before[3*((j+a)*size+i+b)+1]*weight;w+=weight;
      }
      const k=3*(j*size+i)+1;
      points[k]+=(1-bank)*strength*(total/w-before[k]);
    }
  }
  // Ease the outer slope into the plateau so the stair cut does not form a
  // vertical seam. Keep the graded footprint and the exit centreline fixed.
  for(let pass=0;pass<3;pass++){
    const before=points.slice();
    for(let j=1;j<size-1;j++)for(let i=1;i<size-1;i++){
      const x=axis[i],z=axis[j];
      if(x<18||x>37||z> -6||z< -29)continue;
      const a=smooth(x,18,24)*(1-smooth(x,31,37))*smooth(-z,6,12)*(1-smooth(-z,24,29));
      const k=3*(j*size+i)+1;
      points[k]+=.8*a*((before[k-3]+before[k+3]+before[k-size*3]+before[k+size*3])*.25-before[k]);
    }
  }
  const geo=new THREE.BufferGeometry();
  gradeExit(points);
  geo.setAttribute("position",new THREE.BufferAttribute(points,3));geo.setIndex(new THREE.BufferAttribute(indices,1));
  geo.computeVertexNormals();geo.computeBoundingSphere();
  const ground=surfaceSampler(points);
  eastOutcrop(get("cliff-strata-north"));
  const west=westShelf(get("cliff-strata-west-rock33"));
  apronStones(west,ground);
  if(west && typeof window!=="undefined")westColour(west,engine).catch(console.warn);
  retainingArc(engine,ground);
  restoreCourt(engine,ground);
  bedding(get("cliff-strata-north"),ground);
  escarpment(get("cliff-strata-north"),ground);
  // Sink exposed freestanding cliff stacks into the recovered continuous bank.
  // Preserve the inner face of the living rock beside the sanctuary.
  for(const id of ["cliff-strata-north","cliff-strata-west-rock33","slope-outcrops-scree"]){
    const g=get(id)?.geometry;
    if(!g)continue;
    const attr=g.attributes.position,p=attr.array;
    for(let i=0;i<p.length;i+=3){
      const x=p[i],z=p[i+2],h=ground(x,z),off=p[i+1]-old(x,z);
      const outer=smooth(Math.max(-x-10.45,-z-5.4,x-10,z-7.15),0,1.35);
      const reach=id==="slope-outcrops-scree"?.33:id==="cliff-strata-west-rock33"?.7:.85;
      const depth=reach*(.73+.23*Math.sin(1.05*x+z*.76)+.16*Math.cos(z*2.3-x));
      const shelfEdge=smooth(-x,10.5,12)*(1-smooth(-x,15,18))*smooth(z,-10,-7)*(1-smooth(z,-4,-1));
      const joint=.5+.5*Math.sin(x*1.42+z*.94);
      const reachY=depth+shelfEdge*(.42+joint*.8);
      const newY=h+(off<0?off:reachY*Math.tanh(off/reachY))-.15;
      p[i+1]+=outer*(newY-p[i+1]);
      // Old cliff skirts stretch across the near-vertical surveyed face.
      const back=smooth(-z,4.9,6.7)*smooth(x,-19,-14)*(1-smooth(x,9,14));
      p[i+1]-=back*Math.max(0,p[i+1]-h+.23);
      if(id==="cliff-strata-west-rock33"){
        const w=smooth(x,-22,-19)*smooth(z,-4.8,-1.8);
        p[i+1]-=w*Math.max(0,p[i+1]-6.94+6.3*smooth(z,1.4,2.7));
      }
      if(id==="cliff-strata-north"){
        const east=smooth(x,4.9,6.35)*(1-smooth(x,9.6,10.7))*smooth(z,-10,-8);
        p[i+1]-=east*Math.max(0,p[i+1]-.22);
      }
      if(off<=0)p[i+1]=Math.min(p[i+1],h+off-.04);
    }
    attr.needsUpdate=true;g.computeVertexNormals();g.computeBoundingSphere();g.computeBoundingBox();
  }
  for(const [id,entry] of engine._v2EnvItems){
    if(!/^(hill-|pre-|gravel-)/.test(id))continue;
    for(const group of entry.instancedGroups){
      const m=group.baseMats;
      for(let i=0;i<m.length;i+=16){
        const x=m[i+12],z=m[i+14];
        if(Math.max(Math.abs(x),Math.abs(z))>49)continue;
        m[i+13]+=ground(x,z)-old(x,z);
        if(x> -6.5 && x<13 && z>6 && originalZ(x,z)<9.22){
          m[i+13]-=18;
          continue;
        }
        // The overhead flight shows open turf above the north ledge.
        if(id.startsWith("hill-") && !id.includes("grass")){
          const plateau=z< -10 && x> -18 && x<24;
          const clearing=smooth(z,6,11)*(1-smooth(z,20,25))*smooth(x,-15,-6)*(1-smooth(x,14,20));
          const trail=x< -10 && x> -16 && z> -8 && z<2;
          const scale=(plateau||trail)?.001:(1-.54*(1-smooth(Math.hypot(x,z),17,35)))*(1-.91*clearing);
          for(let a=0;a<12;a++)m[i+a]*=scale;
        }
      }
      group.lastAppliedDensity=-1;
    }
  }
  land.geometry.dispose();land.geometry=geo;
  const tex=new THREE.DataTexture(new Uint8Array(bytes,4*N*N),1024,1024,THREE.RGBAFormat);
  tex.generateMipmaps=true;tex.minFilter=THREE.LinearMipmapLinearFilter;tex.magFilter=THREE.LinearFilter;
  tex.needsUpdate=true;
  engine._envUniforms.uTerrainNormal.value=tex;
  engine._envUniforms.uFieldAvailable.value=1;
  engine._applyContinuousStateForRender(engine.timeline.t);
  engine.markDirty({shadow:true});
}

// Low fractured beds in the exposed stair bank. Shape and depth are estimates.
function escarpment(parent,ground){
  if(!parent)return;
  const positions=[],colors=[],indices=[];
  let seed=937;
  const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  // Taper the outer arris into the soil, with vertical joints offset per course.
  for(let band=0;band<7;band++){
    const base=band*.94+.48;
    for(let x=18+rand();x<30;){
      const width=1.1+rand()*2.7;
      const mid=x+width*.5;
      x+=width-.08;
      let z=-5;
      while(z> -20 && ground(mid,z)<base+.4)z-=.12;
      if(z<=-20||mid<18.5+(Math.abs(z)-5)*.52||ground(mid,z+.8)>base||ground(mid,z-.6)<base+.3)continue;
      const start=positions.length/3,tilt=(rand()-.5)*.23;
      const hue=.67+.27*rand(),height=.65+rand()*.55;
      for(let j=0;j<=8;j++){
        const u=j/8-.5,px=mid+u*width;
        let front=z+.6;
        while(front>z-1.35 && ground(px,front)<base+.28)front-=.1;
        const tip=front+.14+.42*rand()-.71*u*u;
        const y=base+tilt*u+.07*Math.sin(4*px)+rand()*.065;
        const ring=[[front-1.25,.12],[tip-.21,.04],[tip,-.11],[tip+.065,-.52],[tip-.09,-.88],[front-.6,-1.04],[front-1.25,-1.05]];
        for(let k=0;k<7;k++){
          const i=positions.length/3,shade=hue*(k<2?1:k<4?.88:.59);
          positions.push(px+.046*rand(),y+ring[k][1]*height,ring[k][0]+.04*rand());
          colors.push(shade,shade*.91,shade*.83);
          if(j&&k)indices.push(i-8,i,i-7,i-8,i-1,i);
        }
      }
      for(let k=1;k<6;k++)indices.push(start,start+k,start+k+1,start+56,start+57+k,start+56+k);
    }
  }
  const g=new THREE.BufferGeometry();
  g.setAttribute("position",new THREE.Float32BufferAttribute(positions,3));
  g.setAttribute("color",new THREE.Float32BufferAttribute(colors,3));
  g.setIndex(indices);g.computeVertexNormals();g.computeBoundingSphere();
  const mat=parent.material.clone();
  mat.onBeforeCompile=parent.material.onBeforeCompile;mat.customProgramCacheKey=parent.material.customProgramCacheKey;
  mat.vertexColors=true;mat.side=THREE.DoubleSide;mat.flatShading=true;
  const rock=new THREE.Mesh(g,mat);
  rock.name="Estimated sandstone shelves beside the northeast climb";
  rock.userData={baseMaterial:mat,matKind:"rock",confidence:"inferred"};
  rock.receiveShadow=true;parent.add(rock);
}
