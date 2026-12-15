/*
© 2026 Hamilton Brandon / Golden Army Protocol - All Rights Reserved
Project: The Nexus Generation: GaiaSSoul
SERIES: The Nexus of Gaia
ID: 137451921129154222|040592|433855274

Golden Army / Nexus Integrated Runtime v1
Pipe-through integration layer for commands, code/audio packs, speech, visual I/O,
screen tracking, accessibility, adapters, and provenance.
*/
export const RUNTIME_VERSION = '1.0.0';
export const COMMAND_NAMESPACE = 'NEXUS_COMMAND_REGISTRY';
export const COPYRIGHT = '© 2026 Hamilton Brandon / Golden Army Protocol - All Rights Reserved | Project: The Nexus Generation: GaiaSSoul | SERIES: The Nexus of Gaia | ID: 137451921129154222|040592|433855274';
const now=()=>Date.now();
const uid=(p='evt')=>p+'_'+now()+'_'+Math.random().toString(36).slice(2,8);

export class EventBus{
  constructor(){this.listeners=new Map();}
  on(type,fn){if(!this.listeners.has(type))this.listeners.set(type,new Set());this.listeners.get(type).add(fn);return()=>this.listeners.get(type)?.delete(fn);}
  emit(type,payload={}){const event={id:uid(type),type,timestamp:now(),payload};for(const fn of this.listeners.get(type)||[])fn(event);for(const fn of this.listeners.get('*')||[])fn(event);return event;}
}
export class PipeThrough{
  constructor({bus=new EventBus(),ledger=null}={}){this.bus=bus;this.ledger=ledger;this.commands=new Map();this.adapters=new Map();this.packs=new Map();}
  registerCommand(command){if(!command?.id)throw new Error('command.id required');this.commands.set(command.id,{...command,registeredAt:now()});this.bus.emit('command.registered',command);return command.id;}
  registerAdapter(adapter){if(!adapter?.id)throw new Error('adapter.id required');this.adapters.set(adapter.id,adapter);this.bus.emit('adapter.registered',{id:adapter.id,capabilities:adapter.capabilities||[]});return adapter.id;}
  registerPack(pack){if(!pack?.id)throw new Error('pack.id required');this.packs.set(pack.id,pack);this.bus.emit('pack.registered',{id:pack.id,type:pack.type});return pack.id;}
  async execute(id,input={},ctx={}){const command=this.commands.get(id);if(!command)throw new Error('Unknown command: '+id);const event=this.bus.emit('command.invoke',{commandId:id,input,ctx});const output=await command.execute(input,{...ctx,event,bus:this.bus,pipes:this});this.bus.emit('command.complete',{commandId:id,eventId:event.id,output});return output;}
  async adapt(id,operation,payload={},ctx={}){const adapter=this.adapters.get(id);if(!adapter)throw new Error('Unknown adapter: '+id);if(typeof adapter[operation]!=='function')throw new Error('Adapter '+id+' does not implement '+operation);this.bus.emit('adapter.invoke',{adapterId:id,operation,payload});return adapter[operation](payload,ctx);}
  getState(){return{commands:[...this.commands.keys()],adapters:[...this.adapters.keys()],packs:[...this.packs.keys()]};}
}
export class ProvenanceLedger{
  constructor(){this.records=[];}
  append(type,data){const record={id:uid('prov'),type,timestamp:now(),data};this.records.push(record);return record;}
  export(){return JSON.stringify({version:1,records:this.records},null,2);}
}
export class CodePack{
  constructor({id,name,version,commands=[],modules=[],metadata={}}){Object.assign(this,{id,name,version,commands,modules,metadata,type:'code'});}
  install(pipe){for(const c of this.commands)pipe.registerCommand(c);return this.id;}
}
export class AudioPack{
  constructor({id,name,version,recipes={},samples=[],metadata={}}){Object.assign(this,{id,name,version,recipes,samples,metadata,type:'audio'});}
  install(pipe){return pipe.registerPack(this);}
}
export class VoiceProfile{
  constructor({id,name,language='en-US',baseFrequency=180,range=.22,breath=.08,warmth=.4,brightness=.35,rate=1,pitch=0}={}){Object.assign(this,{id:id||uid('voice'),name:name||'Nexus Voice',language,baseFrequency,range,breath,warmth,brightness,rate,pitch});}
}
export class NexusSynth{
  constructor({audioContext=null,bus=new EventBus()}={}){this.ctx=audioContext;this.bus=bus;this.master=null;this.channels=new Map();this.profile=new VoiceProfile({});this.state={carrierFreq:180,gain:.15,cutoff:5200,q:.7,damp:.1,rate:1,pitch:0};}
  ensure(){if(!this.ctx)this.ctx=new(globalThis.AudioContext||globalThis.webkitAudioContext)();if(!this.master){this.master=this.ctx.createGain();this.master.gain.value=this.state.gain;this.master.connect(this.ctx.destination);}return this.ctx;}
  route(name,{gain=1,pan=0,cutoff=5200,q=.7,damp=.1}={}){const ctx=this.ensure(),input=ctx.createGain(),filter=ctx.createBiquadFilter(),comp=ctx.createDynamicsCompressor(),panner=ctx.createStereoPanner();filter.type='lowpass';filter.frequency.value=cutoff;filter.Q.value=q;comp.threshold.value=-18;comp.ratio.value=3;panner.pan.value=pan;input.gain.value=gain*(1-damp);input.connect(filter).connect(comp).connect(panner).connect(this.master);this.channels.set(name,{input,filter,comp,panner,damp});return name;}
  setCarrierFreq(hz){this.state.carrierFreq=Math.max(20,Math.min(20000,hz));this.bus.emit('audio.carrierFreq',{hz:this.state.carrierFreq});}
  applyNeuralState(n={}){const energy=Number(n.energy??.5),coherence=Number(n.coherence??.5),focus=Number(n.focus??.5),damp=Number(n.damp??.1);this.setCarrierFreq(80+energy*520+coherence*220);this.state.cutoff=700+focus*9000;this.state.q=.5+coherence*8;this.state.damp=Math.max(0,Math.min(.95,damp));for(const c of this.channels.values()){c.filter.frequency.value=this.state.cutoff;c.filter.Q.value=this.state.q;c.input.gain.value=Math.max(.001,1-this.state.damp);}this.bus.emit('audio.neuralState',{...this.state});return{...this.state};}
  createVoiceProfile(params){this.profile=new VoiceProfile(params);this.bus.emit('voice.profile.created',this.profile);return this.profile;}
  speak(text,{profile=this.profile,channel='voice',durationHint=.12}={}){const ctx=this.ensure();if(!this.channels.has(channel))this.route(channel,{gain:.7,cutoff:7000,damp:.08});const t=ctx.currentTime,osc=ctx.createOscillator(),lfo=ctx.createOscillator(),lfoGain=ctx.createGain(),gain=ctx.createGain();osc.type='sawtooth';osc.frequency.value=profile.baseFrequency*Math.pow(2,profile.pitch/12);lfo.frequency.value=4.5;lfoGain.gain.value=profile.baseFrequency*profile.range;lfo.connect(lfoGain).connect(osc.frequency);gain.gain.setValueAtTime(.0001,t);gain.gain.exponentialRampToValueAtTime(.15,t+.02);gain.gain.exponentialRampToValueAtTime(.0001,t+durationHint);osc.connect(gain).connect(this.channels.get(channel).input);osc.start(t);lfo.start(t);osc.stop(t+durationHint+.03);lfo.stop(t+durationHint+.03);this.bus.emit('voice.synthesis',{text,profileId:profile.id,channel});return{text,profileId:profile.id,channel};}
}
export class SpeechAdapter{
  constructor({bus=new EventBus(),lang='en-US'}={}){this.bus=bus;this.lang=lang;this.recognition=null;}
  async start({continuous=true,interimResults=true}={}){const C=globalThis.SpeechRecognition||globalThis.webkitSpeechRecognition;if(!C)throw new Error('SpeechRecognition unavailable; use a platform adapter.');this.recognition=new C();this.recognition.lang=this.lang;this.recognition.continuous=continuous;this.recognition.interimResults=interimResults;this.recognition.onresult=e=>{for(let i=e.resultIndex;i<e.results.length;i++){const r=e.results[i];this.bus.emit(r.isFinal?'speech.final':'speech.interim',{text:r[0].transcript,confidence:r[0].confidence});}};this.recognition.onerror=e=>this.bus.emit('speech.error',{error:e.error});this.recognition.onend=()=>this.bus.emit('speech.end');this.recognition.start();return true;}
  stop(){this.recognition?.stop();}
}
export class SpeechOutputAdapter{
  constructor({bus=new EventBus(),synthesis=globalThis.speechSynthesis,Utterance=globalThis.SpeechSynthesisUtterance}={}){this.bus=bus;this.synthesis=synthesis;this.Utterance=Utterance;}
  available(){return !!(this.synthesis&&this.Utterance);}
  speak(text,{profile=new VoiceProfile({}),voiceName=null}={}){
    if(!this.available())throw new Error("Browser speech synthesis is unavailable; configure a platform speech output adapter.");
    const utterance=new this.Utterance(String(text));utterance.lang=profile.language||"en-US";
    utterance.rate=Math.max(.5,Math.min(2,Number(profile.rate)||1));utterance.pitch=Math.max(.5,Math.min(2,1+(Number(profile.pitch)||0)/12));utterance.volume=1;
    if(voiceName){const voice=this.synthesis.getVoices?.().find(v=>v.name===voiceName);if(!voice)throw new Error("Requested system voice is unavailable: "+voiceName);utterance.voice=voice;}
    this.synthesis.speak(utterance);this.bus.emit("speech.output.started",{textLength:String(text).length,language:utterance.lang,voice:utterance.voice?.name||"system-default"});
    return{accepted:true,language:utterance.lang,voice:utterance.voice?.name||"system-default"};
  }
  cancel(){this.synthesis?.cancel?.();this.bus.emit("speech.output.cancelled",{});}
}
export class VisualBidirectionalAdapter{
  constructor({canvas,video=null,bus=new EventBus()}={}){this.id='visual.bidirectional';this.canvas=canvas;this.video=video;this.bus=bus;this.stream=null;this.worker=null;}
  async captureScreen(){if(!navigator.mediaDevices?.getDisplayMedia)throw new Error('Screen capture unavailable.');this.stream=await navigator.mediaDevices.getDisplayMedia({video:{frameRate:{ideal:30,max:60}},audio:true});if(this.video){this.video.srcObject=this.stream;await this.video.play().catch(()=>{});}this.bus.emit('screen.capture.started',{tracks:this.stream.getTracks().map(t=>t.kind)});return this.stream;}
  stopScreen(){this.stream?.getTracks().forEach(t=>t.stop());this.stream=null;this.bus.emit('screen.capture.stopped');}
  async attachOffscreenRenderer(renderFn){
    if(!this.canvas?.transferControlToOffscreen||typeof Worker==="undefined")return{mode:"2d-fallback"};
    if(typeof renderFn!=="function")throw new TypeError("renderFn must be a function");
    const off=this.canvas.transferControlToOffscreen();
    const workerCode=`let canvas=null,ctx=null;
      onmessage=e=>{
        const d=e.data||{};
        if(d.type==="init"){canvas=d.canvas;canvas.width=d.width||canvas.width;canvas.height=d.height||canvas.height;ctx=canvas.getContext("2d");return;}
        if(d.type==="frame"&&ctx){try{(${renderFn.toString()})(d.state,d.time,canvas,ctx);}catch(error){postMessage({type:"render-error",message:String(error)});}}
      };`;
    const blob=new Blob([workerCode],{type:"text/javascript"});
    const url=URL.createObjectURL(blob);
    this.worker=new Worker(url);
    this.worker.onerror=()=>this.bus.emit("visual.worker.error",{message:"Offscreen renderer worker failed"});
    this.worker.postMessage({type:"init",canvas:off,width:this.canvas.clientWidth||1280,height:this.canvas.clientHeight||720},[off]);
    URL.revokeObjectURL(url);
    return{mode:"offscreen-worker"};
  }
  pushState(state){this.worker?.postMessage({type:"frame",state,time:performance.now()});this.bus.emit("visual.state.out",{state});}
}
export class AccessibilityAdapter{
  constructor({id="accessibility.generic",bus=new EventBus(),transport=null}={}){this.id=id;this.bus=bus;this.transport=transport;this.connected=false;}
  async connect(){if(!this.transport||typeof this.transport.connect!=="function")throw new Error("Native accessibility bridge is not configured: "+this.id);const result=await this.transport.connect();this.connected=result!==false;if(this.connected)this.bus.emit("accessibility.connected",{adapter:this.id});return this.connected;}
  async inspect(){if(!this.connected||typeof this.transport?.inspect!=="function")throw new Error("Connected native accessibility inspect capability is unavailable: "+this.id);return this.transport.inspect();}
  async perform(action){if(!this.connected||typeof this.transport?.perform!=="function")throw new Error("Connected native accessibility action capability is unavailable: "+this.id);const result=await this.transport.perform(action);this.bus.emit("accessibility.action",{adapter:this.id,action,result});return result;}
}
export class AndroidAccessibilityAdapter extends AccessibilityAdapter{constructor(opts={}){super({id:'android.accessibility.service',...opts});}}
export class ChromeOSAccessibilityAdapter extends AccessibilityAdapter{constructor(opts={}){super({id:'chromeos.accessibility.bridge',...opts});}}
export class DesktopAccessibilityAdapter extends AccessibilityAdapter{constructor(opts={}){super({id:'desktop.accessibility.bridge',...opts});}}
export class ScreenTrackingAdapter{
  constructor({bus=new EventBus()}={}){this.id='screen.tracking';this.bus=bus;this.running=false;this.last={x:0,y:0,w:0,h:0};}
  attach(el){if(!el)throw new Error('Tracking target required.');const move=e=>{this.last={x:e.clientX,y:e.clientY,w:globalThis.innerWidth||0,h:globalThis.innerHeight||0};this.bus.emit('screen.pointer',{...this.last});};el.addEventListener('pointermove',move,{passive:true});this.running=true;return()=>el.removeEventListener('pointermove',move);}
}
export class AdapterRegistry{
  constructor(pipe){this.pipe=pipe;}
  installDefaults({canvas,video}={}){this.pipe.registerAdapter(new VisualBidirectionalAdapter({canvas,video,bus:this.pipe.bus}));this.pipe.registerAdapter(new ScreenTrackingAdapter({bus:this.pipe.bus}));this.pipe.registerAdapter(new AndroidAccessibilityAdapter({bus:this.pipe.bus}));this.pipe.registerAdapter(new ChromeOSAccessibilityAdapter({bus:this.pipe.bus}));this.pipe.registerAdapter(new DesktopAccessibilityAdapter({bus:this.pipe.bus}));}
}
export class GoldenArmyIntegratedRuntime{
  constructor(opts={}){this.bus=new EventBus();this.ledger=new ProvenanceLedger();this.pipe=new PipeThrough({bus:this.bus,ledger:this.ledger});this.synth=new NexusSynth({bus:this.bus});this.speech=new SpeechAdapter({bus:this.bus,lang:opts.lang||'en-US'});this.speechOutput=new SpeechOutputAdapter({bus:this.bus});this.adapters=new AdapterRegistry(this.pipe);this.neural={energy:.5,coherence:.5,focus:.5,damp:.1};this.bus.on('*',e=>{if(!['screen.pointer','speech.interim'].includes(e.type))this.ledger.append(e.type,e.payload)});}
  install(){this.pipe.registerCommand({id:'CMD-PIPE-EXEC-001',version:'1.0',type:'pipe-through',execute:(input)=>this.pipe.execute(input.commandId,input.args||{},input.ctx||{})});this.pipe.registerCommand({id:'CMD-NEURAL-STATE-001',version:'1.0',type:'neural-state',execute:(input)=>{this.neural={...this.neural,...input};return this.synth.applyNeuralState(this.neural);}});this.pipe.registerCommand({id:'CMD-VOICE-PROFILE-001',version:'1.0',type:'voice-profile',execute:(input)=>this.synth.createVoiceProfile(input)});this.pipe.registerCommand({id:'CMD-SPEECH-001',version:'1.0',type:'speech',execute:(input)=>this.speech.start(input)});this.pipe.registerCommand({id:'CMD-SPEECH-OUTPUT-001',version:'1.0',type:'speech-output',execute:(input)=>this.speechOutput.speak(input.text,{profile:this.synth.profile,voiceName:input.voiceName||null})});this.pipe.registerPack(new AudioPack({id:'AUDIOPACK-NEXUS-001',name:'Nexus Carrier / Voice Foundation',version:'1.0.0',recipes:{ignition:{carrierFreq:110,damp:.18},awakening:{carrierFreq:220,damp:.14},coherence:{carrierFreq:432,damp:.10},guardian:{carrierFreq:528,damp:.08},ascension:{carrierFreq:864,damp:.05}}}));return this;}
  state(){return{version:RUNTIME_VERSION,namespace:COMMAND_NAMESPACE,neural:this.neural,pipe:this.pipe.getState(),provenance:this.ledger.records.length};}
}
export default GoldenArmyIntegratedRuntime;
