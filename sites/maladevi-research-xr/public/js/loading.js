(()=>{
 const canvas=document.getElementById("survey-drawing"),overlay=document.getElementById("loading-overlay");
 const retry=document.getElementById("loading-retry");
 if(!canvas.transferControlToOffscreen||!window.Worker||overlay.hidden)return;
 const reduced=matchMedia("(prefers-reduced-motion: reduce)");
 const size=()=>{
   const scale=Math.min(1,1280/innerWidth,900/innerHeight);
   return {w:Math.round(innerWidth*scale),h:Math.round(innerHeight*scale)};
 };
 let worker;
 const resize=()=>worker?.postMessage(size());
 const observer=new MutationObserver(()=>{if(overlay.hidden||!retry.hidden)stop()});
 function stop(){
   observer.disconnect();worker?.terminate();worker=null;
   removeEventListener("resize",resize);overlay.classList.remove("drawing");
 }
 try{
   worker=new Worker("/js/wireframe.js?v=26a");
   worker.onerror=stop;
   worker.onmessage=()=>{if(worker&&!overlay.hidden)overlay.classList.add("drawing")};
   const target=canvas.transferControlToOffscreen();
   worker.postMessage({...size(),canvas:target,reduced:reduced.matches},[target]);
   addEventListener("resize",resize);
   for(const el of [overlay,retry])observer.observe(el,{attributes:true,attributeFilter:["hidden"]});
 }catch{stop();}
})();
