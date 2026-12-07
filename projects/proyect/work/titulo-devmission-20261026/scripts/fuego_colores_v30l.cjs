// v30l (03/12/2026): copias de FountainOfSouls.mdx (marca de la tienda) teñidas por color de misión.
// Uso: node fuego_colores_v30l.cjs VISOR_MDX ORIGINAL.mdx CARPETA_SALIDA
// Cambia la textura naranja Textures\LavaLump2.blp por war3mapImported\LavaLump2Gris.blp (copia en gris, efectos_v30l.py)
// y lleva cada color de partícula y de geoset hacia el tono pedido: los saturados al tono lleno, los blancos a un
// tono claro (25 % de blanco). Alfas, tiempos y geometría no cambian.
const fs = require('fs');
const Model = require(process.argv[2] + '/dist/cjs/parsers/mdlx/model').default;
const src = fs.readFileSync(process.argv[3]);
const out = process.argv[4];
const COLORES = { Morado: [0.72, 0.22, 1.0], Azul: [0.22, 0.55, 1.0], Verde: [0.25, 1.0, 0.35], Oro: [1.0, 0.82, 0.18] };
function tinte(c, t) {
  const v = Math.max(c[0], c[1], c[2]);
  const m = Math.min(c[0], c[1], c[2]);
  const s = v > 0 ? (v - m) / v : 0;
  const w = 0.25 * (1 - s);
  return t.map(x => v * (w + (1 - w) * x));
}
for (const [nom, t] of Object.entries(COLORES)) {
  const m = new Model();
  m.load(new Uint8Array(src));
  let n = 0;
  for (const tx of m.textures) {
    if (tx.path.toLowerCase() === 'textures\\lavalump2.blp') { tx.path = 'war3mapImported\\LavaLump2Gris.blp'; n++; }
  }
  if (n !== 1) throw new Error('LavaLump2 ' + n);
  // Los colores fijos de partículas y geosets van en rojo, verde, azul: comprobado con efectos del juego de color
  // conocido (RedDragonMissile [1, 0,6, 0,09] rojo, FrostWyrmMissile [0,09, 0,56, 1] azul, DivineShieldTarget
  // [0,94, 0,71, 0] dorado). El original es un fuego naranja. Los colores animados (KGAC) no se tocan: no hay.
  const tb = t;
  for (const e of m.particleEmitters2) {
    for (let i = 0; i < e.segmentColors.length; i++) e.segmentColors[i] = Float32Array.from(tinte(Array.from(e.segmentColors[i]), tb));
  }
  for (const g of m.geosetAnimations) {
    g.color = Float32Array.from(tinte(Array.from(g.color), tb));
    if (g.animations.some(a => a.name === 'KGAC')) throw new Error('color animado');
  }
  const b = Buffer.from(m.saveMdx());
  fs.writeFileSync(out + '/FountainOfSouls' + nom + '.mdx', b);
  console.log(nom, b.length);
}
