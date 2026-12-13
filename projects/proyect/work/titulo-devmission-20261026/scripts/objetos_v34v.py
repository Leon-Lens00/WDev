#!/usr/bin/env python3
"""v34v (09/12/2026), sobre el w3a de v34u: las 36 técnicas suben de nivel en la tienda; nivel 5 = su forma cargada
con el daño normal; la R vuelve a ser la definitiva (fuera «Sin cargar hace el 40 %…» y «dura la mitad»).
Uso: objetos_v34v.py IN_W3A OUT_W3A
"""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from objetos_v12k import encode_w3a, parse_w3a  # noqa: E402
from textos_v34t import TX  # noqa: E402

a_in, a_out = sys.argv[1:3]
datos = Path(a_in).read_bytes()
aver, atab = parse_w3a(datos)
assert encode_w3a(aver, atab) == datos
NORM = ['ATb1', 'ATb2', 'ATb3', 'ATb4', 'ACb1', 'ACb5', 'ACb3', 'ACb4', 'AIq1', 'AIq2', 'AIq5', 'AIq4',
        'AFq1', 'AFq2', 'AFq3', 'AFq4', 'AVq1', 'AVq2', 'AVq3', 'AVq4', 'ASq1', 'ASq2', 'ASq3', 'ASq4',
        'ALq1', 'ALq2', 'ALq3', 'ALq4', 'AYq1', 'AYq2', 'AYq3', 'AYq4', 'AKq1', 'AKq2', 'AKq3', 'AKq4']
SUF = '|n|n|cff808080Recarga 8 s, 10 de maná. Con la carga llena (T), pasa a su versión cargada.|r'
SUF2 = '|n|n|cff808080Recarga 8 s, 10 de maná. Sube de nivel en la tienda del menú de escenarios.|r'
QUITA = [' Sin cargar hace el 40 % del daño y dura la mitad.', ' Sin cargar hace el 40 % del daño.']
TAU = {'ATb1': 'Estampida de espíritus: un espíritu gigante embiste, el golpe final aturde 2 s y abre una cruz de 4 '
               'fisuras',
       'ATb2': 'Tótem ancestral: 6 s atrae y pisa cada segundo; al final estalla y hace estallar tus fisuras',
       'ATb3': 'Salto del cielo: cae como un meteoro con rocas y bota 4 veces hacia el enemigo más cercano',
       'ATb4': 'el Terremoto ancestral entero'}
K = lambda t: f'|cffffcc00{t}|r'
A = {r[1]: i for i, r in enumerate(atab[1])}
for n, a in enumerate(NORM):
    i = A[a.encode()]
    base, rid, mods = atab[1][i]
    mods = list(mods)
    j = [q for q, m in enumerate(mods) if m[0] == b'aub1']
    assert len(j) == 1
    m = mods[j[0]]
    t = m[4].decode('utf-8')
    assert t.endswith(SUF), a
    t = t[:-len(SUF)]
    for q in QUITA:
        if q in t:
            t = t.replace(q, '', 1)
            break
    else:
        assert n % 4 != 3 or a == 'ATb4', a
    if a in TAU:
        if a == 'ATb4':
            assert t.count('|nCargada, el Terremoto ancestral entero.') == 1
            t = t.replace('|nCargada, el Terremoto ancestral entero.', '')
        if a == 'ATb1' or a == 'ATb2' or a == 'ATb3':
            c = t.index(' Las fisuras duran')
            t = t[:c] + f'|n{K("Nivel 5:")} {TAU[a]}.' + t[c:]
        else:
            t = t + f'|n{K("Nivel 5:")} {TAU[a][0].upper() + TAU[a][1:]}.'
    else:
        cg = TX[a]['cg']
        if n % 4 == 3:
            cg = cg + ', más clones que lanzan tu Q, W y E'
        t = t + f'|n{K("Nivel 5:")} {cg[0].upper() + cg[1:]}.'
    mods[j[0]] = (m[0], m[1], m[2], m[3], (t + SUF2).encode('utf-8'), m[5])
    atab[1][i] = (base, rid, mods)
Path(a_out).write_bytes(encode_w3a(aver, atab))
print('técnicas', len(NORM))
