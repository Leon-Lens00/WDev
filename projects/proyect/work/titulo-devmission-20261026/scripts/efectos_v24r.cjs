// v24r (26/11/2026): balas naranjas para el nuevo T6 (T7 se queda con las rojas).
// Uso: node efectos_v24r.cjs EXTRAIDO_V24Q SALIDA
//  - Daemonic Arrow Orange: balas-colores (TerrainDev/assets) con la Death a 0,3 s (acortar2), como la roja del mapa
//    (comprobado: acortar2 sobre balas-colores Red da el mismo sha256 que la Red de v24q). Con sus dos texturas.
//  - Chain Grenade Orange: la de Vinz sin luz (sin_luz_v14zk) y con la Death a 0,3 s, como la azul del mapa
//    (comprobado igual con la Blue). Sus texturas son del juego.
//  - InterceptorShellNaranja: la InterceptorShell6 del mapa (roja, ya corta) con el tono naranja por el método de
//    efectos_v14zn (colores con saturación > 0,15: tono nuevo, misma saturación y brillo).
//  - BalaLigera <Arma>_Orange: la _Red del mapa con el color estático de sus dos GEOA como bala_ligera_tier.py
//    (brillo = color del tier, trazo = mitad blanco). Se comprueba que el mismo cambio sobre _Yellow da la _Red.
const M = require('/home/snz/Documentos/ChatGPT/Proyect/ModelEditor/src/model.cjs');
const cp = require('child_process');
const crypto = require('crypto');
M.assert.ok(process.argv.length === 4, 'uso: efectos_v24r.cjs EXTRAIDO SALIDA');
const [ext, out] = process.argv.slice(2).map(p => M.path.resolve(p));
const aqui = M.path.resolve(__dirname, '..');
const ACORTAR = '/home/snz/Documentos/ChatGPT/Proyect/work/bench-misiles-toy-20261110/src/modelos-cortos/acortar2.cjs';
const ASSETS = '/home/snz/Documentos/ChatGPT/Proyect/TerrainDev/assets';
const NARANJA = [0xfd, 0x7a, 0x00];
const sha = f => crypto.createHash('sha256').update(M.fs.readFileSync(f)).digest('hex');
const dir = d => { M.fs.mkdirSync(M.path.join(out, d), { recursive: true }); return M.path.join(out, d); };
const tmp = dir('tmp');
const nodo = (...a) => cp.execFileSync('node', a, { cwd: M.path.dirname(ACORTAR) }).toString();

// Daemonic Arrow
const DA = M.path.join(ASSETS, 'balas-colores/DaemonicArrow');
nodo(ACORTAR, M.path.join(DA, 'Daemonic Arrow Red.mdx'), M.path.join(tmp, 'da-red.mdx'), '0.3');
M.assert.equal(sha(M.path.join(tmp, 'da-red.mdx')), sha(M.path.join(ext, 'DaemonicArrow/Daemonic Arrow Red.mdx')), 'DA roja');
nodo(ACORTAR, M.path.join(DA, 'Daemonic Arrow Orange.mdx'), M.path.join(dir('DaemonicArrow'), 'Daemonic Arrow Orange.mdx'), '0.3');
for (const t of ['RoyalGlow', 'Purple_Star']) {
  M.assert.equal(sha(M.path.join(DA, `${t} Red.blp`)), sha(M.path.join(ext, `DaemonicArrow/${t} Red.blp`)), t);
  M.fs.copyFileSync(M.path.join(DA, `${t} Orange.blp`), M.path.join(out, `DaemonicArrow/${t} Orange.blp`));
}

// Chain Grenade
const CG = M.path.join(ASSETS, 'chain-grenade/origen/Chain Grenade');
const SINLUZ = M.path.join(__dirname, 'sin_luz_v14zk.cjs');
for (const [c, f] of [['Blue', M.path.join(tmp, 'cg-blue.mdx')], ['Orange', M.path.join(dir('ChainGrenade'), 'Chain Grenade Orange.mdx')]]) {
  nodo(SINLUZ, M.path.join(CG, `Chain Grenade ${c}.mdx`), M.path.join(tmp, `cg-${c}-sl.mdx`));
  nodo(ACORTAR, M.path.join(tmp, `cg-${c}-sl.mdx`), f, '0.3');
}
M.assert.equal(sha(M.path.join(tmp, 'cg-blue.mdx')), sha(M.path.join(ext, 'ChainGrenade/Chain Grenade Blue.mdx')), 'CG azul');

