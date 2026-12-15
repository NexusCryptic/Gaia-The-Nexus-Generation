import test,{before,after} from "node:test";
import assert from "node:assert/strict";
import {spawn} from "node:child_process";
import {createServer} from "node:net";
import {mkdtemp,rm} from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import {fileURLToPath} from "node:url";

const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),"../..");
let child,base,stateDir,port;
async function freePort(){const s=createServer();await new Promise(r=>s.listen(0,"127.0.0.1",r));const p=s.address().port;await new Promise(r=>s.close(r));return p}
before(async()=>{
  stateDir=await mkdtemp(path.join(os.tmpdir(),"portalbook-test-"));port=await freePort();base="http://127.0.0.1:"+port;
  child=spawn(process.execPath,[path.join(root,"portalbook/runtime/server.mjs")],{cwd:root,env:{...process.env,PORTALBOOK_HOME:stateDir,PORTALBOOK_HOST:"127.0.0.1",PORTALBOOK_PORT:String(port)},stdio:["ignore","pipe","pipe"]});
  let ready=false,last="";
  for(let i=0;i<60;i++){if(child.exitCode!==null)throw new Error("PortalBook exited during startup: "+last);try{const r=await fetch(base+"/health");if(r.ok){ready=true;break}}catch{}await new Promise(r=>setTimeout(r,100))}
  assert.ok(ready,"PortalBook did not become ready");
});
after(async()=>{if(child&&!child.killed){child.kill("SIGTERM");await Promise.race([new Promise(r=>child.once("exit",r)),new Promise(r=>setTimeout(r,2500))])}if(stateDir)await rm(stateDir,{recursive:true,force:true})});

test("PortalBook serves local health, identity, UI and Golden Army module",async()=>{
  const health=await(await fetch(base+"/health")).json();assert.equal(health.status,"online");assert.equal(health.service,"portalbook-ga002");
  const identity=await(await fetch(base+"/api/v1/identity")).json();assert.match(identity.nodeId,/^[a-f0-9]{32}$/);assert.ok(identity.publicKey.includes("PUBLIC KEY"));
  const page=await fetch(base+"/");assert.equal(page.status,200);assert.match(await page.text(),/PortalBook|AbsorbedInfinity|GAIA/i);
  const module=await fetch(base+"/golden-army/immersive.mjs");assert.equal(module.status,200);assert.match(await module.text(),/DreamEngine/);
});
test("PortalBook accepts allowlisted loopback events and verifies ledger",async()=>{
  const event=await fetch(base+"/api/v1/events",{method:"POST",headers:{"content-type":"application/json","origin":base},body:JSON.stringify({type:"ARCHITECT_NOTE",note:"integration smoke test"})});
  assert.equal(event.status,201);const accepted=await event.json();assert.equal(accepted.accepted,true);assert.equal(accepted.seq,2);
  const verify=await(await fetch(base+"/api/v1/ledger/verify")).json();assert.equal(verify.valid,true);assert.equal(verify.checked,2);
  const bad=await fetch(base+"/api/v1/events",{method:"POST",headers:{"content-type":"application/json","origin":base},body:JSON.stringify({type:"UNSAFE_EXEC",note:"no"})});
  assert.equal(bad.status,400);
});
test("PortalBook serves live state and recent receipts",async()=>{
  const state=await(await fetch(base+"/api/v1/state")).json();assert.equal(state.node.id.length,32);assert.equal(state.ledger.sequence,2);
  const recent=await(await fetch(base+"/api/v1/ledger/recent")).json();assert.equal(recent.records.length,2);assert.equal(recent.records[0].type,"RUNTIME_STARTED");
});
