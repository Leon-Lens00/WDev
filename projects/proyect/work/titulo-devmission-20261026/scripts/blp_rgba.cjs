// v27u: decodifica el mipmap N de un BLP con war3-model y escribe su RGBA crudo. Uso: node blp_rgba.cjs BLP MIP SALIDA
// Imprime {w, h, mipmaps}.
const fs = require('fs');
const W = require('/home/snz/Documentos/Slendytubbies-WC3-recuperado-2026-10-09/Personajes-WC3-127b/migracion-linux/runtime/node_modules/war3-model');
const b = fs.readFileSync(process.argv[2]);
const blp = W.decodeBLP(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
const img = W.getBLPImageData(blp, +process.argv[3]);
fs.writeFileSync(process.argv[4], Buffer.from(img.data.buffer, img.data.byteOffset, img.data.length));
console.log(JSON.stringify({ w: img.width, h: img.height, mipmaps: blp.mipmaps.length }));