// Interceptor Shell
function hsv([r, g, b]) {
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), d = mx - mn;
  let h = 0;
  if (d > 0) h = mx === r ? ((g - b) / d) % 6 : mx === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return [(h * 60 + 360) % 360, mx > 0 ? d / mx : 0, mx];
}
function rgb([h, s, v]) {
  const c = v * s, x = c * (1 - Math.abs((h / 60) % 2 - 1)), m = v - c;
  const [r, g, b] = h < 60 ? [c, x, 0] : h < 120 ? [x, c, 0] : h < 180 ? [0, c, x] : h < 240 ? [0, x, c] : h < 300 ? [x, 0, c] : [c, 0, x];
  return [r + m, g + m, b + m];
}
const tono = (col, h) => { const [, s, v] = hsv(col); return s > 0.15 ? rgb([h, s, v]) : Array.from(col); };
{
  const h = hsv(NARANJA.map(v => v / 255))[0];
  const m = M.read(M.path.join(ext, 'war3mapImported/InterceptorShell6.mdx'));
  M.assert.equal(m.lights.length, 0);
  M.assert.equal(m.particleEmitters2.length, 23);
  M.assert.equal(m.ribbonEmitters.length, 8);
  let n = 0;
  for (const e of m.particleEmitters2) {
    M.assert.ok(!(e.animations || []).some(a => /KP2C|KPC/.test(a.name)), 'color de emisor animado');
    e.segmentColors = e.segmentColors.map(c => { n++; return new Float32Array(tono(c, h)); });
  }
  for (const r of m.ribbonEmitters) {
    M.assert.ok(!(r.animations || []).some(a => a.name === 'KRCO'), 'color de cinta animado');
    r.color = new Float32Array(tono(r.color, h)); n++;
  }
  for (const g of m.geosetAnimations) {
    M.assert.ok(!(g.animations || []).some(a => a.name === 'KGAC'), 'color de geoset animado');
    g.color = new Float32Array(tono(g.color, h)); n++;
  }
  const f = M.path.join(dir('war3mapImported'), 'InterceptorShellNaranja.mdx');
  M.save(m, f);
  for (const x of M.fs.readdirSync(M.path.dirname(f))) if (x.endsWith('.mdl')) M.fs.rmSync(M.path.join(M.path.dirname(f), x));
  const r = M.read(f);
  M.assert.equal(r.lights.length, 0);
  console.log('InterceptorShellNaranja tono', h.toFixed(1), 'colores', n,
    'secuencias', r.sequences.map(s => s.name + ' ' + [...s.interval].join('-')).join(', '));
}

// Balas ligeras
function geoa(buf, c) {
  const b = Buffer.from(buf);
  const [r, g, bl] = c.map(v => v / 255);
  const trazo = [r, g, bl].map(v => (v + 1) / 2);
  let i = 4, hecho = 0;
  while (i < b.length) {
    const tag = b.toString('latin1', i, i + 4), n = b.readUInt32LE(i + 4);
    if (tag === 'GEOA') {
      let o = i + 8, gi = 0;
      while (o < i + 8 + n) {
        const sz = b.readUInt32LE(o);
        M.assert.ok(b.readUInt32LE(o + 8) & 2, 'GEOA sin color');
        const col = gi === 0 ? trazo : [r, g, bl];
        b.writeFloatLE(col[2], o + 12); b.writeFloatLE(col[1], o + 16); b.writeFloatLE(col[0], o + 20);
        o += sz; gi++;
      }
      M.assert.equal(gi, 2); hecho++;
    }
    i += 8 + n;
  }
  M.assert.equal(hecho, 1);
  return b;
}
const lig = dir('BalaLigera');
for (const a of ['Sub', 'Fus', 'Fra', 'Esc']) {
  const prueba = geoa(M.fs.readFileSync(M.path.join(ext, `BalaLigera/${a}_Yellow.mdx`)), [0xfd, 0x00, 0x06]);
  M.assert.ok(prueba.equals(M.fs.readFileSync(M.path.join(ext, `BalaLigera/${a}_Red.mdx`))), `${a}: Yellow teñida no da la Red`);
  M.fs.writeFileSync(M.path.join(lig, `${a}_Orange.mdx`), geoa(M.fs.readFileSync(M.path.join(ext, `BalaLigera/${a}_Red.mdx`)), NARANJA));
}
M.fs.rmSync(tmp, { recursive: true });
console.log('naranjas listas en', out);
