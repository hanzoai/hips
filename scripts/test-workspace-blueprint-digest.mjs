#!/usr/bin/env node
// HIP-1471, a second runtime in a second language. It implements sections 3
// (canonical form and digest), 5.2 (the apply key) and 6 (credential shapes)
// from the HIP's text, and must agree with the fixtures byte for byte: if it
// and scripts/workspace_blueprint.py ever disagree, the HIP is ambiguous.
//
//     node scripts/test-workspace-blueprint-digest.mjs
//
// Standard library only. It does not validate: JSON.parse cannot see duplicate
// members or tell 1.0 from 1, which is why section 3 requires a validator to
// judge those on the text before canonicalising.

import { createHash } from "node:crypto";
import { readdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const v1 = join(root, "schemas", "workspace-blueprint", "v1");
const fixtures = join(v1, "fixtures");

function canonical(v) {
  if (v === null || typeof v === "boolean") return JSON.stringify(v);
  if (typeof v === "number") {
    if (!Number.isSafeInteger(v)) throw new Error(`WB012 ${v} is not a safe integer`);
    return String(v);
  }
  if (typeof v === "string") {
    if (!v.isWellFormed() || v.normalize("NFC") !== v) throw new Error("WB011 string is not well-formed NFC");
    return JSON.stringify(v);
  }
  if (Array.isArray(v)) return "[" + v.map(canonical).join(",") + "]";
  // Array.prototype.sort with no comparator orders by UTF-16 code units: RFC 8785 section 3.2.3.
  return "{" + Object.keys(v).sort().map((k) => canonical(k) + ":" + canonical(v[k])).join(",") + "}";
}

const digest = (v) => "sha256:" + createHash("sha256").update(canonical(v), "utf8").digest("hex");
const read = (p) => JSON.parse(readFileSync(p, "utf8"));

let failed = 0;
const fail = (msg) => { console.log("FAIL " + msg); failed++; };

const { vectors, applyKeys, rollbackKeys, externalIds } = read(join(fixtures, "digest-vectors.json"));
for (const vec of vectors) {
  const doc = "input" in vec ? JSON.parse(vec.input) : read(join(fixtures, vec.file));
  if ("canonical" in vec && canonical(doc) !== vec.canonical) fail(`${vec.name}: canonical differs`);
  if (digest(doc) !== vec.digest) fail(`${vec.name}: digest differs`);
}
for (const k of applyKeys) {
  if (digest({ workspace: k.workspace, plan: k.plan, attempt: k.attempt }) !== k.key) fail(`apply key attempt ${k.attempt} differs`);
}
for (const k of rollbackKeys) {
  if (digest({ workspace: k.workspace, rollback: k.revision, base: k.base, attempt: k.attempt }) !== k.key) fail(`rollback key attempt ${k.attempt} differs`);
}
// RFC 3986: percent-encode every UTF-8 byte outside the unreserved set A-Z a-z 0-9 - . _ ~
const pct = (s) => Array.from(new TextEncoder().encode(s), (b) =>
  /[A-Za-z0-9\-._~]/.test(String.fromCharCode(b)) ? String.fromCharCode(b) : "%" + b.toString(16).toUpperCase().padStart(2, "0")).join("");
for (const x of externalIds) {
  if (`wb:${pct(x.workspace)}:${x.resource}` !== x.id) fail(`external id ${x.id} differs`);
}

const shapes = read(join(v1, "secret-shapes.json"));
const patterns = shapes.patterns.map((p) => new RegExp(p.pattern));
for (const v of shapes.vectors) {
  const text = v.parts.join("");
  if (patterns.some((re) => re.test(text)) !== v.match) fail(`secret-shapes ${JSON.stringify(text)} should match=${v.match}`);
}

let plans = 0;
for (const name of readdirSync(join(fixtures, "plan")).sort()) {
  const p = read(join(fixtures, "plan", name));
  if (!("expect" in p)) continue;
  plans++;
  if (digest(p.expect) !== p.planDigest) fail(`plan ${name}: digest differs`);
  if (digest(p.expect.document.value) !== p.expect.document.digest) fail(`plan ${name}: document digest differs`);
}

if (failed) process.exit(1);
console.log(`HIP-1471 second runtime: ${vectors.length} digest vectors, ${applyKeys.length + rollbackKeys.length} apply and rollback keys, ` +
  `${externalIds.length} external ids, ${shapes.vectors.length} secret-shape vectors and ${plans} plan digests agree`);
