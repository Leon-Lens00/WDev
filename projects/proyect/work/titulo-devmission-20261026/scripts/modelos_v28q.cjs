#!/usr/bin/env node
// v28q (30/11/2026): como modelos_v28p.cjs, pero RhRayo con las proporciones del original (1672 de largo, r 24 a escala 1),
// para usar las escalas de TwilightsEve (Starlight ×7, Excellion ×5). Base: modelos_v28p.cjs (v28p).
// - RhRayo.mdx: OrbitalRay (columna vertical de 1672 × r 24) tumbado hacia +X, sin cambiar sus medidas.
// - RhCirculo.mdx: NanohaMG tal cual (círculo horizontal) con la textura en war3mapImported.
// - RhCirculoV.mdx: el mismo círculo de pie, mirando a +X (para ponerlo delante de la copia).
// Giro (x, y, z) -> (z, y, -x): lleva +Z a +X (rotación propia). Escalas por eje después del giro.
// Uso: node modelos_v28q.cjs FUENTES SALIDA
const M = require('/home/snz/Documentos/ChatGPT/Proyect/ModelEditor/src/model.cjs');
const [src, out] = process.argv.slice(2);
M.assert(src && out, 'uso: modelos_v28q.cjs FUENTES SALIDA');

function girar(m, girarlo, esc) {
  const P = v => { const r = girarlo ? [v[2], v[1], -v[0]] : [v[0], v[1], v[2]]; return [r[0] * esc[0], r[1] * esc[1], r[2] * esc[2]]; };
  const D = v => girarlo ? [v[2], v[1], -v[0]] : [v[0], v[1], v[2]];
  const todos = [];
  for (const g of m.geosets) {
    const v = g.vertices, n = g.normals;
    for (let k = 0; k < v.length; k += 3) {
      const p = P([v[k], v[k + 1], v[k + 2]]); v[k] = p[0]; v[k + 1] = p[1]; v[k + 2] = p[2];
      todos.push(p);
      const q = D([n[k], n[k + 1], n[k + 2]]); n[k] = q[0]; n[k + 1] = q[1]; n[k + 2] = q[2];
    }
    const pts = [];
    for (let k = 0; k < v.length; k += 3) pts.push([v[k], v[k + 1], v[k + 2]]);
    M.assignBounds(g.extent, pts);
    for (const e of g.sequenceExtents) M.assignBounds(e, pts);
  }
  for (const pv of m.pivotPoints) { const p = P([pv[0], pv[1], pv[2]]); pv[0] = p[0]; pv[1] = p[1]; pv[2] = p[2]; }
  for (const nd of [...M.allNodes(m), ...m.attachments]) {
    for (const a of nd.animations) {
      const listas = [a.values, a.inTans || [], a.outTans || []];
      for (const l of listas) for (const v of l) {
        if (a.name === 'KGTR') { const p = P([v[0], v[1], v[2]]); v[0] = p[0]; v[1] = p[1]; v[2] = p[2]; }
        else if (a.name === 'KGRT') { if (girarlo) { const q = D([v[0], v[1], v[2]]); v[0] = q[0]; v[1] = q[1]; v[2] = q[2]; } }
        else if (a.name === 'KGSC') { if (girarlo) { const s = [v[2], v[1], v[0]]; v[0] = s[0]; v[1] = s[1]; v[2] = s[2]; } }
        // las demás pistas (luz, visibilidad) no tienen dirección.
      }
    }
  }
  M.assignBounds(m.extent, todos);
  for (const s of m.sequences) M.assignBounds(s.extent, todos);
  return todos;
}

const rayo = M.read(M.path.join(src, 'OrbitalRay.mdx'));
M.assert(rayo.sequences.length === 1 && rayo.particleEmitters2.length === 0 && rayo.ribbonEmitters.length === 0);
// Sin la luz Omni01 (#3, parpadea): el motor tiene 8 luces y el mapa ya las usa. Los nodos siguientes bajan un número.
M.assert(rayo.lights.length === 1 && rayo.lights[0].objectId === 3 && rayo.pivotPoints.length === 7);
rayo.lights = [];
rayo.pivotPoints.splice(3, 1);
for (const nd of [...M.allNodes(rayo), ...rayo.attachments]) {
  M.assert(nd.parentId === -1);
  if (nd.objectId > 3) nd.objectId -= 1;
}
for (const g of rayo.geosets) M.assert(Array.from(g.matrixIndices).every(i => i < 3));
const ptsR = girar(rayo, true, [1, 1, 1]);
const xs = ptsR.map(p => p[0]);
console.log('RhRayo x', Math.round(Math.min(...xs)), Math.round(Math.max(...xs)));
M.save(rayo, M.path.join(out, 'RhRayo.mdx'));

for (const [nombre, girarlo] of [['RhCirculo.mdx', false], ['RhCirculoV.mdx', true]]) {
  const c = M.read(M.path.join(src, 'NanohaMG.mdx'));
  M.assert(c.textures.every(t => t.path === 'NanohaMidx.blp'));
  for (const t of c.textures) t.path = 'war3mapImported\\NanohaMidx.blp';
  const pts = girar(c, girarlo, [1, 1, 1]);
  const b = M.bounds(pts);
  console.log(nombre, 'min', b.min.map(Math.round), 'max', b.max.map(Math.round));
  M.save(c, M.path.join(out, nombre));
}
