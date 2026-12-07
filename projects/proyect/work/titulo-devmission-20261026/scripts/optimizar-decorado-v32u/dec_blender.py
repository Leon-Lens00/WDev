# blender --background --factory-startup --python dec_blender.py -- in.json out.json ratio[,ratio...]
# Reduce cada geoset con Decimate (colapso). Ratio 1 = sin tocar; 0 = quitar geoset (duplicado).
import bpy, bmesh, json, sys
from mathutils import kdtree, Vector
a = sys.argv[sys.argv.index('--') + 1:]
geo = json.load(open(a[0])); rs = [float(x) for x in a[2].split(',')]
rs += [rs[-1]] * (len(geo) - len(rs))
out = []
for gi, (g, r) in enumerate(zip(geo, rs)):
    if r == 0:
        out.append(None); continue
    nv = len(g['V']) // 3
    P = [tuple(g['V'][3*i:3*i+3]) for i in range(nv)]
    UV = [tuple(g['UV'][2*i:2*i+2]) for i in range(nv)]
    if r >= 1:
        out.append(g); continue
    # soldar por posición (las costuras UV quedan en los loops)
    llave, idx, pos = {}, [], []
    for p in P:
        k = tuple(round(c, 4) for c in p)
        if k not in llave:
            llave[k] = len(pos); pos.append(p)
        idx.append(llave[k])
    F = [tuple(g['F'][3*i:3*i+3]) for i in range(len(g['F']) // 3)]
    me = bpy.data.meshes.new('g'); bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pos]; bm.verts.ensure_lookup_table()
    uvl = bm.loops.layers.uv.new('UV')
    for f in F:
        try:
            fa = bm.faces.new([vs[idx[i]] for i in f])
        except ValueError:      # cara repetida (dos caras del mismo plano): nueva copia de vértices
            fa = bm.faces.new([bm.verts.new(P[i]) for i in f])
        for lp, i in zip(fa.loops, f):
            lp[uvl].uv = UV[i]
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new('g', me); bpy.context.collection.objects.link(ob)
    md = ob.modifiers.new('d', 'DECIMATE'); md.decimate_type = 'COLLAPSE'; md.ratio = r; md.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get(); me2 = ob.evaluated_get(dg).to_mesh()
    me2.calc_loop_triangles()
    uvd = me2.uv_layers[0].data
    # árbol de vértices originales (posición + uv) para normal y grupo
    kd = kdtree.KDTree(nv)
    for i in range(nv):
        kd.insert(Vector((P[i][0], P[i][1], P[i][2])), i)
    kd.balance()
    nuevo, V2, N2, U2, G2, F2 = {}, [], [], [], [], []
    for t in me2.loop_triangles:
        for li, vi in zip(t.loops, t.vertices):
            u = tuple(uvd[li].uv)
            co = me2.vertices[vi].co
            fn = t.normal
            cand = kd.find_n(co, 12)
            # vértice original más parecido: cerca, misma UV y normal del lado de la cara (aristas duras)
            best = min(cand, key=lambda c: c[2] + 50 * ((UV[c[1]][0]-u[0])**2 + (UV[c[1]][1]-u[1])**2) ** .5
                       + 20 * (1 - sum(g['N'][3*c[1]+j] * fn[j] for j in range(3))))[1]
            k = (vi, round(u[0], 5), round(u[1], 5), tuple(round(x, 2) for x in g['N'][3*best:3*best+3]), g['G'][best])
            if k not in nuevo:
                nuevo[k] = len(V2) // 3
                V2 += list(co); N2 += g['N'][3*best:3*best+3]; U2 += list(u); G2.append(g['G'][best])
            F2.append(nuevo[k])
    print('geoset', gi, nv, 'v', len(F), 't ->', len(V2)//3, 'v', len(F2)//3, 't')
    out.append(dict(g, V=V2, N=N2, UV=U2, G=G2, F=F2))
    ob.to_mesh_clear()
json.dump(out, open(a[1], 'w'))
