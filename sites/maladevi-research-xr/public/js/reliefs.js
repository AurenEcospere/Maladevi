import * as THREE from "three";
// IMG014 and IMG077, Suyash Dwivedi, CC BY-SA 4.0. See relief29/credits.txt.
const patches=[
 ["arch-porch-pillars","collar",600,612,
  `vec2 uv29=vec2(.5-(vStonePos.z+1.467556)/.3,.5-(vStonePos.y-1.786285)/.306);
   float face29=smoothstep(10.71,10.77,vStonePos.x)*(1.-smoothstep(10.89,10.96,vStonePos.x));`,
  "vec3(0.,s29.y,-s29.x)"],
 ["arch-shikhara-surviving-body","tower",720,1800,
  `float h29=vStonePos.y-8.18;
   float k29=4.*(.28+.72*pow(clamp(1.-h29/6.3,0.,1.),.78));
   vec2 uv29=vec2(.5+(vStonePos.x+4.944533)/(.56*k29),(6.24-h29)/6.18);
   float face29=1.-smoothstep(.20,.34,abs(vStonePos.z-.090311-k29));`,
  "vec3(s29.x,s29.y,0.)"]
];
export function attachReliefs(engine){
 for(const [id,name,w,h,project,delta] of patches){
  const m=engine._v2ArchComponents.get(id)?.mesh?.material;
  if(!m||m.userData.trace29)continue;
  const uniform={value:null},enabled={value:0};
  const compile=m.onBeforeCompile, key=m.customProgramCacheKey();
  m.userData.trace29=true;
  m.customProgramCacheKey=()=>key+"_"+name;
  m.onBeforeCompile=function(shader,renderer){
    compile.call(this,shader,renderer);
    shader.uniforms.trace29=uniform;
    shader.uniforms.active29=enabled;
    shader.fragmentShader="uniform sampler2D trace29;\nuniform float active29;\n"+shader.fragmentShader.replace(
     "#include <lights_physical_fragment>",`
      ${project}
      float mask29=face29*active29*(1.-smoothstep(.004,.02,max(length(dFdx(vStonePos)),length(dFdy(vStonePos)))));
      mask29*=smoothstep(.0,.035,min(min(uv29.x,uv29.y),min(1.-uv29.x,1.-uv29.y)));
      vec2 s29=(texture2D(trace29,uv29).rg*255.-128.)/127.;
      vec3 d29=mat3(viewMatrix)*${delta};
      normal=normalize(normal+(d29-normal*dot(normal,d29))*mask29*.73);
      #include <lights_physical_fragment>`);
  };
  m.needsUpdate=true;
  if(engine.questProfile.isQuestOrMobileXr)continue;
  fetch("/assets/family31/"+name+"-31c.bin",{priority:"low"}).then(async r=>{
    if(!r.ok)throw Error(name);
    let b=new Uint8Array(await r.arrayBuffer());
    if(b[0]===31&&b[1]===139)b=new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
    if(b.length!==w*h*2)throw Error("Invalid relief "+name);
    const t=new THREE.DataTexture(b,w,h,THREE.RGFormat);
    t.generateMipmaps=true;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.needsUpdate=true;
    uniform.value=t;enabled.value=1;m.addEventListener("dispose",()=>t.dispose());engine.markDirty({motion:false});
  }).catch(console.warn);
 }
}
