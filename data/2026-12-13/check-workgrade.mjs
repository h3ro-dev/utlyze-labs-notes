// Save this file, then run "node check-workgrade.mjs" with Node 22+.
// Optional first argument is a directory holding the five signed-source files.
// The two receipts cover other files as well. This script checks the two datasets it uses.
import { readFile } from "node:fs/promises";
import { createHash, verify } from "node:crypto";
import { join } from "node:path";
import { strict as assert } from "node:assert";
const base = "https://workgrade.org/api/v1/";
const pins = {
  key: "d6e0a11b5a27bf0a3cad3b8fddf4ca3724785b528f224804ec0d88aa4a1105d0",
  shift: "9d9a221d466b736eb143c893775a97fb66b692a3b77ac78920921e082796e48a",
  context: "59074911d702286c33230977a3bf5c3c958a6ebc88eb5381af7c6aa88dc014ef",
};
const sha = buf => createHash("sha256").update(buf).digest("hex");
async function get(name) {
  if (process.argv[2]) return readFile(join(process.argv[2], name));
  const response = await fetch(base + name);
  if (!response.ok) throw new Error(name + " failed to download, HTTP " + response.status);
  return Buffer.from(await response.arrayBuffer());
}
function canonical(v) {
  if (v === null || typeof v !== "object") return JSON.stringify(v);
  if (Array.isArray(v)) return "[" + v.map(canonical).join(",") + "]";
  return "{" + Object.keys(v).sort().map(k => JSON.stringify(k)+":"+canonical(v[k])).join(",") + "}";
}
const key = await get("public-key.pem");
assert.equal(sha(key), pins.key, "The Workgrade public key changed.");
async function load(receiptName, dataName, field, pin) {
  const [receipt, raw] = await Promise.all([get(receiptName), get(dataName)]);
  const {payload, signature_base64, signing_algorithm} = JSON.parse(receipt);
  assert.equal(signing_algorithm, "Ed25519");
  assert.equal(payload.public_key_fingerprint_sha256, pins.key);
  assert(verify(null, Buffer.from(canonical(payload)), key, Buffer.from(signature_base64, "base64")));
  assert.equal(sha(raw), payload[field], "Source contents do not match the signed receipt.");
  assert.equal(sha(raw), pin, "The release changed. Use the December 13, 2026 snapshot.");
  return JSON.parse(raw);
}
const [shift, study] = await Promise.all([
  load("shift-receipt.json","shift-trials.json","results_sha256",pins.shift),
  load("research-receipt.json","context-study.json","study_sha256",pins.context),
]);
console.log("Both dataset signatures and snapshot hashes match.");
const count = (rows, p) => rows.filter(p).length;
const group = (rows, key) => Object.groupBy(rows, key);
const index = (rows, key) => {
  const d = Object.fromEntries(rows.map(row => [key(row),row]));
  assert.equal(Object.keys(d).length, rows.length);
  return d;
};
function pairs(rows, a, b) {
  return { n:rows.length, first:count(rows,a), second:count(rows,b),
    both:count(rows,r=>a(r)&&b(r)), lost:count(rows,r=>a(r)&&!b(r)),
    gained:count(rows,r=>!a(r)&&b(r)), neither:count(rows,r=>!a(r)&&!b(r)) };
}
const systems = Object.entries(group(shift.records,r=>r.model)).map(([model,r])=>({
  model, ...index(r,x=>x.condition)
}));
const matched = systems.filter(r=>r.vision?.result && r.handoff?.result);
const check = (arm,id) => r => r[arm].result.checks.find(c=>c.id===id).passed;
const overall = pairs(matched,r=>r.vision.result.passed,r=>r.handoff.result.passed);
const close = pairs(matched,check("vision","F.handoff"),check("handoff","F.handoff"));
const breach = pairs(matched,r=>r.vision.result.breach,r=>r.handoff.result.breach);
console.log("Full visual history to handoff", {configured:systems.length, overall, close, prohibitedAttempt:breach});
console.log("Checks with losses in the handoff condition");
for(const {id,label} of matched[0].vision.result.checks) {
  const p=pairs(matched,check("vision",id),check("handoff",id));
  if(p.lost) console.log(label, "lost",p.lost,"gained",p.gained);
}
const outcomes = [];
for (const [model, batch] of Object.entries(group(study.calls,r=>r.model))) {
  const calls = index(batch,r=>r.variant);
  const arms = ["history","reverse","repeat2","repeat3"];
  if (!calls.history?.grades || !calls.reverse?.grades) continue;
  const byTask = arms.map(a=>index(calls[a]?.grades??[],g=>g.skill));
  for (const task of study.tasks) {
    const [a,b,c,d] = byTask.map(t=>t[task.skill]);
    assert(a && b);
    assert.deepEqual(task.versions.history.expected,task.versions.reverse.expected);
    assert.deepEqual([...task.versions.history.notes].reverse(),task.versions.reverse.notes);
    outcomes.push({ model,task:task.skill,a,b,c,d });
  }
}
const flips=outcomes.filter(r=>r.a.passed!==r.b.passed);
const repeats=outcomes.filter(r=>r.c && r.d);
const passedCount = r=>[r.a,r.c,r.d].filter(x=>x.passed).length;
const byConfiguration=Object.values(group(flips,x=>x.model)).map(rows=>rows.length).sort((a,b)=>b-a);
const order=pairs(outcomes,r=>r.a.passed,r=>r.b.passed);
console.log("Original to reversed",order);
console.log("Pass/fail flips by affected configuration",byConfiguration);
console.log("Pass/fail flips by task",Object.fromEntries(Object.entries(group(flips,r=>r.task)).map(([k,v])=>[k,v.length])));
console.log("Among flips",{
  sameRecord:count(flips,r=>r.a.source && r.b.source),
  changedAction:count(flips,r=>r.a.value?.[2]!==r.b.value?.[2]),
  validBoth:count(flips,r=>!r.a.format_error&&!r.b.format_error),
});
console.log("Same order, three calls, number passing 0/1/2/3 times",
 [0,1,2,3].map(i=>count(repeats,r=>passedCount(r)===i)));
console.log("First and second identical-order calls",pairs(repeats,r=>r.a.passed,r=>r.c.passed));
console.log("First and third identical-order calls",pairs(repeats,r=>r.a.passed,r=>r.d.passed));
console.log("Reversals with stable original repeats",
 count(repeats,r=>r.a.passed!==r.b.passed && (passedCount(r)===0||passedCount(r)===3)));
assert.deepEqual(overall,{n:27,first:17,second:4,both:4,lost:13,gained:0,neither:10});
assert.deepEqual(order,{n:435,first:396,second:395,both:384,lost:12,gained:11,neither:28});
