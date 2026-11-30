// v24b (25/11/2026): retratos de los personajes de D.O.N para el panel de la selección de héroe.
// Pose fija: un fotograma de la secuencia de reposo, visto con la cámara del retrato del propio modelo, proyectado
// en el mismo sistema que los retratos ligeros del Tauren y Cairne (retrato_ligero.cjs: marco de ancho W, X hacia la
// cámara con la profundidad aplanada por ds, Y/Z en pantalla) y recortado a la pared XL/YL. Todos los vértices cuelgan
// de un único hueso con Billboarded, así que la unidad se coloca y escala como 'dta0'/'dca0' (Hero_PortraitScale).
// Se quitan partículas, cintas, luces, enganches, cámaras y el brillo de equipo; se conservan texturas, materiales,
// animación de textura y de geoset (la secuencia guardada conserva su intervalo original).
// Uso: node retrato_fijo_v24b.cjs CARPETA_ORIGINALES CARPETA_SALIDA
const fs = require('node:fs'), path = require('node:path');
const base = '/home/snz/Documentos/ChatGPT/Proyect';
const {Model, read, allNodes, save, dependency} = require(base + '/ModelEditor/src/model.cjs');
const Generic = dependency('mdx-m3-viewer/dist/cjs/viewer/handlers/mdx/genericobject').default;
const Camera = dependency('mdx-m3-viewer/dist/cjs/viewer/handlers/mdx/camera').default;
const {mat4, vec3} = dependency('gl-matrix');
const [src, out] = process.argv.slice(2);
const W = 24.36, XL = 13.5, YL = 10.7; // como retrato_ligero.cjs
// [salida, original, secuencia de reposo, desfase dentro de ella (ms), encuadre, geosets que se quitan]
// Encuadre [zoom, cx, cy, tx, ty]: el punto de pantalla (cx, cy) del retrato pasa a (tx, ty) y todo se amplía por
// zoom (unidades de marco; la cara de Goku queda en y ≈ -2,7). Ajustado con ver_retratos_v24b.cjs.
const LISTA = [
  ['RetratoGoku', 'Goku21_portrait.mdx', 'Stand', 0, [1, 0, 0, 0, 0], []],
  // Freezer: el retrato es su propio modelo de unidad con la cámara 'Frieza Cam' de la secuencia Portrait.
  ['RetratoFreezer', 'Frieza Final Form.mdx', 'Portrait', 0, [0.8, -1, 0.6, 0, -1.8], []],
  ['RetratoTrunks', 'TrunkNormal_portrait.mdx', 'Stand', 0, [1, 0, 0, 0, 0], []],
  ['RetratoNaruto', 'NarutoSage.mdx', 'Stand', 0, [1, 0, 0, 0, 0], []],
  // Kurama: la cámara del retrato lo enmarca de cuerpo entero; el geoset 1 es un plano de brillo que tapa el marco.
  ['RetratoKurama', 'NarutoKurama21_portrait.mdx', 'Stand', 0, [2.0, -0.3, 1.9, 0, -3], [1]],
  ['RetratoVegeta', 'Vegeta21_portrait.mdx', 'Stand - 1', 0, [1.1, 0, -4.4, 0, -2.7], []],
  ['RetratoVegito', 'Vegito21_portrait.mdx', 'Stand', 0, [1.05, 0, -3.6, 0, -2.7], []],
];
const informe = {};
for (const [id, file, seqName, off, [zoom, cx, cy, tx, ty], quitar] of LISTA) {
  const m = read(path.join(src, file));
  const si = m.sequences.findIndex(s => s.name === seqName);
  if (si < 0) throw new Error(id + ': sin secuencia ' + seqName);
  const f = m.sequences[si].interval[0] + off;
  const cam = new Camera(m, m.cameras[0]);
  const eye = vec3.clone(cam.position), tg = vec3.clone(cam.targetPosition), a = vec3.create(), b = vec3.create(), ro = new Float32Array(1);
  cam.getTranslation(a, si, f, 0); cam.getTargetTranslation(b, si, f, 0); cam.getRotation(ro, si, f, 0);
  vec3.add(eye, eye, a); vec3.add(tg, tg, b);
  const d = vec3.normalize(vec3.create(), vec3.subtract(vec3.create(), eye, tg));
  const r0 = vec3.normalize(vec3.create(), vec3.cross(vec3.create(), [0, 0, 1], d)), u0 = vec3.cross(vec3.create(), d, r0);
  const cs = Math.cos(ro[0]), sn = Math.sin(ro[0]);
  const r = Array.from(r0, (v, i) => v * cs + u0[i] * sn), u = Array.from(u0, (v, i) => v * cs - r0[i] * sn);
  const fov = cam.fieldOfView, near = cam.nearClippingPlane, focal = W / (2 * Math.tan(fov / 2)), distance = vec3.distance(eye, tg);
  // Pose: matrices de mundo; un nodo con Billboarded toma la orientación de la cámara (X hacia el ojo).
  const nodes = allNodes(m), objs = new Map(nodes.map((n, i) => [n.objectId, [n, new Generic(m, n, i)]])), cache = new Map();
  const world = oid => {
    if (cache.has(oid)) return cache.get(oid);
    const [n, g] = objs.get(oid), t = vec3.create(), s = vec3.create(), q = new Float32Array(4);
    g.getTranslation(t, si, f, 0); g.getRotation(q, si, f, 0); g.getScale(s, si, f, 0);
    let l = mat4.fromRotationTranslationScaleOrigin(mat4.create(), q, t, s, g.pivot);
    if (n.parentId !== -1) l = mat4.multiply(mat4.create(), world(n.parentId), l);
    if (n.flags & 8) { // billboard: base de la cámara con la escala de la columna, centrado en el pivote
      const pv = vec3.transformMat4(vec3.create(), g.pivot, l), sc = [0, 1, 2].map(c => Math.hypot(l[c * 4], l[c * 4 + 1], l[c * 4 + 2]));
      const B = [d, r, u];
      for (let c = 0; c < 3; c++) for (let k = 0; k < 3; k++) l[c * 4 + k] = B[c][k] * sc[c];
      const rp = vec3.transformMat4(vec3.create(), g.pivot, l);
      for (let k = 0; k < 3; k++) l[12 + k] += pv[k] - rp[k];
    }
    cache.set(oid, l); return l;
  };
  // Fuera el brillo de equipo (replaceableId 2), como en retrato_ligero.cjs.
  const keep = m.geosets.map((g, gi) => !quitar.includes(gi) && m.materials[g.materialId].layers.some(l => m.textures[l.textureId]?.replaceableId !== 2));
  const remapG = new Map(); let gk = 0;
  keep.forEach((k, i) => { if (k) remapG.set(i, gk++); });
  const pts = [];
  m.geosets.forEach((g, gi) => {
    if (!keep[gi]) return;
    let c = 0;
    const mats = Array.from(g.matrixGroups, k => { const ids = Array.from(g.matrixIndices.slice(c, c + k)), A = new Float64Array(16); c += k; for (const x of ids) for (let j = 0; j < 16; j++) A[j] += world(x)[j] / k; return A; });
    const P = [];
    for (let i = 0; i < g.vertices.length / 3; i++) {
      const A = mats[g.vertexGroups[i]], x = g.vertices[i * 3], y = g.vertices[i * 3 + 1], z = g.vertices[i * 3 + 2];
      const w = [A[0] * x + A[4] * y + A[8] * z + A[12], A[1] * x + A[5] * y + A[9] * z + A[13], A[2] * x + A[6] * y + A[10] * z + A[14]];
      P.push({w, depth: vec3.dot(d, eye) - vec3.dot(d, w)});
    }
    pts[gi] = P;
  });
  const maxDev = Math.max(1, ...pts.flat().filter(Boolean).map(p => Math.abs(distance - p.depth)));
  const ds = .45 / maxDev;
  let fuera = 0, total = 0, visibles = 0;
  m.geosets.forEach((g, gi) => {
    if (!keep[gi]) return;
    const v = new Float32Array(g.vertices.length);
    pts[gi].forEach((p, i) => {
      const k = focal / Math.max(near, p.depth);
      const sx = ((vec3.dot(r, p.w) - vec3.dot(r, tg)) * k - cx) * zoom + tx, sy = ((vec3.dot(u, p.w) - vec3.dot(u, tg)) * k - cy) * zoom + ty;
      total++;
      if (Math.abs(sx) > XL || Math.abs(sy) > YL || p.depth < near) fuera++;
      if (Math.abs(sx) < 12.18 && Math.abs(sy) < 9.477) visibles++;
      v.set([(distance - p.depth) * ds, Math.max(-XL, Math.min(XL, sx)), Math.max(-YL, Math.min(YL, sy))], i * 3);
    });
    g.vertices = v;
    g.normals = new Float32Array(v.length).map((_, i) => i % 3 === 0 ? 1 : 0);
    g.vertexGroups = new Uint8Array(v.length / 3);
    g.matrixGroups = new Uint32Array([1]);
    g.matrixIndices = new Uint32Array([0]);
  });
  m.geosets = m.geosets.filter((_, i) => keep[i]);
  m.geosetAnimations = m.geosetAnimations.filter(ga => remapG.has(ga.geosetId));
  for (const ga of m.geosetAnimations) ga.geosetId = remapG.get(ga.geosetId);
  const chain = new Model();
  chain.loadMdl('Version {FormatVersion 800,} Model "Chain" {}Bone "PortraitBillboard" {ObjectId 0,Billboarded,GeosetId Multiple,GeosetAnimId None,}PivotPoints 1 {{0,0,0},}');
  m.bones = chain.bones; m.helpers = []; m.lights = []; m.attachments = []; m.particleEmitters = []; m.particleEmitters2 = [];
  m.ribbonEmitters = []; m.eventObjects = []; m.cameras = []; m.collisionShapes = []; m.pivotPoints = chain.pivotPoints;
  if (m.particleEmittersPopcorn) m.particleEmittersPopcorn = [];
  const seq = m.sequences[si];
  seq.name = 'Stand'; seq.nonLooping = 0;
  m.sequences = [seq];
  m.name = 'Retrato ' + id; m.blendTime = 150;
  for (const mat of m.materials) for (const l of mat.layers) l.flags |= 1 | 16 | 32;
  for (const tex of m.textures) if (tex.replaceableId === 1) { tex.path = 'UI\\Dialogue\\PortraitTeamColor.blp'; tex.replaceableId = 0; }
  for (const g of m.geosets) g.sequenceExtents = m.sequences.map(() => g.extent);
  for (const ext of [m.extent, ...m.sequences.map(s => s.extent), ...m.geosets.flatMap(g => [g.extent, ...g.sequenceExtents])]) { ext.min.set([-40, -40, -40]); ext.max.set([40, 40, 40]); ext.boundsRadius = 70; }
  save(m, path.join(out, id + '.mdx'));
  informe[id] = {origen: file, secuencia: seqName, encuadre: [zoom, cx, cy, tx, ty], quitados: quitar, fotograma: f, vertices: total, fueraDeLaPared: fuera, enLaAbertura: visibles, ds, bytes: fs.statSync(path.join(out, id + '.mdx')).size};
}
fs.writeFileSync(path.join(out, 'retratos.json'), JSON.stringify(informe, null, 1));
console.log(JSON.stringify(informe, null, 1));
