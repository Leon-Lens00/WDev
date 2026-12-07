#!/usr/bin/env python3
"""v32n: diálogos con SubString en lugar de cada paso de la máquina de escribir guardado.

Uso: dialogo_v32n.py J_ENTRADA J_SALIDA

Antes: DialogueBody0..11[cursor] guardaba el texto de los 12 renglones en cada paso (12.714 pasos por 12 renglones) y
DialoguePause[cursor] su pausa. Ahora, por página p y renglón k (i = p * 12 + k):
- Dlg_Lin[i]: texto completo del renglón, sin tildes ni signos especiales (sólo ASCII: SubString corta bytes);
- Dlg_Off[i]: pasos de la página antes de que aparezca su primera letra (incluye el paso del espacio de cada salto);
- Dlg_PausaTxt[p]: un carácter por paso, '1' normal o '6' pausa de puntuación (igual que DialoguePause).
DialogueText(slot, cursor) devuelve SubString(Dlg_Lin[i], 0, cursor - Start - Off). Los cursores se renumeran porque
quitar ¿ ¡ « » quita sus pasos. El resto de datos de página (posiciones, colores, orador) no cambia.
"""
import re
import sys

src = open(sys.argv[1], 'rb').read().decode('latin-1')
TRANS = str.maketrans({'á': 'a', 'é': 'e', 'í': 'i', 'ó': 'o', 'ú': 'u', 'ü': 'u', 'ñ': 'n', 'Á': 'A', 'É': 'E',
                       'Í': 'I', 'Ó': 'O', 'Ú': 'U', 'Ü': 'U', 'Ñ': 'N'})
QUITA = set('¿¡«»')


def u(x):
    return x.encode('latin-1').decode('utf-8')


def limpia(t):
    t = ''.join(ch for ch in t.translate(TRANS) if ch not in QUITA)
    assert all(32 <= ord(ch) < 127 and ch not in '"\\|' for ch in t), t
    return t


def jstr(t):
    return '"' + t + '"'


