/*
Golden Hammer Sound Bank v1 — metadata-first encoded instrument registry.
Source basis: uploaded Golden Hammer blueprint visual, 2026-09-25.
Only values visibly supported by the source image are encoded as mapped values.
Unseen slots remain reserved/unverified rather than being invented.
*/

export const HAMMER_CORE = {
  id: 'AUDIOPACK-GOLDEN-HAMMER-128',
  version: '1.0.0',
  slotCount: 128,
  sourceAsset: '77833.jpg',
  sourceSha256: '77eaafa7403b830f84d72b4a4a4265d114c881378b00163417982365dc48fb93',
  core: 'HAMMER_CORE',
  status: 'SOURCE_ENCODED',
  primeReference: { slot: 31, frequencyHz: 963, label: 'SOUL_IGNITION' },
  terminalReference: { slot: 127, frequencyHz: 963, label: 'ULTIMATE_PRIME_SOUL_IGNITION' }
};

export const HAMMER_MAPPED_SLOTS = Object.freeze({
  0:   {label:'HASH_SYNTH_PAD', frequencyHz:174, source:'visible-blueprint'},
  1:   {label:'SYNTH_BASS', frequencyHz:185, source:'visible-blueprint'},
  2:   {label:'PRIME_SCHEDULE', frequencyHz:211, source:'visible-blueprint'},
  4:   {label:'BRANCH_XYLOPHONE', frequencyHz:227, source:'visible-blueprint'},
  5:   {label:'BRASS_XYLOPHONE', frequencyHz:239, source:'visible-blueprint'},
  7:   {label:'PRIME_VALIDATE', frequencyHz:241, source:'visible-blueprint'},
  31:  {label:'PRIME_SOUL_IGNITION_ADAM', frequencyHz:963, source:'visible-blueprint'},
  127: {label:'PRIME_SOUL_IGNITION_ADAM_ULTIMATE', frequencyHz:963, source:'visible-blueprint'}
});

export function createHammerBank() {
  return Array.from({length: HAMMER_CORE.slotCount}, (_, slot) => ({
    slot,
    mapped: Object.prototype.hasOwnProperty.call(HAMMER_MAPPED_SLOTS, slot),
    ...(HAMMER_MAPPED_SLOTS[slot] || {label:'RESERVED_UNVERIFIED', frequencyHz:null, source:null})
  }));
}

export function applyHammerSlot(synth, slot, {channel='hammer', gain=.18, damp=.12}={}) {
  const item = createHammerBank()[slot];
  if (!item) throw new RangeError('Hammer slot out of range: '+slot);
  if (item.frequencyHz == null) throw new Error('Hammer slot '+slot+' is not source-mapped; refusing to invent frequency data.');
  synth.route?.(channel,{gain,damp,cutoff:Math.min(12000, item.frequencyHz*8),q:1.2});
  synth.setCarrierFreq(item.frequencyHz);
  return {core:HAMMER_CORE.id, slot, ...item, channel};
}
