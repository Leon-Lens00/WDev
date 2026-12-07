"""v33l (07/12/2026), sobre v33k: fuera el aviso de depuración «Clic en zona k» de v33j (la causa era la textura
TitleHit.blp que quitó v32n; hacer-v33l.sh la vuelve a importar con YtxChillStar.blp). Queda «Tocando el límite»
(Leon: por si pasara algo a futuro). Entendido sigue aceptando los botones 50-52 entre mapas.
Uso: v33l.py J_ENTRADA J_SALIDA"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_text(encoding='latin-1')
v = '''        // v33j: depuración (Leon: Entendido no se podía pulsar); también los botones vecinos de esa fila.
        call DisplayTimedTextToPlayer(Player(p), 0., 0., 6., "|cffff2020Clic en zona " + I2S(k) + "|r")
'''
n = '''        // v33j: también los botones vecinos de esa fila. v33l: sin el aviso de depuración (faltaba TitleHit.blp).
'''
v, n = v.encode('utf-8').decode('latin-1'), n.encode('utf-8').decode('latin-1')
assert src.count(v) == 1
src = src.replace(v, n)
Path(sys.argv[2]).write_text(src, encoding='latin-1')
print('v33l ok')
