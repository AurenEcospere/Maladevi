// Native viewers must open in the same user gesture as the link click.
export function arTarget(era,platform,where) {
  const base=new URL("/assets/temple-ar-29/"+era,where);
  if(platform==="ios")return base.href+".usdz";
  if(platform!=="android")return null;
  const fallback=new URL(where);
  fallback.searchParams.set("arFallback","1");
  fallback.searchParams.set("t",era==="complete"?"0.475":"1");
  const file=encodeURIComponent(base.href+".glb");
  return "intent://arvr.google.com/scene-viewer/1.0?file="+file+"&mode=ar_only&title=Maladevi%20Temple#Intent;scheme=https;package=com.google.ar.core;action=android.intent.action.VIEW;S.browser_fallback_url="+encodeURIComponent(fallback.href)+";end;";
}
export function showTempleAR(state,pause,returnTo3D){
  const hi=state.lang==="hi";
  const pick=(en,hindi)=>hi?hindi:en;
  const platform=/Android/i.test(navigator.userAgent)?"android":
    (/iPhone|iPad|iPod/.test(navigator.userAgent)||navigator.platform==="MacIntel"&&navigator.maxTouchPoints>1)
    && document.createElement("a").relList.supports?.("ar")?"ios":null;
  const host=document.getElementById("ar-choices");
  host.replaceChildren();
  document.getElementById("xr-ar-pill").textContent=pick("2. Temple in your space","2. अपने स्थान में मंदिर");
  document.getElementById("ar-help").textContent=platform?
    pick("Choose a temple, then point your camera at a clear, flat surface.","मंदिर चुनें और कैमरा समतल सतह पर रखें।"):
    pick("For AR, open this page in Chrome on Android or Safari on iPhone. You can explore both eras in 3D here.","AR के लिए Android पर Chrome या iPhone पर Safari में खोलें। यहाँ दोनों काल 3D में देखें।");
  for(const era of (state.timelineT<.65?["complete","current"]:["current","complete"])){
    const a=document.createElement(platform?"a":"button");
    const label=era==="complete"?pick("Completed","पूर्ण मंदिर"):pick("Present day","वर्तमान");
    a.className="secondary-btn";
    if(platform){
      a.href=arTarget(era,platform,location.href);
      if(platform==="ios"){
        a.rel="ar";
        const img=document.createElement("img");img.alt="";img.width=1;img.height=1;
        img.src="data:image/gif;base64,R0lGODlhAQABAAD/ACwAAAAAAQABAAACADs=";
        a.append(img);
      }
      a.onclick=()=>pause();
    } else {a.type="button";a.onclick=()=>returnTo3D(era);}
    const title=label+" · "+(platform?"AR":"3D");
    if(platform==="ios"){a.dataset.title=title;a.setAttribute("aria-label",title);}
    else a.textContent=title;
    host.append(a);
  }
  document.getElementById("ar-note").textContent=platform?pick("Temple only. Close the AR viewer to return.","केवल मंदिर। वापस जाने के लिए AR बंद करें।"):"";
}
