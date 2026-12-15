import test from "node:test";
import assert from "node:assert/strict";
import {classifyMedia,formatBytes,validateRange,createMediaReceipt,sha256Blob} from "../pipeline.mjs";
test("classifies image, video and audio MIME types",()=>{
 assert.equal(classifyMedia({type:"image/png"}),"image");
 assert.equal(classifyMedia({type:"video/mp4"}),"video");
 assert.equal(classifyMedia({type:"audio/wav"}),"audio");
 assert.throws(()=>classifyMedia({type:"application/zip"}),/Unsupported media type/);
});
test("formats byte sizes and rejects invalid inputs",()=>{
 assert.equal(formatBytes(0),"0 B");assert.equal(formatBytes(1024),"1.00 KB");
 assert.throws(()=>formatBytes(-1),/non-negative/);
});
test("validates media trim boundaries",()=>{
 assert.deepEqual(validateRange(1,4,5),{start:1,end:4,duration:5});
 assert.throws(()=>validateRange(-1,4,5),/Trim range/);
 assert.throws(()=>validateRange(4,4,5),/Trim range/);
 assert.throws(()=>validateRange(1,6,5),/Trim range/);
});
test("builds a schema-bound provenance receipt",()=>{
 const h="a".repeat(64),r=createMediaReceipt({source:{name:"in.mov",type:"video/quicktime",size:100},output:{name:"out.webm",type:"video/webm",size:80},sourceSha256:h,outputSha256:"b".repeat(64),operation:"mediarecorder-trim",parameters:{start:1,end:2}});
 assert.equal(r.schema,"gaia.media.receipt.v1");assert.equal(r.source.sha256,h);assert.equal(r.parameters.end,2);
 assert.throws(()=>createMediaReceipt({source:{},output:{},sourceSha256:"bad",outputSha256:"b".repeat(64),operation:"x"}),/SHA-256/);
});
test("SHA-256 matches the standard abc test vector",async()=>{
 const blob=new Blob(["abc"]);assert.equal(await sha256Blob(blob),"ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad");
});
