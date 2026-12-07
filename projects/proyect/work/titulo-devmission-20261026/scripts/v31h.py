#!/usr/bin/env python3
"""v31h (04/12/2026), sobre v31g: texto de los cuadros de maldición 20 px más a la derecha (se montaba sobre el icono).
Uso: v31h.py ENTRADA_V31G.j SALIDA.j"""
import sys
from pathlib import Path

src = Path(sys.argv[1]).read_bytes().decode('latin-1')
assert 'v31g:' in src and 'v31h:' not in src and 'Lan_Reg' not in src
viejo = '    call Punt_Pos(MalC_TT[p * 6 + k], 1740. - 88., y + 1060. * 0.0105 - 3., 0.0105)'
assert src.count(viejo) == 1
src = src.replace(viejo, '    // v31h: texto 20 px más a la derecha, fuera del icono.\r\n'
                  '    call Punt_Pos(MalC_TT[p * 6 + k], 1740. - 68., y + 1060. * 0.0105 - 3., 0.0105)'
                  if '\r\n' in src else
                  '    // v31h: texto 20 px más a la derecha, fuera del icono.\n'
                  '    call Punt_Pos(MalC_TT[p * 6 + k], 1740. - 68., y + 1060. * 0.0105 - 3., 0.0105)')
src = src.replace('// v31h: texto 20 px más', '// v31h: texto 20 px más'.encode('utf-8').decode('latin-1'))
Path(sys.argv[2]).write_bytes(src.encode('latin-1'))
print('v31h listo')
