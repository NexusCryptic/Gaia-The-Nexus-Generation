import test from "node:test";
import assert from "node:assert/strict";
import {deserializeCells,serializeCells,EvolutionGate,MeshRuntime} from "../engine.mjs";
test("two-pass deserializer restores cyclic links and serializes by IDs",()=>{const c=deserializeCells({schemaVersion:1,cells:[{id:"a",neighbors:["b"]},{id:"b",neighbors:["a"]}]});assert.equal(c[0].neighbors[0],c[1]);assert.equal(deserializeCells(serializeCells(c))[0].neighbors[0].id,"b")});
test("rejects duplicate IDs and dangling links",()=>{assert.throws(()=>deserializeCells({schemaVersion:1,cells:[{id:"x"},{id:"x"}]}),/duplicate cell/);assert.throws(()=>deserializeCells({schemaVersion:1,cells:[{id:"x",neighbors:["y"]}]}),/dangling/)});
test("rejects invalid energy and oversized payload",()=>{assert.throws(()=>deserializeCells({schemaVersion:1,cells:[{id:"x",energy:"Infinity"}]}),/energy/);assert.throws(()=>deserializeCells("          ",{maxBytes:2}),/byte limit/)});
test("governance callback runs at tick 60",async()=>{const seen=[],m=new MeshRuntime({onCycle:async c=>seen.push(c.tick)});await m.tick(59);assert.deepEqual(seen,[]);await m.tick();assert.deepEqual(seen,[60])});
test("promotion requires validation and explicit approval",async()=>{const g=new EvolutionGate({validator:async()=>({ok:true})});await g.propose({id:"p1",patch:{kind:"config"}});await assert.rejects(()=>g.promote("p1",{approved:true}),/validated/);await g.validate("p1");await assert.rejects(()=>g.promote("p1"),/approval/);assert.equal((await g.promote("p1",{approved:true})).status,"PROMOTED")});
