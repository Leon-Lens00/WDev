// soldar.cjs NM in.mdx out.mdx : une vértices idénticos (posición, normal, uv, grupo) de cada geoset; sin pérdida
const fs=require('fs'); const w=require(process.argv[2]+'/war3-model');
const b=fs.readFileSync(process.argv[3]); const m=w.parseMDX(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));
let a0=0,a1=0;
for(const g of m.Geosets){
  const V=g.Vertices,N=g.Normals,U=g.TVertices[0],G=g.VertexGroup,F=g.Faces, n=V.length/3;
  if(g.TVertices.length!==1) continue;
  const key=new Map(), ix=new Int32Array(n), V2=[],N2=[],U2=[],G2=[];
  for(let i=0;i<n;i++){
    const k=[V[3*i],V[3*i+1],V[3*i+2],N[3*i],N[3*i+1],N[3*i+2],U[2*i],U[2*i+1],G[i]].join(',');
    let j=key.get(k); if(j===undefined){j=V2.length/3; key.set(k,j); V2.push(V[3*i],V[3*i+1],V[3*i+2]); N2.push(N[3*i],N[3*i+1],N[3*i+2]); U2.push(U[2*i],U[2*i+1]); G2.push(G[i]);}
    ix[i]=j;}
  a0+=n; a1+=V2.length/3;
  g.Vertices=new Float32Array(V2); g.Normals=new Float32Array(N2); g.TVertices=[new Float32Array(U2)]; g.VertexGroup=new Uint8Array(G2);
  g.Faces=new Uint16Array(Array.from(F,i=>ix[i]));
}
fs.writeFileSync(process.argv[4],Buffer.from(w.generateMDX(m))); console.log('vértices',a0,'->',a1);
