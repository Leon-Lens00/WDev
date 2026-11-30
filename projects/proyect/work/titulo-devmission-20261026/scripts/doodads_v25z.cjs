// v25z (27/11/2026): luces de los doodads de la Ciudadela en adelante, mismo método que v14ze (doodads_v14ze.cjs).
// Leon: "ve revizando desde la ciudad en adelante que no tenga complementos o decoracion con iluminacion que podria
// chocar con nuestra iluminacion ... en la ciudad creo hay faros que iluminan". Revisión de los 241 modelos de
// war3map.doo de v25y (chunk LITE): sólo cuatro del juego tienen luz y no estaban reemplazados:
// - LanternPost de Cityscape (YOlp, faro: Ciudadela 4, Gold Port 31): luz omni, halo aditivo y Unshaded fuera, como
//   el LanternPost0/1 de v14ze.
// - City_LowWall_TallEndCapWithLantern (YSll, muro con farol: Ciudadela 2, Gold Port 2): sólo la luz (un geoset opaco).
// - CrystalShield (XOcs, Ciudadela 1) y Lightningbolt (YOlb, rayo cinemático, Ciudadela 1): sólo la luz; su brillo
//   aditivo no ilumina a otros y es la pieza en sí.
// Uso: node doodads_v25z.cjs DIR_ORIG DIR_SALIDA (las dos con rutas Doodads/...)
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
  ['Doodads/Cityscape/Props/LanternPost/LanternPost.mdx', 'luz'],
  ['Doodads/Cityscape/Structures/City_LowWall_TallEndCapWithLantern/City_LowWall_TallEndCapWithLantern.mdx', 'solo'],
  ['Doodads/Cityscape/Props/CrystalShield/CrystalShield.mdx', 'solo'],
  ['Doodads/Cinematic/Lightningbolt/Lightningbolt.mdx', 'solo'],
];
for (const [ruta, tipo] of lista) {
  const m = M.read(`${orig}/${ruta}`);
  const antes = { geo: m.geosets.length, luces: m.lights.length, pe2: m.particleEmitters2.length };
  quitarLuces(m);
  if (tipo === 'luz') { sinHalo(m); sombreado(m); }
  M.fs.mkdirSync(M.path.dirname(`${sal}/${ruta}`), { recursive: true });
  const r = M.save(m, `${sal}/${ruta}`);
  M.assert.equal(r.lights.length, 0); M.assert.equal(r.pivotPoints.length, NODOS.reduce((s, k) => s + r[k].length, 0));
  if (tipo === 'luz') M.assert.ok(r.materials.every(t => t.layers.every(l => l.filterMode >= 3 || !(l.flags & 1))));
  console.log(ruta, JSON.stringify(antes), '→', JSON.stringify({ geo: r.geosets.length, luces: r.lights.length, pe2: r.particleEmitters2.length }));
}
