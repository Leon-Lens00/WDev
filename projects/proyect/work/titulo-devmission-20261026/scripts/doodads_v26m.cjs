// v26m (27/11/2026): luces de los doodads del terreno Zandalari, mismo método que v26h (doodads_v26h.cjs).
// Revisión del chunk LITE en los 174 imports de los recortes (zandalari_recursos_v26m.py): sólo dos modelos tienen luz.
// - SpiritLodgeGurubashiV1.01: sólo la luz; la pieza se queda.
// - OmniLightOrangeSmall: es sólo una luz (sin geosets); no se importa y sus piezas no se colocan (zandalari_v26m.py).
// Los tipos del juego que usa la plantilla (AObd, AWfs, YOfs, YTlb, YTpb, ZWsf, ZWsw) ya estaban en el mapa.
// Uso: node doodads_v26m.cjs DIR_IMPORTS_ORIGINALES DIR_SALIDA (rutas como en imports.tsv)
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
const lista = ['SpiritLodgeGurubashiV1.01.mdx'];
for (const ruta of lista) {
  const m = M.read(`${orig}/${ruta}`);
  const antes = { geo: m.geosets.length, luces: m.lights.length, pe2: m.particleEmitters2.length };
  M.assert.ok(antes.luces > 0);
  quitarLuces(m);
  M.fs.mkdirSync(M.path.dirname(`${sal}/${ruta}`), { recursive: true });
  const r = M.save(m, `${sal}/${ruta}`);
  M.assert.equal(r.lights.length, 0); M.assert.equal(r.pivotPoints.length, NODOS.reduce((s, k) => s + r[k].length, 0));
  console.log(ruta, JSON.stringify(antes), '→', JSON.stringify({ geo: r.geosets.length, luces: r.lights.length, pe2: r.particleEmitters2.length }));
}
