/*
GOLDEN ARMY / NEXUS SYNTH IMMERSIVE RUNTIME v1.0
OffscreenCanvas + WebGL2 + WebAudio + Dream Engine + Grimoire.
*/

export const META = {
  version: "1.0.0",
  engine: "GoldenArmy_Nexus_Synth_ImmersiveRuntime",
  copyright: "© 2026 Hamilton Brandon / Golden Army Protocol - All Rights Reserved",
  project: "The Nexus Generation: GaiaSSoul",
  series: "The Nexus of Gaia",
  ip_id: "137451921129154222|040592|433855274"
};

const clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,Number(v)||0));

export const GRIMOIRE = {
  ignition:{carrierFreq:110,resonance:.25,damp:.18,filter:"lowpass"},
  awakening:{carrierFreq:220,resonance:.38,damp:.14,filter:"bandpass"},
  coherence:{carrierFreq:432,resonance:.52,damp:.10,filter:"lowpass"},
  guardian:{carrierFreq:528,resonance:.66,damp:.08,filter:"notch"},
  ascension:{carrierFreq:864,resonance:.78,damp:.05,filter:"highpass"}
};

export class Grimoire {
  constructor(entries=GRIMOIRE){this.entries=structuredClone(entries)}
  resolve(name){return structuredClone(this.entries[name]||this.entries.coherence)}
  register(name,recipe){this.entries[name]=structuredClone(recipe)}
}

export class NeuralState {
  constructor(){this.energy=.5;this.coherence=.5;this.focus=.5;this.phase=0;this.intent="continuous"}
  applyNeuralState(s={}) {
    this.energy=clamp(s.energy??this.energy);
    this.coherence=clamp(s.coherence??this.coherence);
    this.focus=clamp(s.focus??this.focus);
    this.phase=Number(s.phase??this.phase);
    this.intent=s.intent??this.intent;
    return this;
  }
}

export class NexusSynth {
  constructor(ctx=null){this.ctx=ctx;this.master=null;this.channels=new Map();this.state=new NeuralState();this.grimoire=new Grimoire();this.carrierFreq=432}
  async connect(ctx=null){
    this.ctx=ctx||new AudioContext();
    if(this.ctx.state==="suspended") await this.ctx.resume();
    this.master=this.ctx.createGain();this.master.gain.value=.16;this.master.connect(this.ctx.destination);return this
  }
  route(name,opt={}) {
    if(!this.ctx) throw new Error("NexusSynth.connect() required");
    const input=this.ctx.createGain(), filter=this.ctx.createBiquadFilter();
    const pan=this.ctx.createStereoPanner(), out=this.ctx.createGain();
    const {gain=.25,panValue=0,filterType="lowpass",cutoff=4200,q=1,damp=.1}=opt;
    input.gain.value=gain;filter.type=filterType;filter.frequency.value=cutoff;filter.Q.value=q;
    pan.pan.value=panValue;out.gain.value=1-damp;input.connect(filter).connect(pan).connect(out).connect(this.master);
    const c={input,filter,pan,out,damp};this.channels.set(name,c);return c
  }
  applyNeuralState(s) {
    this.state.applyNeuralState(s);
    const n=this.state;
    this.carrierFreq=220+660*n.coherence+120*n.energy;
    for(const c of this.channels.values()){
      c.out.gain.setTargetAtTime(Math.max(.01,1-c.damp*(1.5-n.focus)),this.ctx.currentTime,.04);
      c.filter.Q.setTargetAtTime(1+8*n.coherence,this.ctx.currentTime,.05);
    }
    return this
  }
  setCarrierFreq(hz){this.carrierFreq=clamp(hz,20,20000);return this}
  modulateCarrier(ratio=1){this.setCarrierFreq(this.carrierFreq*clamp(ratio,.25,4));return this.carrierFreq}
  damp(name,amount=.2){const c=this.channels.get(name);if(c)c.damp=clamp(amount);return c}
  playTone(name="coherence",seconds=.5){
    const c=this.channels.get(name)||this.route(name);
    const o=this.ctx.createOscillator(),g=this.ctx.createGain();
    o.frequency.value=this.carrierFreq;o.type="sine";
    g.gain.setValueAtTime(.0001,this.ctx.currentTime);
    g.gain.exponentialRampToValueAtTime(.12,this.ctx.currentTime+.02);
    g.gain.exponentialRampToValueAtTime(.0001,this.ctx.currentTime+seconds);
    o.connect(g).connect(c.input);o.start();o.stop(this.ctx.currentTime+seconds+.03)
  }
}

