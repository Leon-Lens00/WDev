// v26i (27/11/2026): marca de caída del golem, "Fountain of Souls" de Vinz (Hive Workshop, thread 322443;
// fuentes/fountain-of-souls). Leon: "en punto donde va a bajar el golem tendra un efecto especial".
// Sólo se le quita su luz (máximo 8 luces en el motor), con quitarLuces de doodads_v25z.cjs. Ghost3.blp va en la raíz.
// Uso: node efectos_v26i.cjs MDX_ORIGINAL SALIDA.mdx
const M = require('/home/snz/Documentos/ChatGPT/Proyect/ModelEditor/src/model.cjs');
const [orig, sal] = process.argv.slice(2);
const NODOS = ['bones', 'lights', 'helpers', 'attachments', 'particleEmitters', 'particleEmitters2', 'ribbonEmitters',
  'eventObjects', 'collisionShapes'];

function quitarLuces(m) {
  while (m.lights.length) {
    const id = m.lights[0].objectId;
    for (const k of NODOS) for (const n of m[k]) M.assert.notEqual(n.parentId, id);
    m.lights.shift();
    for (const k of NODOS) for (const n of m[k]) {
      if (n.objectId > id) n.objectId--;
      if (n.parentId > id) n.parentId--;
    }
    m.pivotPoints.splice(id, 1);
  }
}
function quitarGeoset(m, g) {
  m.geosets.splice(g, 1);
  const ga = m.geosetAnimations.findIndex(a => a.geosetId === g);
  if (ga >= 0) m.geosetAnimations.splice(ga, 1);
  for (const a of m.geosetAnimations) if (a.geosetId > g) a.geosetId--;
  for (const b of m.bones) {
    if (b.geosetId === g) b.geosetId = -1; else if (b.geosetId > g) b.geosetId--;
    if (ga >= 0) { if (b.geosetAnimationId === ga) b.geosetAnimationId = -1; else if (b.geosetAnimationId > ga) b.geosetAnimationId--; }
  }
}
function sinHalo(m) { // geosets cuyo material es sólo aditivo (filterMode 3)
  for (let g = m.geosets.length - 1; g >= 0; g--)
    if (m.materials[m.geosets[g].materialId].layers.every(l => l.filterMode === 3)) quitarGeoset(m, g);
}
function sombreado(m) {
  for (const t of m.materials) for (const l of t.layers) if (l.filterMode < 3) l.flags &= ~1;
}
const m = M.read(orig);
M.assert.equal(m.lights.length, 1);
quitarLuces(m);
const r = M.save(m, sal);
M.assert.equal(r.lights.length, 0);
M.assert.equal(r.pivotPoints.length, NODOS.reduce((s, k) => s + r[k].length, 0));
M.assert.deepEqual(r.sequences.map(q => q.name), ['Birth', 'Stand', 'Death']);
console.log('Fountain of Souls sin luz:', r.particleEmitters2.length, 'PE2,', r.geosets.length, 'geosets');
