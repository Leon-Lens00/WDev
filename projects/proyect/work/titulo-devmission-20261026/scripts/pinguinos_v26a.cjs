// v26a (27/11/2026): modelos de pingüinos para la raza 8 (Yetix), del PenguinPack de Epsilon (2010).
// Leon: "no tiene unidad pero usaremos estas, /home/snz/Documentos/PenguinPack_ByEpsilon.zip ... pinguinos kcheros la
// invadieron, comandados por alguien llamado Yetix". Copia en fuentes/pinguinos (zip y pack/).
// - Se quitan las luces (máximo 8 en el motor): sólo PenguinMarine trae una. Mismo método que doodads_v25z.cjs.
// - No se usan PolarTank ni PenguinRocketMissile: piden texturas del Tinker y Ball1/TinkerRocketRibbon que no están en
//   los MPQ de 1.27b; FallingPenguin/GoingUpPenguin son sólo efectos de muerte.
// Uso: node pinguinos_v26a.cjs DIR_PACK DIR_SALIDA (salida: <nombre>.mdx sin "_ByEpsilon")
const M = require('/home/snz/Documentos/ChatGPT/Proyect/ModelEditor/src/model.cjs');
const [pack, sal] = process.argv.slice(2);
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
const lista = [
  ['PenguinWorker_ByEpsilon/PenguinWorker_ByEpsilon.mdx', 'PenguinWorker'],
  ['AxePenguin_ByEpsilon/AxePenguin_ByEpsilon.mdx', 'AxePenguin'],
  ['PenguinMarine_ByEpsilon/PenguinMarine_ByEpsilon.mdx', 'PenguinMarine'],
  ['SpiderPenguin_ByEpsilon/SpiderPenguin_ByEpsilon.mdx', 'SpiderPenguin'],
  ['PenguinRockMage_ByEpsilon/PenguinRockMage_ByEpsilon.mdx', 'PenguinRockMage'],
  ['PenguinRockMage_ByEpsilon/PenguinRockMageMissile_ByEpsilon.mdx', 'PenguinRockMageMissile'],
  ['FlyingPenguin_ByEpsilon/FlyingPenguin_ByEpsilon.mdx', 'FlyingPenguin'],
  ['FlyingPenguin_ByEpsilon/FlyingPenguinMissile_ByEpsilon.mdx', 'FlyingPenguinMissile'],
  ['BigPenguin_ByEpsilon/BigPenguin_ByEpsilon.mdx', 'BigPenguin'],
  ['HeroPandarenRider_ByEpsilon/HeroPandarenRider_ByEpsilon.mdx', 'HeroPandarenRider'],
];
M.fs.mkdirSync(sal, { recursive: true });
for (const [ruta, nombre] of lista) {
  const m = M.read(`${pack}/${ruta}`);
  const luces = m.lights.length;
  if (!luces) { // sin luz: el archivo original tal cual
    M.fs.copyFileSync(`${pack}/${ruta}`, `${sal}/${nombre}.mdx`);
    console.log(nombre, 'copiado sin cambios');
    continue;
  }
  quitarLuces(m);
  const r = M.save(m, `${sal}/${nombre}.mdx`);
  M.fs.rmSync(`${sal}/${nombre}.mdl`, { force: true });
  M.assert.equal(r.lights.length, 0);
  M.assert.equal(r.pivotPoints.length, NODOS.reduce((s, k) => s + r[k].length, 0));
  console.log(nombre, 'luces', luces, '→ 0; secuencias', r.sequences.length, 'geosets', r.geosets.length);
}
