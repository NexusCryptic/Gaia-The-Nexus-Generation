"use strict";
const file=document.querySelector("#file");
const video=document.querySelector("#video");
const audio=document.querySelector("#audio");
const status=document.querySelector("#status");
let objectUrl=null;
document.querySelector("#source").addEventListener("submit",event=>{
  event.preventDefault();
  const selected=file.files && file.files[0];
  if(!selected)return;
  if(!/^(audio|video)\//.test(selected.type)){status.textContent="Unsupported media type.";return;}
  if(objectUrl)URL.revokeObjectURL(objectUrl);
  objectUrl=URL.createObjectURL(selected);
  video.hidden=!selected.type.startsWith("video/");
  audio.hidden=!selected.type.startsWith("audio/");
  (video.hidden?audio:video).src=objectUrl;
  status.textContent="Loaded locally: "+selected.name+" · "+selected.type;
});
async function refresh(){
  try{
    const response=await fetch("/api/atlas/capabilities",{headers:{"Accept":"application/json"}});
    if(!response.ok)throw new Error("Atlas returned HTTP "+response.status);
    const data=await response.json();
    document.querySelector("#atlas").textContent="Atlas registry "+data.registry_version+" · "+data.providers.length+" capability domains. Remote adapters are enabled only when configured.";
  }catch(error){document.querySelector("#atlas").textContent="Atlas unavailable: "+error.message;}
}
document.querySelector("#refresh").addEventListener("click",refresh);
refresh();
if("serviceWorker" in navigator)navigator.serviceWorker.register("/webtv/sw.js").catch(()=>{});
window.addEventListener("pagehide",()=>{if(objectUrl)URL.revokeObjectURL(objectUrl);});
