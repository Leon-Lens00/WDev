# Dev Mission — scripts de versión

Cada versión del mapa (`TerrainDev-Titulo-vNN.w3x`) se genera a partir de la anterior con scripts de esta carpeta.
Los mapas, modelos, texturas y música no se versionan; aquí quedan el código que los produce y el script final.

## Nombres

| Archivo | Qué hace |
|---|---|
| `scripts/vNN.py` | Parche del `war3map.j`: reemplazos exactos con recuento obligatorio y comentarios `// vNN:` en el código |
| `scripts/objetos_vNN.py` | Cambios en objetos (unidades, habilidades) leyendo y escribiendo el w3u con `w3b_titulo.py` |
| `scripts/hacer-vNN.sh` | Armado reproducible: SHA de entrada, dos pasadas idénticas, pJASS, MPQ, reextracción, diferencia esperada, SHA de salida |
| `scripts/entrar-vNN*.sh` | Lanzadores de prueba (normal, `-torre`, `-prueba`, `-jugadores`, etc.) |
| `scripts/lan*-vNN.sh` | Pruebas en LAN con varios clientes |
| `scripts/prueba_vNN.py` | Lectura de registros de una prueba |
| `scripts/musica_vNN.py` | Conversión y nivelado por RMS de la música |
| `scripts/*_vNN/` | Datos generados para una versión (diálogos, puntos, tablas) |
| `v36d/war3map.j` | Script completo de la última versión incluida |

## Módulos reutilizables

- `w3b_titulo.py`: lector/escritor de tablas de objetos (w3u/w3a…), con comprobación de ida y vuelta.
- `blp_jpeg.py`: escritura de texturas BLP1 JPEG con alfa y mipmaps.
- `nombre_version.py`: nombre y descripción del mapa con su versión.

## Historial

Cada cambio está explicado en lenguaje de juego en la guía de la skill
[`skills/claude/mapa-dev-mission`](../../../../skills/claude/mapa-dev-mission/) y en los comentarios `// vNN:` del
script.
