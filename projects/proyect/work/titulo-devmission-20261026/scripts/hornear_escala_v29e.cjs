#!/usr/bin/env node
// v29e (01/12/2026): Leon: "el modelo de yetix tómalo y súbelo la escala en el mismo modelo antes que el juego, así
// efectos en el yetix no salen con escalas grande". Hornea una escala uniforme en el MDX (el pingüino nativo ×2,25 de
// Dev Us Dimensional) para usarlo con usca 1: los efectos pegados a la unidad salen a su tamaño normal.
// Se escalan: vértices, pivotes, pistas de traslación (y sus tangentes), extensiones (modelo, secuencias y geosets),
// formas de colisión, cámara, y en las partículas 2 velocidad, variación no (es relativa), gravedad, ancho, largo y
// tamaño de segmento (con sus pistas). Rotaciones y escalas de huesos no cambian. Comprobación: la pose de cada
// vértice en varios instantes de cada secuencia es la del original ×factor.
// Uso: node hornear_escala_v29e.cjs ENTRADA.mdx SALIDA.mdx FACTOR
const M = require('/home/snz/Documentos/ChatGPT/Proyect/ModelEditor/src/model.cjs');
const [ent, sal, fs_] = process.argv.slice(2);
const k = Number(fs_);
M.assert(ent && sal && k > 0, 'uso: hornear_escala_v29e.cjs ENTRADA SALIDA FACTOR');
const m = M.read(ent), o = M.read(ent);
const esc = a => { for (let i = 0; i < a.length; i++) a[i] *= k; };
// Las extensiones vacías del original (±FLT_MAX, p. ej. Death Swim) se dejan como están: ×k daría infinito.
const escE = e => { if (Math.max(...e.min.map(Math.abs), ...e.max.map(Math.abs)) > 1e37) return; esc(e.min); esc(e.max); e.boundsRadius = Math.fround(e.boundsRadius * k); };
for (const g of m.geosets) {
  esc(g.vertices);
  for (const e of [g.extent, ...g.sequenceExtents]) escE(e);
}
for (const e of [m.extent, ...m.sequences.map(s => s.extent)]) escE(e);
for (const p of m.pivotPoints) esc(p);
let pistas = 0;
const todos = [...M.allNodes(m), ...m.attachments, ...m.ribbonEmitters, ...m.particleEmitters, ...m.collisionShapes, ...m.cameras];
const vistos = new Set();
for (const nd of todos) {
  if (vistos.has(nd)) continue;
  vistos.add(nd);
  for (const a of nd.animations || []) {
    if (!['KGTR', 'KP2S', 'KP2G', 'KP2N', 'KP2W', 'KCTR', 'KTTR'].includes(a.name)) continue;
    for (const l of [a.values, a.inTans || [], a.outTans || []]) for (const v of l) esc(v);
    pistas++;
  }
}
for (const pe of m.particleEmitters2) {
  for (const c of ["speed", "gravity", "width", "length"]) pe[c] = Math.fround(pe[c] * k); esc(pe.segmentScaling);
}
for (const c of m.collisionShapes) { for (const v of c.vertices) esc(v); c.boundsRadius = Math.fround(c.boundsRadius * k); }
for (const c of m.cameras) { esc(c.position); esc(c.targetPosition); }
M.save(m, sal);
// Comprobación con el archivo guardado.
const r = M.read(sal);
let peor = 0, n = 0;
r.sequences.forEach((s, si) => {
  for (const q of [0, 0.37, 0.71, 1]) {
    const f = Math.round(s.interval[0] + q * (s.interval[1] - s.interval[0]));
    const a = M.pose(o, si, f).points, b = M.pose(r, si, f).points;
    a.forEach((g, gi) => g.forEach((p, i) => { for (let j = 0; j < 3; j++) { peor = Math.max(peor, Math.abs(p[j] * k - b[gi][i][j])); n++; } }));
  }
});
M.assert(peor < 0.01, 'pose distinta: ' + peor);
console.log(JSON.stringify({ salida: sal, factor: k, pistas, particulas2: m.particleEmitters2.length, comprobados: n, error: +peor.toExponential(2) }));
