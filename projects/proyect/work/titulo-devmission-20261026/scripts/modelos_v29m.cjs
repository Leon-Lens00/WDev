// v29m (01/12/2026): modelos nuevos del Shinigami (fuentes/shinigami-v29m, sólo leído).
// - ShiManoDemonio.mdx: Demon Hand de Judash137. Su Birth trae el límite de la secuencia a 0 (radio 0): se le pone el
//   de la pose animada (cada 25 ms), para que no la recorte la vista al salir su origen. Lo demás, tal cual.
// - ShiImpale.mdx: Chain Impale de Judash137, tal cual.
// Uso: node modelos_v29m.cjs FUENTES SALIDA
const {fs,path,read,pose,assignBounds,frames,save}=require('/home/snz/Documentos/ChatGPT/Proyect/ModelEditor/src/model.cjs');
const [src,out]=process.argv.slice(2);
const m=read(path.join(src,'DemonHand.mdx'));
if(m.sequences.length!==1||m.sequences[0].name!=='Birth'||m.sequences[0].extent.boundsRadius!==0)throw new Error('mano: secuencia inesperada');
const pts=[];for(const t of frames(m,0,25)){const {points}=pose(m,0,t);for(const g of points)pts.push(...g);}
assignBounds(m.sequences[0].extent,pts);
save(m,path.join(out,'ShiManoDemonio.mdx'));
console.log('mano: límite',[...m.sequences[0].extent.min].map(Math.round)+'',[...m.sequences[0].extent.max].map(Math.round)+'','radio',Math.round(m.sequences[0].extent.boundsRadius));
const b=fs.readFileSync(path.join(src,'ChainImpale.mdx'));
if(b.includes('war3mapImported'))throw new Error('impale con rutas del mapa');
fs.writeFileSync(path.join(out,'ShiImpale.mdx'),b);
console.log('impale:',b.length,'bytes');
