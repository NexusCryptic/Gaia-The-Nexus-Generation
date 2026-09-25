/*
Micro Dot Beacon Tracker v1
Deterministic metadata beacons for visual/runtime provenance.
These are software markers, not covert tracking or device surveillance.
*/

export class MicroDotBeaconTracker {
  constructor({bus=null, namespace='GAIA.MICRODOT'}={}) {
    this.bus=bus; this.namespace=namespace; this.beacons=new Map();
  }
  register({x,y,r=2,layer='default',payload={},id}={}) {
    const beaconId=id || this.makeId({x,y,layer,payload});
    const beacon={id:beaconId,x,y,r,layer,payload,createdAt:Date.now(),state:'ACTIVE'};
    this.beacons.set(beaconId,beacon);
    this.bus?.emit('beacon.registered',beacon);
    return beacon;
  }
  makeId({x,y,layer,payload}) {
    const raw=this.namespace+'|'+x+'|'+y+'|'+layer+'|'+JSON.stringify(payload);
    let h=2166136261;
    for(let i=0;i<raw.length;i++){h^=raw.charCodeAt(i);h=Math.imul(h,16777619);}
    return this.namespace+'.'+(h>>>0).toString(16).padStart(8,'0');
  }
  hit({x,y,tolerance=8,source='pointer'}) {
    const hits=[];
    for(const beacon of this.beacons.values()) {
      const dx=x-beacon.x,dy=y-beacon.y;
      if(Math.hypot(dx,dy)<=beacon.r+tolerance) {
        const event={beaconId:beacon.id,x,y,source,timestamp:Date.now(),payload:beacon.payload};
        hits.push(event); this.bus?.emit('beacon.hit',event);
      }
    }
    return hits;
  }
  snapshot() { return [...this.beacons.values()].map(b=>({...b})); }
  export() { return JSON.stringify({namespace:this.namespace,beacons:this.snapshot()},null,2); }
}
