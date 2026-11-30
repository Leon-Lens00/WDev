// v26v: decodifica un BLP con war3-model y lo compara con un RGBA crudo (w*h*4). Uso: node blp_comparar.cjs BLP RGBA MIP
const fs = require('fs');
const W = require('/home/snz/Documentos/Slendytubbies-WC3-recuperado-2026-10-09/Personajes-WC3-127b/migracion-linux/runtime/node_modules/war3-model');
const b = fs.readFileSync(process.argv[2]);
const blp = W.decodeBLP(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
const img = W.getBLPImageData(blp, +(process.argv[4] || 0));
const ref = fs.readFileSync(process.argv[3]);
if (ref.length !== img.data.length) { console.log('TAMAÑO', img.width, img.height, ref.length, img.data.length); process.exit(1); }
const s = [0, 0, 0, 0]; let mx = 0;
for (let i = 0; i < ref.length; i++) { const d = Math.abs(ref[i] - img.data[i]); s[i % 4] += d; if (d > mx) mx = d; }
const n = ref.length / 4;
console.log(JSON.stringify({ w: img.width, h: img.height, mipmaps: blp.mipmaps.length, difMedia: s.map(x => +(x / n).toFixed(2)), difMax: mx }));
