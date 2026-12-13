// Worker-owned canvas so scene decoding and shader preparation do not drive this clock.
let w,h,canvas;
self.onmessage=async({data})=>{
 w=data.w;h=data.h;
 if(!data.canvas)return;
 canvas=data.canvas;
 const g=canvas.getContext("2d",{desynchronized:true});
 const response=await fetch("/assets/loading/outline-19.bin");
 if(!response.ok||!g)throw Error("No wireframe");
 const a=new Int16Array(await response.arrayBuffer());
 const start=performance.now();
 let ready=false;
 function frame(){
   const t=data.reduced?5:(performance.now()-start)/1000;
   if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;}
   g.clearRect(0,0,w,h);g.save();g.translate(w*.5,h*.575);
   const angle=.5+t*.22,c=Math.cos(angle),s=Math.sin(angle),k=Math.min(w/26,h/33);
   const rise=Math.min(1,.04+t*.57);

   const project=(x,y,z,move)=>g[move?"moveTo":"lineTo"](k*(z*c-x*s),k*((x*c+z*s)*.28-y*.96));
   g.beginPath();
   for(let i=-48;i<=48;i+=2){
    project(i,0,-64,true);project(i,0,64);
    project(-64,0,i,true);project(64,0,i);
   }
   g.strokeStyle="rgba(122,218,216,.13)";g.lineWidth=.68;g.stroke();
   for(let i=0;i<6;i++){
    g.beginPath();g.ellipse(0,0,k*(12+i*.44),k*(12+i*.44)*.28,0,angle+i,angle+i+4.5);
    g.strokeStyle=i%2?"#dfb777a0":"#87dee475";g.stroke();
   }
   for(let pass=0;pass<2;pass++){
    g.beginPath();
    for(let i=0;i<a.length;i+=6){
     if(a[i+1]>rise*1650)break;
     if((a[i]*c+a[i+2]*s>=0)!==Boolean(pass))continue;
     project(a[i]/100,a[i+1]/100,a[i+2]/100,true);
     project(a[i+3]/100,a[i+4]/100,a[i+5]/100);
    }
    g.strokeStyle=pass?"#f7d49baf":"#77d6e05a";g.lineWidth=.72;g.stroke();
   }
   g.restore();
   if(!ready){postMessage("ready");ready=true;}
   if(!data.reduced)requestAnimationFrame(frame);
 }
 frame();
};
