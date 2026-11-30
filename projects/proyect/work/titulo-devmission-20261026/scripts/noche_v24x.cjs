// v24x (26/11/2026): noche más oscura (Leon: "hazlo más oscuro... más noche la hora del juego"). Sobre los modelos de
// v14zi (dia_v14zi.cjs) añade una meseta a las 23,0 h (±0,08 h, cuadro = 333 + 2500 × hora) con la luz directa y la
// ambiental a 0,02 (antes 0,05 a las 0 h). Mismo color de noche. Las 0 h (tutorial), el día (3,0 h) y la tarde
// (18,8 h) no cambian; la partida de noche pasa a las 23,0 h (v24x.py, Noche_Hora).
// Uso: node noche_v24x.cjs DIR_DIA_V14ZI CARPETA → DNCDarkNightsLordaeron{Terrain,Unit}.mdx
const M = require('/home/snz/Documentos/ChatGPT/Proyect/ModelEditor/src/model.cjs');
const [ent, dir] = process.argv.slice(2);
const cuadro = h => Math.round(333 + 2500 * h);
const NOCHE = { KLAI: 0.02, KLBI: 0.02 };
for (const t of ['Terrain', 'Unit']) {
  const m = M.read(`${ent}/DNCDarkNightsLordaeron${t}.mdx`);
  for (const a of m.lights[0].animations) {
    if (a.name === 'KGRT') continue;
    M.assert.equal(a.interpolationType, 1);
    const f = Array.from(a.frames), v = a.values.map(x => Array.from(x));
    const n = f.length;
    M.assert.equal(f[n - 2], 49333); M.assert.equal(f[n - 1], 60333);
    const val = NOCHE[a.name] !== undefined ? [NOCHE[a.name]] : v[n - 1];
    f.splice(n - 1, 0, cuadro(22.92), cuadro(23.08)); v.splice(n - 1, 0, val, val);
    a.frames = new Uint32Array(f); a.values = v.map(x => new Float32Array(x));
  }
  const r = M.save(m, `${dir}/DNCDarkNightsLordaeron${t}.mdx`);
  console.log(t, r.lights[0].animations.map(a => a.name + ':' + a.frames.length).join(' '));
}