export class DreamEngine {
  constructor(){this.time=0;this.world="golden";this.neural=new NeuralState();this.entities=[]}
  tick(dt){
    this.time+=dt;const c=this.neural.coherence;
    this.entities=Array.from({length:32},(_,i)=>{
      const a=i*2.399963+this.time*(.08+c*.14),r=80+i*9;
      return {x:Math.cos(a)*r,y:Math.sin(a)*r*.62,z:Math.sin(a*.7)*r,scale:.6+.4*Math.sin(this.time+i)}
    });return this
  }
  snapshot(){return {time:this.time,world:this.world,entities:this.entities,neural:{...this.neural}}}
}

export class GoldenArmyMediaLayer {
  constructor(src=""){this.video=document.createElement("video");this.video.muted=true;this.video.loop=true;this.video.playsInline=true;if(src)this.video.src=src}
  async play(){return this.video.play()}
  seek(t){this.video.currentTime=Math.max(0,t)}
}

export class ImmersiveRuntime {
  constructor(canvas,{previousGoldenArmyVideo=""}={}){
    this.canvas=canvas;this.dream=new DreamEngine();this.synth=new NexusSynth();
    this.media=new GoldenArmyMediaLayer(previousGoldenArmyVideo);this.running=false
  }
  async start(){
    await this.synth.connect();
    for(const [name,r] of Object.entries(GRIMOIRE))this.synth.route(name,{filterType:r.filter,damp:r.damp});
    if(this.media.video.src) await this.media.play().catch(()=>{});
    this.running=true;
    if(this.canvas.transferControlToOffscreen&&Worker){
      const off=this.canvas.transferControlToOffscreen();
      const workerCode=`onmessage=e=>{if(e.data.canvas){self.c=e.data.canvas;self.g=self.c.getContext("webgl2")||self.c.getContext("2d");self.w=e.data.w;self.h=e.data.h}else if(e.data.state&&self.g){if(self.g.clearColor){self.g.viewport(0,0,self.w,self.h);self.g.clearColor(.01,.012,.03,1);self.g.clear(self.g.COLOR_BUFFER_BIT)}}}`;
      this.worker=new Worker(URL.createObjectURL(new Blob([workerCode],{type:"text/javascript"})));
      this.worker.postMessage({canvas:off,w:this.canvas.clientWidth||1280,h:this.canvas.clientHeight||720},{transfer:[off]});
    }
    this.last=performance.now();this.frame()
  }
  applyNeuralState(s){this.dream.neural.applyNeuralState(s);this.synth.applyNeuralState(s)}
  useGrimoire(name){const r=this.synth.grimoire.resolve(name);this.synth.setCarrierFreq(r.carrierFreq);return r}
  frame(){
    if(!this.running)return;
    const now=performance.now(),dt=Math.min(.1,(now-this.last)/1000);this.last=now;
    this.dream.tick(dt);this.worker?.postMessage({state:this.dream.snapshot(),videoTime:this.media.video.currentTime});
    requestAnimationFrame(()=>this.frame())
  }
  stop(){this.running=false;this.worker?.terminate()}
  provenance(){return {...META,features:["OffscreenCanvas","WebGL2","NexusSynth","carrierFreq","routing","filters","dampners","applyNeuralState","DreamEngine","Grimoire","GoldenArmyVideoLayer"]}}
}
