# WDev — desarrollo de mapas para Warcraft III Classic 1.27b

Espacio de trabajo para crear mapas personalizados de **Warcraft III: The Frozen Throne 1.27b** (JASS/vJASS, sin
Reforged ni Lua) y las herramientas que los rodean: parches de script reproducibles, lectura/escritura de los formatos
del juego (MPQ, objetos w3u, modelos MDX, texturas BLP), editor de interfaz y análisis de código JASS.

El proyecto principal es **Dev Mission**, un mapa cooperativo de oleadas con selección de escenarios al estilo Mega Man X.

![Selección de escenario de Dev Mission](docs/capturas/10-seleccion-escenario-2026-12.jpg)

## Dev Mission

Mapa cooperativo para hasta 4 jugadores (también en LAN) construido versión a versión (v12 → v36).

- **Selección de escenarios** con cámara cenital, portal animado y tienda integrada en el menú (interfaz hecha con
  trackables y modelos, sin la API de marcos de Reforged).
- **8 escenarios + la Torre final**: cada uno con su raza de enemigos, élites, jefes con presentación y diálogos.
  La Torre tiene 5 niveles × 3 waves y mezcla jefes de los mapas recorridos con jefes propios.
- **9 personajes jugables** con habilidades Q/W/E/R, versiones cargadas y mejoras por tienda.
- **Sistema de oleadas** (WaveSys) con portales, refuerzos, variantes de enemigos e IA de persecución.
- **Música por escenario** y por nivel de la Torre, normalizada por energía (RMS) para un volumen parejo.
- Trabajo fino con los límites del motor 1.27b: tope de 100 texttags, cierres por cadenas de `elseif`, memoria de
  Proton/Windows, 8 luces, orden de dibujo de lo translúcido, sincronía en multijugador (`GetLocalPlayer`).

### Evolución (octubre → diciembre de 2026)

Capturas tomadas durante las pruebas, en orden de fecha.

| | |
|---|---|
| ![Título](docs/capturas/01-titulo-2026-10.jpg) **Oct.** Pantalla de título | ![Primera arena](docs/capturas/02-primera-arena-2026-11.jpg) **Nov.** Primera arena y HUD |
| ![Aviso de jefe](docs/capturas/03-jefe-warning-2026-11.jpg) **Nov.** Aviso de jefe | ![Tienda de cartas](docs/capturas/04-tienda-cartas-2026-11.jpg) **Nov.** Tienda de cartas entre waves |
| ![Técnicas](docs/capturas/05-tecnicas-2026-11.jpg) **Nov.** Técnicas con misiles | ![Jefe con Cairne](docs/capturas/06-jefe-cairne-2026-11.jpg) **Nov.** Presentación de jefe con HUD propio |
| ![Diálogo](docs/capturas/07-dialogo-2026-12.jpg) **Dic.** Diálogos entre personajes | ![Terreno del viaje](docs/capturas/08-terreno-viaje-2026-12.jpg) **Dic.** Terreno del viaje con varias arenas |
| ![Selección de personaje](docs/capturas/09-seleccion-personaje-2026-12.jpg) **Dic.** Selección de personaje | ![Tienda del menú](docs/capturas/11-tienda-menu-2026-12.jpg) **Dic.** Tienda de poderes en el menú |

### Cómo se construye una versión

Cada versión es un parche de texto sobre la anterior, nunca una edición a mano del mapa:

1. `scripts/vNN.py` aplica cambios exactos al `war3map.j` (cada reemplazo comprueba cuántas veces aparece).
2. `scripts/objetos_vNN.py` (si hace falta) reescribe unidades/habilidades en el w3u con `w3b_titulo.py`.
3. `scripts/hacer-vNN.sh armar`:
   - comprueba el SHA-256 del mapa de partida y que su script coincide con la carpeta;
   - pasa el parche **dos veces** y exige el mismo resultado;
   - valida con **pJASS**;
   - empaqueta con `wc3ctl` (MPQ), vuelve a extraer y compara byte a byte;
   - compara con el mapa anterior: sólo pueden cambiar o entrar los archivos esperados;
   - verifica el MPQ y publica el SHA-256.
4. `scripts/entrar-vNN.sh` copia el mapa al juego y lo lanza para la prueba manual.

Las comprobaciones se informan por separado: **validado** (estático), **probado en mapa** y **probado en
multijugador**.

El script completo de la última versión está en
[`projects/proyect/work/titulo-devmission-20261026/v36d/war3map.j`](projects/proyect/work/titulo-devmission-20261026/v36d/war3map.j)
y la guía de la carpeta en su [README](projects/proyect/work/titulo-devmission-20261026/README.md).

## Estructura

| Carpeta | Contenido |
|---|---|
| `projects/proyect/` | Copia del proyecto activo: Dev Mission (`work/titulo-devmission-*`), TerrainDev (movimiento, misiles, diálogos, inventario), WaveSys (oleadas), ModelEditor (visor y exportación de modelos), documentación e informes de errores |
| `projects/rapid-fire-prototype/`, `relativistic-classic/`, `inventorysys-lab/` | Prototipos y laboratorios aislados (disparo rápido, misiles, inventario) |
| `tools/wc3-workshop/` | CLI de sólo lectura para inspeccionar mapas y código JASS ya extraídos |
| `tools/ui-studio/` | Editor de interfaz para Warcraft III (compilado) |
| `mcp-w3/` | Adaptaciones a Warcraft III de herramientas externas: `codegraph-vjass` (grafo de código con soporte JASS/vJASS), `wc3-forge` (editor/CLI de mapas), `wc3-agent-lab` (tree-sitter y reglas para JASS) |
| `skills/` | Instrucciones de trabajo para asistentes de IA (Claude y Codex): compilación 1.27b, misiles, modelado, pruebas en Linux |
| `docs/` | Entorno compartido y documentación del taller |

## Requisitos

- Warcraft III 1.27b (en Linux, vía Proton/Wine) — no incluido.
- Python 3 con `numpy` y `Pillow`; `ffmpeg` para la música.
- `pJASS` y `wc3ctl` (MPQ) para validar y empaquetar.

## Qué no está en el repositorio

Para mantenerlo ligero y respetar derechos de terceros, **no se incluyen**: mapas compilados (`.w3x`), modelos y
texturas (`.mdx`, `.blp`), música y sonidos, archivos del juego, ejecutables, vídeos ni informes de prueba. Los
scripts que los generan sí están; los recursos se guardan aparte.

## Créditos y licencias

- `mcp-w3/codegraph-vjass` deriva de [codegraph](https://github.com/colbymchenry/codegraph) (MIT, Colby Mchenry).
- `mcp-w3/wc3-forge` conserva su licencia GPL-3.0.
- Música usada en el mapa: *MMX Regenesis* OST (no incluida). Modelos de la comunidad de Warcraft III y de otros
  mapas citados en la documentación de cada versión (no incluidos).
- Warcraft III es marca de Blizzard Entertainment. Este es un proyecto personal sin fines comerciales.
