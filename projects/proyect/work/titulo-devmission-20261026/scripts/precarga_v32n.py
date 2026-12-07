#!/usr/bin/env python3
"""v32n: Precarga_Todo sin las líneas de archivos que el parche de archivos quita, y sin Preload.

Preload sólo lee el archivo a la caché del sistema; el modelo se carga en su primer uso. Cada modelo que sólo tenía
Preload pasa a DestroyEffect(AddSpecialEffect(...)) lejos (salvo TitleDummy*); el resto de Preload y PreloadEnd fuera.
Sonidos: los calientan Son_Calentar y Racha_Registrar en partida; texturas: se cargan con su modelo.

Uso: precarga_v32n.py J_ENTRADA J_SALIDA MANIFIESTO_JSON
Quita en Precarga_Todo cada Preload("ruta") y DestroyEffect(AddSpecialEffect("ruta", ...)) cuya ruta está en 'quitar'.
"""
import json, re, sys
src = open(sys.argv[1], 'rb').read().decode('latin-1')
q = {k.lower() for k in json.load(open(sys.argv[3]))['quitar']}
a = src.index('function Precarga_Todo takes')
b = src.index('\nendfunction', a)
f = src[a:b].split('\n')
fuera = 0
out = []
for ln in f:
    m = re.match(r'\s*call (?:Preload|DestroyEffect\(AddSpecialEffect)\("([^"]+)"', ln)
    if m and m.group(1).replace('\\\\', '\\').lower() in q:
        fuera += 1
        continue
    out.append(ln)
# Sin Preload: modelos sólo precargados pasan a efecto; lo demás fuera.
efectos = {m.group(1) for m in re.finditer(r'AddSpecialEffect\("([^"]+)"', '\n'.join(out))}
fin, conv, quit = [], 0, 0
for ln in out:
    m = re.match(r'(\s*)call Preload\("([^"]+)"\)\s*$', ln)
    if m:
        r = m.group(2)
        if r.lower().endswith(('.mdx', '.mdl')) and r not in efectos and 'titledummy' not in r.lower():
            fin.append('%scall DestroyEffect(AddSpecialEffect("%s", x, y))' % (m.group(1), r))
            efectos.add(r); conv += 1
        else:
            quit += 1
        continue
    if re.match(r'\s*call PreloadEnd\(', ln):
        quit += 1
        continue
    fin.append(ln)
out = fin
print('Precarga_Todo: %d Preload de modelos pasan a efecto, %d Preload/PreloadEnd fuera' % (conv, quit))
src = src[:a] + '\n'.join(out) + src[b:]
assert 'call Preload(' not in src[a:src.index('\nendfunction', a)]
open(sys.argv[2], 'wb').write(src.encode('latin-1'))
print('Precarga_Todo: %d líneas quitadas' % fuera)
