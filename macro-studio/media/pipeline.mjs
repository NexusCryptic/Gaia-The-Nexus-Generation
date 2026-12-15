export const MAX_MEDIA_BYTES=512*1024*1024;
export function classifyMedia(file){
  const type=String(file?.type||"").toLowerCase();
  if(type.startsWith("image/"))return"image";
  if(type.startsWith("video/"))return"video";
  if(type.startsWith("audio/"))return"audio";
  throw new TypeError("Unsupported media type. Choose an image, video, or audio file.");
}
export function formatBytes(value){
  if(!Number.isFinite(value)||value<0)throw new TypeError("Byte count must be a non-negative number.");
  if(value===0)return"0 B";const units=["B","KB","MB","GB","TB"],i=Math.min(units.length-1,Math.floor(Math.log(value)/Math.log(1024)));
  return(value/Math.pow(1024,i)).toFixed(i?2:0)+" "+units[i];
}
export function validateRange(start,end,duration){
  const a=Number(start),b=Number(end),d=Number(duration);
  if(!Number.isFinite(d)||d<=0)throw new RangeError("Media duration must be available and positive.");
  if(!Number.isFinite(a)||!Number.isFinite(b)||a<0||b<=a||b>d+0.05)throw new RangeError("Trim range must satisfy 0 ≤ start < end ≤ duration.");
  return{start:a,end:Math.min(b,d),duration:d};
}
export async function sha256Blob(blob,cryptoApi=globalThis.crypto){
  if(!blob||typeof blob.arrayBuffer!=="function")throw new TypeError("A Blob or File is required.");
  if(blob.size>MAX_MEDIA_BYTES)throw new RangeError("Browser hashing is limited to 512 MiB per asset.");
  if(!cryptoApi?.subtle)throw new Error("Web Crypto SHA-256 is unavailable; use localhost or a secure browser context.");
  const digest=await cryptoApi.subtle.digest("SHA-256",await blob.arrayBuffer());
  return Array.from(new Uint8Array(digest),b=>b.toString(16).padStart(2,"0")).join("");
}
export function createMediaReceipt({source,output,sourceSha256,outputSha256,operation,parameters={}}){
  if(!source||!output)throw new TypeError("Source and output metadata are required.");
  for(const [label,value] of [["sourceSha256",sourceSha256],["outputSha256",outputSha256]])
    if(!/^[a-f0-9]{64}$/i.test(String(value||"")))throw new TypeError(label+" must be a SHA-256 hex digest.");
  return Object.freeze({
    schema:"gaia.media.receipt.v1",createdAt:new Date().toISOString(),operation:String(operation),
    source:{name:String(source.name||"asset").slice(0,240),mime:String(source.type||"application/octet-stream").slice(0,120),bytes:Number(source.size)||0,sha256:sourceSha256.toLowerCase()},
    output:{name:String(output.name||"processed-media").slice(0,240),mime:String(output.type||"application/octet-stream").slice(0,120),bytes:Number(output.size)||0,sha256:outputSha256.toLowerCase()},
    parameters
  });
}
export async function renderImageBlob(file,{brightness=100,contrast=100,saturation=100,format="image/png",quality=.92}={}){
  if(typeof createImageBitmap!=="function"||typeof document==="undefined")throw new Error("Canvas image processing is unavailable in this browser.");
  const bitmap=await createImageBitmap(file),canvas=document.createElement("canvas");
  canvas.width=bitmap.width;canvas.height=bitmap.height;
  const ctx=canvas.getContext("2d",{alpha:true});if(!ctx)throw new Error("2D canvas context unavailable.");
  ctx.filter="brightness("+brightness+"%) contrast("+contrast+"%) saturate("+saturation+"%)";
  ctx.drawImage(bitmap,0,0);bitmap.close?.();
  const blob=await new Promise(resolve=>canvas.toBlob(resolve,format,quality));
  if(!blob)throw new Error("Browser could not encode the processed image.");
  return{blob,width:canvas.width,height:canvas.height};
}
function seek(element,time){
  if(Math.abs((element.currentTime||0)-time)<.015)return Promise.resolve();
  return new Promise((resolve,reject)=>{
    const done=()=>{cleanup();resolve()},fail=()=>{cleanup();reject(new Error("Media seek failed."))};
    const cleanup=()=>{element.removeEventListener("seeked",done);element.removeEventListener("error",fail)};
    element.addEventListener("seeked",done,{once:true});element.addEventListener("error",fail,{once:true});
    element.currentTime=time;
  });
}
export async function recordMediaRange(element,{start,end,MediaRecorderCtor=globalThis.MediaRecorder}={}){
  if(!element)throw new TypeError("Media element is required.");
  const range=validateRange(start,end,element.duration);
  if(typeof MediaRecorderCtor!=="function")throw new Error("MediaRecorder is unavailable in this browser.");
  const capture=element.captureStream||element.mozCaptureStream;
  if(typeof capture!=="function")throw new Error("This browser cannot capture a local media element for trimming.");
  await seek(element,range.start);
  const stream=capture.call(element);
  const candidates=element.tagName==="AUDIO"?["audio/webm;codecs=opus","audio/webm"]:["video/webm;codecs=vp9,opus","video/webm;codecs=vp8,opus","video/webm"];
  const mimeType=candidates.find(t=>MediaRecorderCtor.isTypeSupported?.(t))||"";
  let recorder;
  try{recorder=mimeType?new MediaRecorderCtor(stream,{mimeType}):new MediaRecorderCtor(stream)}catch(error){stream.getTracks().forEach(t=>t.stop());throw error}
  const chunks=[];
  const result=new Promise((resolve,reject)=>{
    recorder.ondataavailable=e=>{if(e.data?.size)chunks.push(e.data)};
    recorder.onerror=e=>reject(e.error||new Error("MediaRecorder failed."));
    recorder.onstop=()=>resolve(new Blob(chunks,{type:recorder.mimeType||mimeType||"application/octet-stream"}));
  });
  const stop=()=>{if(recorder.state!=="inactive")recorder.stop()};
  const check=()=>{if(element.currentTime>=range.end) {element.pause();stop()}};
  element.addEventListener("timeupdate",check);
  element.addEventListener("ended",stop,{once:true});
  try{
    recorder.start(200);
    await element.play();
    await result;
  }catch(error){stop();await result.catch(()=>{});throw error}
  finally{
    element.removeEventListener("timeupdate",check);
    element.removeEventListener("ended",stop);
    stream.getTracks().forEach(t=>t.stop());
  }
  return new Blob(chunks,{type:recorder.mimeType||mimeType||"application/octet-stream"});
}
