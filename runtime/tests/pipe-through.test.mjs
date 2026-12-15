import test from "node:test";
import assert from "node:assert/strict";
import {EventBus,PipeThrough,SpeechOutputAdapter,VoiceProfile,AccessibilityAdapter,VisualBidirectionalAdapter,GoldenArmyIntegratedRuntime} from "../GoldenArmy_Nexus_Integrated_Runtime_v1.js";
import {GoldenArmyAssetBridge} from "../GoldenArmy_AssetBridge_v1.js";
import {applyHammerSlot,HAMMER_CORE,createHammerBank} from "../GoldenHammer_SoundBank_v1.js";
import {MicroDotBeaconTracker} from "../MicroDotBeaconTracker_v1.js";

test("pipe-through dispatches only registered commands",async()=>{
 const pipe=new PipeThrough();pipe.registerCommand({id:"TEST",execute:async({value})=>value+1});
 assert.equal(await pipe.execute("TEST",{value:4}),5);await assert.rejects(()=>pipe.execute("UNKNOWN"),/Unknown command/);
});
test("Golden Army runtime registers core commands and asset bridge packs",()=>{
 const runtime=new GoldenArmyIntegratedRuntime().install();const bridge=new GoldenArmyAssetBridge(runtime).install();const state=runtime.state();
 assert.ok(state.pipe.commands.includes("CMD-PIPE-EXEC-001"));assert.ok(state.pipe.commands.includes("CMD-SPEECH-OUTPUT-001"));
 assert.ok(state.pipe.packs.includes(HAMMER_CORE.id));assert.ok(state.pipe.commands.includes("CMD-MICRODOT-BEACON-001"));
});
test("Hammer bank exposes only source-mapped frequencies",()=>{
 const bank=createHammerBank();assert.equal(bank.length,128);assert.equal(bank[31].frequencyHz,963);assert.equal(bank[2].frequencyHz,211);
 assert.throws(()=>applyHammerSlot({route(){},setCarrierFreq(){}},3),/not source-mapped/);
 assert.throws(()=>applyHammerSlot({route(){},setCarrierFreq(){}},128),/out of range/);
 let hz=0;const result=applyHammerSlot({route(){},setCarrierFreq(v){hz=v}},31);assert.equal(hz,963);assert.equal(result.slot,31);
});
test("beacon tracker creates deterministic metadata markers and detects hits",()=>{
 const bus=new EventBus(),tracker=new MicroDotBeaconTracker({bus});const a=tracker.register({x:10,y:20,layer:"visual"}),b=tracker.register({x:10,y:20,layer:"visual"});
 assert.equal(a.id,b.id);assert.equal(tracker.hit({x:10,y:20}).length,1);assert.equal(tracker.snapshot().length,1);
});
test("speech output uses browser speech synthesis rather than pretending a tone is speech",()=>{
 const calls=[];class Utterance{constructor(text){this.text=text}}
 const adapter=new SpeechOutputAdapter({synthesis:{speak:u=>calls.push(u),cancel(){}},Utterance});
 const profile=new VoiceProfile({language:"en-US",rate:1.1,pitch:2});
 const result=adapter.speak("GAIA online",{profile});assert.equal(result.accepted,true);assert.equal(calls[0].text,"GAIA online");assert.equal(calls[0].rate,1.1);
});
test("accessibility adapter refuses to claim a native bridge when none exists",async()=>{
 const missing=new AccessibilityAdapter({id:"android.test"});await assert.rejects(()=>missing.connect(),/not configured/);
 const calls=[],real=new AccessibilityAdapter({transport:{connect:async()=>true,inspect:async()=>({nodes:2}),perform:async a=>{calls.push(a);return{performed:true}}}});
 assert.equal(await real.connect(),true);assert.deepEqual(await real.inspect(),{nodes:2});assert.deepEqual(await real.perform({action:"focus"}),{performed:true});assert.equal(calls.length,1);
});
test("OffscreenCanvas worker receives init before frame messages",async()=>{
 const originalWorker=globalThis.Worker,originalCreate=URL.createObjectURL,originalRevoke=URL.revokeObjectURL;
 const workers=[];globalThis.Worker=class{constructor(url){this.url=url;this.messages=[];workers.push(this)}postMessage(...args){this.messages.push(args)}};
 URL.createObjectURL=()=> "blob:gaia-test";URL.revokeObjectURL=()=>{};
 try{
  const canvas={clientWidth:640,clientHeight:360,transferControlToOffscreen:()=>({width:0,height:0,getContext:()=>({})})};
  const adapter=new VisualBidirectionalAdapter({canvas});const mode=await adapter.attachOffscreenRenderer((state,time,target,ctx)=>{});
  assert.equal(mode.mode,"offscreen-worker");assert.equal(workers[0].messages[0][0].type,"init");assert.equal(workers[0].messages[0][0].width,640);
  adapter.pushState({tick:1});assert.equal(workers[0].messages[1][0].type,"frame");
 }finally{globalThis.Worker=originalWorker;URL.createObjectURL=originalCreate;URL.revokeObjectURL=originalRevoke}
});
test("default adapter registry exposes stable identifiers",()=>{
 const runtime=new GoldenArmyIntegratedRuntime().install();runtime.adapters.installDefaults({canvas:null,video:null});
 const ids=runtime.state().pipe.adapters;
 assert.ok(ids.includes("visual.bidirectional"));assert.ok(ids.includes("screen.tracking"));
 assert.ok(ids.includes("android.accessibility.service"));assert.ok(ids.includes("chromeos.accessibility.bridge"));assert.ok(ids.includes("desktop.accessibility.bridge"));
});
test("high-frequency pointer and interim speech telemetry stays out of durable provenance",()=>{
 const runtime=new GoldenArmyIntegratedRuntime();runtime.bus.emit("screen.pointer",{x:1,y:2});runtime.bus.emit("speech.interim",{text:"partial"});
 assert.equal(runtime.ledger.records.length,0);runtime.bus.emit("speech.final",{text:"complete"});assert.equal(runtime.ledger.records.length,1);
});
test("Golden Army event bus records and dispatches events",()=>{
 const bus=new EventBus();let seen=null;bus.on("node.ready",e=>seen=e);const event=bus.emit("node.ready",{nodeId:"test"});
 assert.equal(seen.id,event.id);assert.equal(seen.payload.nodeId,"test");
});
