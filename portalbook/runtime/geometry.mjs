export const AXES=Object.freeze(["X","Y","Z","W"]);
export function rotate(a,b,t){const c=Math.cos(t),s=Math.sin(t);return[a*c-b*s,a*s+b*c]}
export function project4D(v,{angle=0,scale=1}={}){if(!Array.isArray(v)||v.length!==4||v.some(x=>!Number.isFinite(x)))throw new TypeError("Expected four finite coordinates");const[x0,y0,z0,w0]=v;const[x,y]=rotate(x0,y0,angle);const[z,w]=rotate(z0,w0,angle*.61803398875);const p=3.5/Math.max(.25,3.5-w),d=4.5/Math.max(.25,4.5-z*p);return{x:x*p*d*scale,y:y*p*d*scale,depth:d,w}}
export function tesseractVertices(){return Array.from({length:16},(_,i)=>[i&1?.5:-.5,i&2?.5:-.5,i&4?.5:-.5,i&8?.5:-.5])}
export function tesseractEdges(){const e=[];for(let i=0;i<16;i++)for(let b=0;b<4;b++)if(!(i&(1<<b)))e.push([i,i|(1<<b)]);return e}
