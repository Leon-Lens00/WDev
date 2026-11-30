// v26h (27/11/2026): luces de los doodads de la Costa del Caribe, mismo método que v25z (doodads_v25z.cjs).
// Leon: "del mapa caribe tiene como complementos u otros objetos con iluminacion, les quitamos su iluminacion como
// hicimos antes". Revisión de los 163 modelos que usan los doodads del recorte del Caribe en v26g (chunk LITE): 15
// importados tienen luz (412 piezas); ningún modelo del juego de esa zona tiene luz.
// - Faroles [pav]lantern (Yc01, 8): luz, halo aditivo y Unshaded fuera, como el LanternPost de v25z.
// - Luces de ambiente Lt*light (Yc15-19, Yc2E; 163): sólo la luz. Su único geoset es un punto, así que no queda nada
//   visible.
// - Ventanas encendidas HFMWindow*IR (Yc86-8C; 240) y el faro LightHouse1-1 (Yc2B; 1): sólo la luz; el cristal o la
//   llama aditivos son la pieza en sí y no iluminan a otros.
// Uso: node doodads_v26h.cjs DIR_IMPORTS_CARIBE DIR_SALIDA (rutas war3mapImported/...)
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
const lista = [
  ['war3mapImported/[pav]lantern.MDX', 'luz'],
  ['war3mapImported/LtBluelight.mdx', 'solo'],
  ['war3mapImported/LtLlight.mdx', 'solo'],
  ['war3mapImported/LtOrengelight.mdx', 'solo'],
  ['war3mapImported/LtPurpllight.mdx', 'solo'],
  ['war3mapImported/LtRedlight.mdx', 'solo'],
  ['war3mapImported/LtYellowlight.mdx', 'solo'],
  ['war3mapImported/HFMWindowArch_CobbleIR.mdx', 'solo'],
  ['war3mapImported/HFMWindowArch_LimeIR.mdx', 'solo'],
  ['war3mapImported/HFMWindowArch_WoodIR.mdx', 'solo'],
  ['war3mapImported/HFMWindowOval_WoodIR.mdx', 'solo'],
  ['war3mapImported/HFMWindowRectangular_RoughFrameIR.mdx', 'solo'],
  ['war3mapImported/HFMWindowRectangular_RoughIR.mdx', 'solo'],
  ['war3mapImported/HFMWindowRectangular_WoodIR.mdx', 'solo'],
  ['war3mapImported/LightHouse1-1.mdx', 'solo'],
];
for (const [ruta, tipo] of lista) {
  const m = M.read(`${orig}/${ruta}`);
  const antes = { geo: m.geosets.length, luces: m.lights.length, pe2: m.particleEmitters2.length };
  quitarLuces(m);
  if (tipo === 'luz') { sinHalo(m); sombreado(m); }
  M.fs.mkdirSync(M.path.dirname(`${sal}/${ruta}`), { recursive: true });
  // M.save elige MDX sólo con '.mdx' en minúscula; el farol se llama '[pav]lantern.MDX' en el mapa.
  const dest = `${sal}/${ruta}`, low = dest.replace(/\.mdx$/i, '.mdx');
  const r = M.save(m, low);
  if (low !== dest) M.fs.renameSync(low, dest);
  M.assert.equal(r.lights.length, 0); M.assert.equal(r.pivotPoints.length, NODOS.reduce((s, k) => s + r[k].length, 0));
  if (tipo === 'luz') M.assert.ok(r.materials.every(t => t.layers.every(l => l.filterMode >= 3 || !(l.flags & 1))));
  console.log(ruta, JSON.stringify(antes), '→', JSON.stringify({ geo: r.geosets.length, luces: r.lights.length, pe2: r.particleEmitters2.length }));
}
