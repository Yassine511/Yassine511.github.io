// Prepares a KiCad GLB export for the web viewer.
//
//   node prepare-model.mjs <kicad-export.glb> <out.glb>
//
// 1. Fixes materials: KiCad writes most STEP colours as metallic = 1, roughness = 1, which renders
//    plastic bodies as pale, washed-out metal under an environment map. Plastics become dielectric;
//    copper, gold, tin and steel stay metallic with a realistic roughness.
// 2. Joins meshes per material (about 15 draw calls for the whole board) and compresses with meshopt.
//    Hotspot positions are measured on the raw export before this step (see docs/adding-3d-models.md).
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, prune, weld, quantize, meshopt, flatten, join, resample } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';

const [input, output] = process.argv.slice(2);
if (!input || !output) { console.error('usage: node prepare-model.mjs <in.glb> <out.glb>'); process.exit(1); }

await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
const doc = await io.read(input);

let metals = 0, plastics = 0;
for (const m of doc.getRoot().listMaterials()) {
  const [r, g, b, a] = m.getBaseColorFactor();
  // Solder mask (KiCad: translucent green, BLEND): a deeper, almost opaque green, as on a real board.
  if (m.getAlphaMode() === 'BLEND' && g > r && g > b) { m.setBaseColorFactor([0.012, 0.05, 0.03, 0.93]); m.setRoughnessFactor(0.42); continue; }
  // Board body (FR4, KiCad default 0.42/0.45/0.29): darker, so the mask over it reads green, not pale.
  if (m.getMetallicFactor() === 0 && Math.abs(r - 0.42) < 0.02 && Math.abs(g - 0.45) < 0.02) { m.setBaseColorFactor([0.13, 0.14, 0.08, a]); continue; }
  const max = Math.max(r, g, b), min = Math.min(r, g, b);
  const sat = max ? (max - min) / max : 0;
  const lum = 0.2126 * r + 0.7152 * g + 0.0722 * b;
  const kicadDefault = m.getMetallicFactor() === 1 && m.getRoughnessFactor() === 1;
  if (!kicadDefault) continue;
  const copperOrGold = r > 0.55 && r >= g && g >= b && sat > 0.3;
  const steelOrTin = sat < 0.2 && lum > 0.3;
  if (copperOrGold || steelOrTin) { m.setMetallicFactor(0.9); m.setRoughnessFactor(0.32); metals++; }
  else { m.setMetallicFactor(0); m.setRoughnessFactor(0.5); plastics++; }
}
console.log(`materials: ${metals} metal, ${plastics} plastic`);

await doc.transform(
  dedup(),
  flatten(),
  join({ keepNamed: false }),
  weld(),
  prune(),
  resample(),
  quantize(),
  meshopt({ encoder: MeshoptEncoder, level: 'medium' }),
);
await io.write(output, doc);
const { statSync } = await import('node:fs');
console.log(`${output}: ${(statSync(output).size / 1024 / 1024).toFixed(2)} MB`);
