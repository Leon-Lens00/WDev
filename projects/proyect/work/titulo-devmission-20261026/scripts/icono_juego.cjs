// v33o: saca iconos BTN del juego (war3.mpq/War3x.mpq) a RGBA 64x64. Uso: node icono_juego.cjs SALIDA_DIR BTNNombre...
// Luego: magick -size 64x64 -depth 8 rgba:X.rgba X.png
const fs=require('fs');
const V='/home/snz/Documentos/ChatGPT/FrozenThone/tools/wc3-addons/marinos_audit/tools/node_modules/mdx-m3-viewer/dist/cjs/parsers/mpq';
const M=require(V+'/archive.js').default;
const W=require('/home/snz/Documentos/Slendytubbies-WC3-recuperado-2026-10-09/Personajes-WC3-127b/migracion-linux/runtime/node_modules/war3-model');
const G='/home/snz/Documentos/ChatGPT/FrozenThone/games/WarcraftIII-1.27b/';
const D=process.argv[2]; const names=process.argv.slice(3);
for (const m of ['war3.mpq','War3x.mpq']){
 const a=new M(); a.load(new Uint8Array(fs.readFileSync(G+m)),true);
 for(const n of names){ const f=a.get('ReplaceableTextures\\CommandButtons\\'+n+'.blp'); if(!f) continue;
  const b=f.bytes(); const blp=W.decodeBLP(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)); const img=W.getBLPImageData(blp,0);
  fs.writeFileSync(D+'/'+n+'.rgba',Buffer.from(img.data.buffer,img.data.byteOffset,img.data.length)); console.log(n,img.width,img.height);}
}
