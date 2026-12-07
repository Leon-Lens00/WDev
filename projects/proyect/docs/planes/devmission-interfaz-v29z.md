# Dev Mission v29z: texturas de la interfaz más ligeras

Base: v29y (94976dd4…, prueba 87f61e3d…). Fuentes en `work/titulo-devmission-20261026/scripts/`:
`interfaz_v29z.py`, `v29z.py`, `hacer-v29z.sh` (log `hacer-v29z.log`) y `entrar-v29z(-prueba).sh`.
Análisis previo: `devmission-pesos-v29y.md`.

## Pedido (02/12/2026)

Leon: "apliquemos las fases para ver como quedan y su beneficio al peso".

## Fase 1: fuera lo que no se usa

24 texturas, 4,93 MB netos (~1,17 MB en el MPQ). `interfaz_v29z.py` vuelve a comprobar que cada una cumple una de dos
condiciones:

- ningún archivo del mapa la nombra: j, objetos, modelos y skin;
- o sólo la usa un destructible que el j no crea, que no está en el .doo y cuya familia de id no se usa en sumas.

| Texturas | Peso neto | Motivo |
|---|---|---|
| `UI\Dialogue\FrameRed/FrameBlue` | 2,8 MB | El diálogo sólo usa FrameOpen* |
| `PortraitX`, `PortraitAlia` | — | Sin uso |
| `by_wood_*` (4), `tenankesi_*` (6), `blackexp`, `az_smoke1e`, `az_ribbon1b` | — | Restos de modelos que ya no están |
| `ConsoleMinimap2`, `BTNArma0` | — | Sin uso |
| `PuntPanel`, `CuaMarco`, `CuaCabecera`, `arma-pistola`, `CuaBanda` | — | Sólo en destructibles que no se crean |

- `war3map.imp` pasa de 1363 a 1340 entradas.
- Se dejan, aunque nada las nombra, porque el motor las usa por su ruta o son mínimas:
  - `war3mapMap.blp`;
  - `TerrainArt\Barrens\Barrens_DirtGrass.blp`;
  - `DISBTNPeruca`;
  - `UI\Minimap\minimap-waypointmarker`;
  - `UI\TRSBackTexture`, `UI\smr`, `UI\BTNSellItem`.

## Fase 2: resolución según el tamaño en pantalla

- Medido en las llamadas `Title_Pic`/`Shop_Pic`/`Cua_Pic`/`Tut_SPic` con píxeles literales (pantalla de referencia de
  1920 de ancho).
- Casi todos los paneles grandes se ven entre 300 y 800 px. Su 512 es la resolución adecuada y bajarlos se vería
  borroso: **no se tocan**.
- Sólo se bajan los que nunca se ven más grandes:

| Textura | Antes | Después | Medida máxima en pantalla |
|---|---|---|---|
| ShopBtnOn/Off | 512×128 | 512×64 | 366×62 |
| ShopCatOn/Off | 512×128 | 512×64 | 340×62 |
| ShopGem | 32×64 | 16×32 | 15×26 |

- Se escriben en BLP JPEG con alfa, calidad 90.
- Ahorro: unos 0,6 MB netos y unos 0,08 MB en el MPQ.

## Fase 3: texturas del juego (pendiente de elección de Leon)

- Hojas de muestras en `work/titulo-devmission-20261026/muestras-interfaz/`: las propias frente a Console, ScoreScreen,
  EscMenu, Glues y ToolTips del juego.
- El estilo del juego (humano, dorado y piedra) no coincide con el de los paneles propios (azul y plata).
- Los bordes del juego vienen en piezas; para usarlos de marco hace falta un modelo de 9 planos.
- No se aplica nada hasta que Leon elija.

## Resultado

| Mapa | Tamaño | SHA-256 |
|---|---|---|
| v29z | 82 030 948 bytes (v29y 83 314 531, −1,28 MB) | `0c2b7876f75d8449c7efe505c8389a582e5fac147b4993eb216a1832fa64f852` |
| v29z-prueba | 82 037 734 bytes | `716c0b60c718b09601a6127b90cf7c9b7be62b01cece8ce8356589ba11a6a30e` |

- El j normal es el de v29y. En la prueba sólo cambia el registro (`lat\v29z-1.txt`).
- **Validated:**
  - pJASS correcto;
  - dos pasadas iguales;
  - bytes-diff: cambian sólo imp, wts, las 5 texturas y, en la prueba, el j; faltan exactamente los 24 quitados;
  - reextracción por hash;
  - `mpq verify`: 1663 legibles.
- **Sin jugar:** que la tienda, las cartas, el diálogo y el panel de puntos se vean igual.
