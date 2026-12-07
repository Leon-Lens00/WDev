// v32t (06/12/2026): luces de los doodads de Battlegrounds v0.12 y ESD 0.203, mismo método que v26h (doodads_v26h.cjs).
// Revisión del chunk LITE en todos los modelos de los recortes: sólo tres tienen luz y se usan:
// - StromgardeLumberMill (importado de Battlegrounds, D009, 1 pieza): sólo la luz.
// - BrazierOmni (LObz, del juego; ESD 10 piezas): sólo la luz; el fuego son partículas y no ilumina a otros. Se
//   reemplaza con su misma ruta del juego, como LanternPost y TorchHumanOmni en v14ze/v25z.
// La farola Elwynn_LampPost01 (D014) pasa a LOlp, ya sin luz desde v14ze; los ayuntamientos D01E/D01F no se traen.
// Uso: node doodads_v32t.cjs ENTRADA.mdx SALIDA.mdx [ENTRADA SALIDA ...]
const M = require('/home/snz/Documentos/ChatGPT/Proyect/ModelEditor/src/model.cjs');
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
const a = process.argv.slice(2);
M.assert.ok(a.length > 0 && a.length % 2 === 0);
for (let i = 0; i < a.length; i += 2) {
  const m = M.read(a[i]);
  const antes = m.lights.length;
  M.assert.ok(antes > 0, a[i]);
  quitarLuces(m);
  M.fs.mkdirSync(M.path.dirname(a[i + 1]), { recursive: true });
  const r = M.save(m, a[i + 1]);
  M.assert.equal(r.lights.length, 0);
  M.assert.equal(r.pivotPoints.length, NODOS.reduce((s, k) => s + r[k].length, 0));
  console.log(M.path.basename(a[i]), 'luces', antes, '-> 0');
}
