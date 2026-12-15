import { AudioPack } from './GoldenArmy_Nexus_Integrated_Runtime_v1.js';
import { HAMMER_CORE, createHammerBank, applyHammerSlot } from './GoldenHammer_SoundBank_v1.js';
import { MicroDotBeaconTracker } from './MicroDotBeaconTracker_v1.js';

/**
 * AssetBridge joins uploaded visual/video provenance, Hammer audio metadata,
 * and micro-dot beacons to the pipe-through runtime.
 */
export class GoldenArmyAssetBridge {
  constructor(runtime) {
    this.runtime=runtime;
    this.bus=runtime.bus;
    this.beacons=new MicroDotBeaconTracker({bus:this.bus});
    this.media=new Map();
  }

  registerMedia(manifestEntry) {
    if(!manifestEntry?.file || !manifestEntry.sha256) throw new Error('media manifest entry requires file + sha256');
    this.media.set(manifestEntry.file, manifestEntry);
    this.bus.emit('media.registered',manifestEntry);
    return manifestEntry.file;
  }

  installHammerPack() {
    const pack=new AudioPack({
      id:HAMMER_CORE.id,
      name:'Golden Hammer 128-Slot Sound Bank',
      version:HAMMER_CORE.version,
      metadata:HAMMER_CORE,
      recipes:createHammerBank()
    });
    this.runtime.pipe.registerPack(pack);
    this.runtime.pipe.registerCommand({
      id:'CMD-HAMMER-SLOT-001',
      version:'1.0',
      type:'audio-bank-slot',
      execute:({slot,channel,gain,damp})=>applyHammerSlot(this.runtime.synth,slot,{channel,gain,damp})
    });
    return pack.id;
  }

  installBeaconCommand() {
    this.runtime.pipe.registerCommand({
      id:'CMD-MICRODOT-BEACON-001',
      version:'1.0',
      type:'visual-provenance-beacon',
      execute:(input)=>this.beacons.register(input)
    });
    return 'CMD-MICRODOT-BEACON-001';
  }

  install() {
    this.installHammerPack();
    this.installBeaconCommand();
    return this;
  }
}
export default GoldenArmyAssetBridge;
