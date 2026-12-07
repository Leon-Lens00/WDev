#!/usr/bin/env python3
"""v30l (03/12/2026): Textures\\LavaLump2.blp (War3x.mpq, brillo naranja de FountainOfSouls) en gris, para que el
fuego se pueda teñir por color de misión (fuego_colores_v30l.cjs). Cada píxel toma el máximo de sus canales; 32×32.
Uso: efectos_v30l.py LAVALUMP2.blp SALIDA.blp SALIDA.png
"""
import sys
from pathlib import Path
from PIL import Image
sys.path.insert(0, "/home/snz/Documentos/ChatGPT/Proyect/work/hud-calibracion-20261025/scripts")
sys.argv, args = [sys.argv[0], "texturas"], sys.argv[1:]
from grid import blp

im = Image.open(args[0]).convert('RGB')
assert im.size == (32, 32), im.size
g = Image.new('RGBA', im.size)
g.putdata([(m, m, m, 255) for m in (max(px) for px in im.getdata())])
g.save(args[2])
print(blp(g, Path(args[1])))
