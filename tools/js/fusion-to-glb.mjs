// Turns a mesh dump from Autodesk Fusion (tools/fusion/export_meshes.py) into a raw GLB.
//
//   node fusion-to-glb.mjs <dump.json> <raw.glb>
//
// The dump holds every printed body, already meshed by Fusion and placed in the assembly:
// [{part, body, app, p: [x,y,z,...] (cm), n: [...], i: [...]}]. The geometry is used as Fusion gives it.
// Axes: Fusion is Z-up, glTF is Y-up, so (x, y, z) cm becomes (x, z, -y) m.
// Colours follow the print: black PLA+ for the parts, white PLA+ for the inlaid labels.
// Then run prepare-model.mjs on the result to join and compress it.
import { Document, NodeIO } from '@gltf-transform/core';
import { readFileSync } from 'node:fs';

const [input, output] = process.argv.slice(2);
if (!input || !output) { console.error('usage: node fusion-to-glb.mjs <dump.json> <raw.glb>'); process.exit(1); }
const bodies = JSON.parse(readFileSync(input, 'utf8'));

const doc = new Document();
const buffer = doc.createBuffer();
const black = doc.createMaterial('PLA black').setBaseColorFactor([0.03, 0.032, 0.035, 1]).setMetallicFactor(0).setRoughnessFactor(0.55);
const white = doc.createMaterial('PLA white').setBaseColorFactor([0.85, 0.85, 0.83, 1]).setMetallicFactor(0).setRoughnessFactor(0.6);
const scene = doc.createScene();

const parts = new Map();
for (const b of bodies) {
  if (!parts.has(b.part)) { const n = doc.createNode(b.part); scene.addChild(n); parts.set(b.part, n); }
  const p = new Float32Array(b.p.length), n = new Float32Array(b.n.length);
  for (let k = 0; k < b.p.length; k += 3) {
    p[k] = b.p[k] / 100; p[k + 1] = b.p[k + 2] / 100; p[k + 2] = -b.p[k + 1] / 100;
    n[k] = b.n[k]; n[k + 1] = b.n[k + 2]; n[k + 2] = -b.n[k + 1];
  }
  const prim = doc.createPrimitive()
    .setAttribute('POSITION', doc.createAccessor().setType('VEC3').setArray(p).setBuffer(buffer))
    .setAttribute('NORMAL', doc.createAccessor().setType('VEC3').setArray(n).setBuffer(buffer))
    .setIndices(doc.createAccessor().setType('SCALAR').setArray(new Uint32Array(b.i)).setBuffer(buffer))
    .setMaterial(/white/i.test(b.app) ? white : black);
  parts.get(b.part).addChild(doc.createNode(b.body).setMesh(doc.createMesh(b.body).addPrimitive(prim)));
}
await new NodeIO().write(output, doc);
console.log(`${output}: ${bodies.length} bodies in ${parts.size} parts`);
