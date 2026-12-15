import test from "node:test";import assert from "node:assert/strict";import{AXES,project4D,tesseractVertices,tesseractEdges}from"../runtime/geometry.mjs";
test("four coordinate axes",()=>assert.deepEqual(AXES,["X","Y","Z","W"]));
test("tesseract topology",()=>{assert.equal(tesseractVertices().length,16);assert.equal(tesseractEdges().length,32)});
test("origin projection",()=>{const p=project4D([0,0,0,0]);assert.equal(p.x,0);assert.equal(p.y,0);assert.ok(Number.isFinite(p.depth))});
test("invalid vectors rejected",()=>{assert.throws(()=>project4D([0,0,0]),TypeError);assert.throws(()=>project4D([0,0,0,Infinity]),TypeError)});
test("bounded projection finite",()=>{const p=project4D([.5,-.5,.5,.5],{angle:9,scale:100});assert.ok(Number.isFinite(p.x)&&Number.isFinite(p.y))});
