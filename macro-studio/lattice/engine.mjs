export const LATTICE_SCHEMA=1;
export const MAX_CELLS=10000, MAX_NEIGHBORS=64, MAX_BYTES=5*1024*1024;
const ID=/^[A-Za-z0-9][A-Za-z0-9._:-]{0,127}$/;
const need=(ok,msg)=>{if(!ok)throw new TypeError(msg)};
const bytes=s=>new TextEncoder().encode(s).byteLength;
const canonical=v=>Array.isArray(v)?"["+v.map(canonical).join(",")+"]":v&&typeof v==="object"?"{"+Object.keys(v).sort().map(k=>JSON.stringify(k)+":"+canonical(v[k])).join(",")+"}":JSON.stringify(v);
export function serializeCells(cells){
 need(Array.isArray(cells),"cells must be an array");
 return JSON.stringify({schemaVersion:LATTICE_SCHEMA,cells:cells.map(c=>({id:c.id,energy:Number(c.energy??0),state:String(c.state??"active"),neighbors:(c.neighbors??[]).map(n=>typeof n==="string"?n:n?.id)}))});
}
export function deserializeCells(input,limits={}){
 const text=typeof input==="string"?input:JSON.stringify(input);
 need(typeof text==="string","payload must be JSON");need(bytes(text)<=(limits.maxBytes??MAX_BYTES),"payload exceeds byte limit");
 let data;try{data=JSON.parse(text)}catch{throw new TypeError("invalid JSON payload")}
 const records=Array.isArray(data)?data:data?.cells;
 need((Array.isArray(data)||data?.schemaVersion===LATTICE_SCHEMA),"unsupported schema version");
 need(Array.isArray(records),"cells array required");need(records.length<=(limits.maxCells??MAX_CELLS),"cell count exceeds limit");
 const map=new Map();
 for(const r of records){
  need(r&&typeof r==="object"&&!Array.isArray(r),"invalid cell record");
  need(typeof r.id==="string"&&ID.test(r.id),"invalid cell id");need(!map.has(r.id),"duplicate cell id: "+r.id);
  const energy=Number(r.energy??0);need(Number.isFinite(energy)&&energy>=0&&energy<=1e6,"invalid cell energy");
  const ns=r.neighbors??[];need(Array.isArray(ns)&&ns.length<=MAX_NEIGHBORS,"invalid neighbor list");
  ns.forEach(id=>need(typeof id==="string"&&ID.test(id),"invalid neighbor id"));
  map.set(r.id,{id:r.id,energy,state:String(r.state??"active").slice(0,80),neighbors:[]});
 }
 for(const r of records){const c=map.get(r.id),ids=r.neighbors??[];need(new Set(ids).size===ids.length,"duplicate neighbor reference");
  c.neighbors=ids.map(id=>{const n=map.get(id);need(n,"dangling neighbor reference: "+r.id+" -> "+id);return n;});}
 return [...map.values()];
}
export async function sha256(text){
 need(globalThis.crypto?.subtle,"Web Crypto unavailable");
 const d=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(text));
 return [...new Uint8Array(d)].map(x=>x.toString(16).padStart(2,"0")).join("");
}
export class AppendOnlyLedger{
 constructor({storage=null,key="gaia:v11:ledger"}={}){this.storage=storage;this.key=key;this.records=[]}
 async append(type,payload={}){const prev=this.records.at(-1),body={sequence:this.records.length+1,timestamp:new Date().toISOString(),type,payload,previousHash:prev?.hash??"GENESIS"};
  const receipt=Object.freeze({...body,hash:await sha256(canonical(body))});this.records.push(receipt);this.storage?.setItem(this.key,JSON.stringify(this.records));return receipt}
 export(){return JSON.stringify(this.records,null,2)}
}
export class RecoveryVault{
 constructor({storage,prefix="gaia:v11:snapshot:",peerSnapshots=async()=>[]}={}){need(storage?.getItem&&storage?.setItem,"Storage adapter required");this.storage=storage;this.prefix=prefix;this.peerSnapshots=peerSnapshots}
 async save(layer,cells,metadata={}){need(["L1","L2","L3"].includes(layer),"invalid recovery layer");
  const body={schemaVersion:LATTICE_SCHEMA,layer,savedAt:new Date().toISOString(),metadata,payload:JSON.parse(serializeCells(cells))};
  const envelope={...body,digest:await sha256(canonical(body))};this.storage.setItem(this.prefix+layer,JSON.stringify(envelope));return envelope}
 async verify(e){if(!e||e.schemaVersion!==LATTICE_SCHEMA||!e.payload)return null;const{digest,...body}=e;
  if(!digest||await sha256(canonical(body))!==digest)return null;
  try{return{layer:e.layer,savedAt:e.savedAt,metadata:e.metadata??{},cells:deserializeCells(e.payload)}}catch{return null}}
 async restore(){const found=[];for(const layer of ["L1","L2","L3"]){const raw=this.storage.getItem(this.prefix+layer);if(raw){try{const v=await this.verify(JSON.parse(raw));if(v)found.push(v)}catch{}}}
  const peers=await this.peerSnapshots().catch(()=>[]);for(const p of Array.isArray(peers)?peers:[]){const v=await this.verify(p).catch(()=>null);if(v)found.push(v)}
  found.sort((a,b)=>Date.parse(b.savedAt)-Date.parse(a.savedAt));return found[0]??null}
}
export class CortexFusion{
 constructor({adapters={},arbiter=null}={}){this.adapters=adapters;this.arbiter=arbiter}
 async debate(input,context={}){const{A,B,C}=this.adapters;need(A?.propose&&B?.critique&&C?.improve,"real A/B/C model adapters must be configured");
  const proposal=await A.propose(input,context),critique=await B.critique({input,proposal,context}),revision=await C.improve({input,proposal,critique,context});
  const decision=this.arbiter?await this.arbiter({input,proposal,critique,revision,context}):{selected:revision,rationale:"revised candidate; no separate arbiter configured"};
  return{proposal,critique,revision,decision,providerState:"connected-by-caller"}}
}
export class EvolutionGate{
 constructor({ledger=new AppendOnlyLedger(),validator=async()=>({ok:false,reason:"validator not configured"})}={}){this.ledger=ledger;this.validator=validator;this.proposals=new Map()}
 async propose({id,patch,rationale,source="runtime"}){need(typeof id==="string"&&ID.test(id),"invalid proposal id");need(!this.proposals.has(id),"proposal exists");
  const p=Object.freeze({id,patch,rationale:String(rationale??""),source,status:"PROPOSED"});this.proposals.set(id,p);await this.ledger.append("EVOLUTION_PROPOSED",{id,source});return p}
 async validate(id){const p=this.proposals.get(id);need(p,"proposal missing");const result=await this.validator(p),status=result?.ok===true?"VALIDATED":"REJECTED";
  const next=Object.freeze({...p,status,validation:result??null});this.proposals.set(id,next);await this.ledger.append("EVOLUTION_"+status,{id,validation:result??null});return next}
 async promote(id,{approved=false}={}){const p=this.proposals.get(id);need(p,"proposal missing");need(p.status==="VALIDATED","only validated proposals can be promoted");need(approved===true,"explicit human approval required");
  const next=Object.freeze({...p,status:"PROMOTED"});this.proposals.set(id,next);await this.ledger.append("EVOLUTION_PROMOTED",{id,approval:"explicit-human"});return next}
}
export class MeshRuntime{
 constructor({cells=[],cycleLength=60,onCycle=async()=>{},ledger=new AppendOnlyLedger()}={}){need(Number.isInteger(cycleLength)&&cycleLength>0,"invalid cycle length");this.cells=cells;this.cycleLength=cycleLength;this.onCycle=onCycle;this.ledger=ledger;this.tickCount=0}
 async tick(count=1){need(Number.isInteger(count)&&count>=1&&count<=10000,"invalid tick count");const cycles=[];
  for(let i=0;i<count;i++){this.tickCount++;if(this.tickCount%this.cycleLength===0){const c={tick:this.tickCount,cellCount:this.cells.length,modes:["L1_OBSERVE","L2_COMPARE","L3_PROPOSE","ARB_RESOLVE"]};await this.ledger.append("GOVERNANCE_CYCLE",c);cycles.push(await this.onCycle(c,this))}}
  return{tickCount:this.tickCount,cycles}}
 replaceCells(cells){need(Array.isArray(cells),"cells must be an array");this.cells=cells;return cells.length}
}
