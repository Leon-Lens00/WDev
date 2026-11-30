// v26t: MDL -> MDX con war3-model, y relectura del MDX para comprobarlo. Uso: node mdl_a_mdx.cjs ENTRADA.mdl SALIDA.mdx
const fs=require('fs');const wm=require('/home/snz/Documentos/Slendytubbies-WC3-recuperado-2026-10-09/Personajes-WC3-127b/migracion-linux/runtime/node_modules/war3-model');
const [src,dst]=process.argv.slice(2);
const m=wm.parseMDL(fs.readFileSync(src,'latin1'));
fs.writeFileSync(dst,Buffer.from(wm.generateMDX(m)));
const r=wm.parseMDX(new Uint8Array(fs.readFileSync(dst)).buffer);
const nodos=r.Nodes.filter(Boolean);
console.log(JSON.stringify({version:r.Version,geosets:r.Geosets.length,geosetAnims:r.GeosetAnims.length,materiales:r.Materials.length,
 texturas:r.Textures.map(t=>t.Image),nodos:nodos.length,billboard:nodos.filter(n=>n.Flags&8).map(n=>n.Name),
 secuencias:r.Sequences.map(s=>[s.Name,Array.from(s.Interval),s.NonLooping]),prioridades:r.Materials.map(x=>x.PriorityPlane),
 filtros:r.Materials.map(x=>x.Layers[0].FilterMode)}));