funcs = list(re.finditer(r'^\s*(?:constant\s+)?function (\w+) takes.*?^\s*endfunction\n?', src, re.M | re.S))
resumen = []
reemplazos = []  # (ini, fin, texto)
for pre in ('DialogueData___', 'DialogueData2___', 'DialogueData3___'):
    loads = [m for m in funcs if re.fullmatch(pre + r'Load\d+', m.group(1))]
    d = ''.join(m.group(0) for m in loads)
    B = {(int(k), int(c)): u(v) for k, c, v in re.findall(r'set DialogueBody(\d+)\[(\d+)\] = "((?:[^"\\]|\\.)*)"', d)}
    P = {int(c): int(v) for c, v in re.findall(r'set DialoguePause\[(\d+)\] = (\d+)', d)}
    st = {int(p): int(v) for p, v in re.findall(r'set DialogueStart\[(\d+)\] = (\d+)', d)}
    en = {int(p): int(v) for p, v in re.findall(r'set DialogueEnd\[(\d+)\] = (\d+)', d)}
    assert sorted(st) == list(range(len(st))) and max(st) * 12 + 11 < 8191
    nuevo = {}  # p -> (start, end, lineas, offs, pausas)
    cur = 0
    comprobados = 0
    for p in sorted(st):
        S, E = st[p], en[p]
        fin = [B.get((k, E), '') for k in range(12)]
        pasos = []  # (slot o None, char, pausa)
        for c in range(S + 1, E + 1):
            crece = [k for k in range(12) if len(B.get((k, c), '')) != len(B.get((k, c - 1), ''))]
            assert len(crece) <= 1, (p, c, crece)
            if crece:
                k = crece[0]
                a, b = B.get((k, c - 1), ''), B.get((k, c), '')
                assert len(b) == len(a) + 1 and b.startswith(a), (p, c)
                pasos.append((k, b[-1], P.get(c, 1)))
            else:
                pasos.append((None, '', P.get(c, 1)))
        assert all(v in (1, 6) for _, _, v in pasos)
        vivos = [x for x in pasos if x[1] not in QUITA]
        lin = [limpia(t) for t in fin]
        offs = []
        for k in range(12):
            i = next((n for n, x in enumerate(vivos) if x[0] == k), None)
            offs.append(i if i is not None else len(vivos))
            assert ''.join(x[1] for x in vivos if x[0] == k).translate(TRANS) == lin[k], (p, k)
        pausas = ''.join(str(x[2]) for x in vivos)
        ns, ne = cur, cur + len(vivos)
        # Comprobación: en cada paso conservado, el texto nuevo = el viejo limpio.
        n = 0
        for j, c in enumerate(range(S + 1, E + 1)):
            if pasos[j][1] in QUITA:
                continue
            n += 1
            for k in range(12):
                m = n - offs[k]
                nuevo_txt = '' if m <= 0 else lin[k][:m]
                assert nuevo_txt == limpia(B.get((k, c), '')), (pre, p, c, k)
                comprobados += 1
        nuevo[p] = (ns, ne, lin, offs, pausas)
        cur = ne + 1
    resumen.append('%s: %d páginas, pasos %d -> %d, %d comprobaciones' % (pre, len(st), max(en.values()) + 1, cur,
                                                                          comprobados))
    # Reescribir cada Load: sin Body/Pause; Start/End renumerados; textos nuevos tras DialogueSpeaker.
    for m in loads:
        out = []
        for ln in m.group(0).split('\n'):
            if re.match(r'\s*set Dialogue(Body\d+|Pause)\[', ln):
                continue
            r = re.match(r'(\s*)set Dialogue(Start|End)\[(\d+)\] = (\d+)\s*$', ln)
            if r:
                p = int(r.group(3))
                ln = '%sset Dialogue%s[%d] = %d' % (r.group(1), r.group(2), p, nuevo[p][0 if r.group(2) == 'Start' else 1])
            r = re.match(r'(\s*)set DialogueSpeaker\[(\d+)\] = "((?:[^"\\]|\\.)*)"\s*$', ln)
            if r:
                p = int(r.group(2))
                sp = r.group(1)
                ln = '%sset DialogueSpeaker[%d] = %s' % (sp, p, jstr(limpia(u(r.group(3)))))
                _, _, lin, offs, pausas = nuevo[p]
                for k in range(12):
                    if lin[k]:
                        ln += '\n%sset Dlg_Lin[%d] = %s' % (sp, p * 12 + k, jstr(lin[k]))
                    ln += '\n%sset Dlg_Off[%d] = %d' % (sp, p * 12 + k, offs[k])
                ln += '\n%sset Dlg_PausaTxt[%d] = "%s"' % (sp, p, pausas)
            out.append(ln)
        reemplazos.append((m.start(), m.end(), '\n'.join(out)))

for a, b, t in sorted(reemplazos, reverse=True):
    src = src[:a] + t + src[b:]
src = src.encode('latin-1', errors='strict').decode('latin-1')

# Lectores.
a = src.index('function DialogueText takes integer slot, integer cursor returns string')
b = src.index('endfunction', a) + len('endfunction')
src = src[:a] + '''function DialogueText takes integer slot, integer cursor returns string
    // v32n: el renglón completo cortado con SubString (texto sólo ASCII: un byte por letra).
    local integer i = ConversationUI___Page * 12 + slot
    local integer n = cursor - DialogueStart[ConversationUI___Page] - Dlg_Off[i]
    if n <= 0 then
        return ""
    endif
    if n >= StringLength(Dlg_Lin[i]) then
        return Dlg_Lin[i]
    endif
    return SubString(Dlg_Lin[i], 0, n)
endfunction

function Dlg_Pausa takes nothing returns integer
    local integer k = ConversationUI___Cursor - DialogueStart[ConversationUI___Page]
    return S2I(SubString(Dlg_PausaTxt[ConversationUI___Page], k - 1, k))
endfunction''' + src[b:]
v = 'I2R(DialoguePause[ConversationUI___Cursor])'
assert src.count(v) == 1
src = src.replace(v, 'I2R(Dlg_Pausa())')

# Globales.
g_fin = src.index('\nendglobals')
g = src[:g_fin]
n0 = len(g)
g = re.sub(r'\n\s*string array DialogueBody\d+\b[^\n]*', '', g)
g = re.sub(r'\n\s*integer array DialoguePause\b[^\n]*', '', g)
assert len(g) < n0
g += '\nstring array Dlg_Lin\ninteger array Dlg_Off\nstring array Dlg_PausaTxt'
src = g + src[g_fin:]
assert not re.search(r'\bDialogue(Body\d+|Pause)\b', src)
open(sys.argv[2], 'wb').write(src.encode('latin-1'))
print('\n'.join(resumen))
