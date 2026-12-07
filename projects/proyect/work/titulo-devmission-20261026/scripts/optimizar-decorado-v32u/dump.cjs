// dump.cjs NM in.mdx out.json : geosets a JSON
const fs=require('fs'); const w=require(process.argv[2]+'/war3-model');
const b=fs.readFileSync(process.argv[3]); const m=w.parseMDX(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));
fs.writeFileSync(process.argv[4], JSON.stringify(m.Geosets.map(g=>({V:[...g.Vertices],N:[...g.Normals],UV:[...g.TVertices[0]],G:[...g.VertexGroup],F:[...g.Faces],Groups:g.Groups,M:g.MaterialID}))));
