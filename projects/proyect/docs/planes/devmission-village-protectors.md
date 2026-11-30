# Dev Mission: Village Protectors como cuarto escenario

Pedido de Leon del 26/11/2026: "agregaremos un mapa nuevo, es este /home/snz/Documentos/VP_ENG_V154.w3x";
"primero integra el mapa para poner los puntos, luego también me dices cómo adaptar esas oleadas a nuestras 10 tandas".
El diálogo de intro propuesto (14 mensajes, Tauren y Cairne) le pareció bien, pero se rehará tras un cambio en el mapa.

## Fuente

- `/home/snz/Documentos/VP_ENG_V154.w3x`, sólo lectura, SHA-256 `e0560e77…`. Village Protectors 1.54 (Leforyer).
  Protegido: sin war3mapUnits.doo; el script completo da unidades, oleadas y rects. Copia y extracción en el scratchpad.
- 160 × 160 casillas, Village (V), 9 tiles, cliffs CVdi/CVgr, 2173 doodads, 20 rampas especiales.
- 7 oleadas con jefe (Flesh Golem → Queen of Suffering) y etapa final con Vulcanus.

## Fase 1: terreno (VP al sur desde el 26/11; falta el guardado de Leon)

**Cambio 26/11:** con VP al este el mapa llegaba a X 33792 y el editor se cerraba ("Memoria insuficiente",
informe `informes/errores/2026-11-26-vp-puntos-editor-memoria.md`). `scripts/vp_pegar_sur.py` lo pone al sur: malla
352 × 448, origen (-15360, -31744), VP +7168 en X y -19712 en Y, zona con paso X -1792..16128, Y -29696..-10752,
Fuente de la Vida (7428, -22717); área jugable 327 × 423. `puntos/VP-Puntos.w3x` `2fa7fed4…`. Lo de abajo describe
el pegado anterior al este (v25r lo lleva).


`work/titulo-devmission-20261026/scripts/vp_pegar.py` sobre el terreno de v25q:

- Mapa de 352 × 272 a **384 × 272** casillas, ampliado sólo al este; nada existente se mueve.
- Recorte de VP (vértices 8..152 × 4..156) debajo de Gold Port: +23040 en X, +2816 en Y. Zona con paso:
  X 14080..32000, Y −7168..11776. Fuente de la Vida en (23300, −189).
- Tiles: Zdrg → Zgrs, Avin → Zvin, Zdtr → Zdrt (en Swamped y 36 en Gold Port); entran Vgrt, Vdrr y Dlav.
  Vgrs → Vgrt, Vdrt → Zdrt, Vrck/Ddkr/Drds → Vdrr, Vcbp → Yrtl. Ydtr (caminos de ciudad y Gold Port) sin tocar.
- Cliffs CVdi → CZdi, CVgr → CZlb. Agua, capas y 20 rampas especiales conservadas.
- 1908 doodads dentro del recorte; B000 → ATtr, B006 → LTcr; sin D002/D005 (hierbas importadas), D00G, D000.
- w3i: márgenes 15/10/15/10, área jugable 359 × 247.
- Copia para el editor: `puntos/VP-Puntos.w3x` (`1cc3c4f7…`, rehecho: cliffs 15 de VP cerraban el editor), base el guardado `GoldPort-Puntos.w3x` (`ee86efce…`)
  con sus marcadores. Reextracción por cmp de w3e, wpm, shd, doo y w3i; `mpq verify` correcto. Vista:
  `puntos/VP-Puntos-vista.png`. No abierto en el editor.
- Pendiente: que Leon coloque en VP los `nPto`, `nPtA` (+ `hpea`) y `nPtB` y guarde.

## Fase 2: oleadas en 10 tandas (aprobada por Leon: "Sí, así"; en v25r)

Raza fija nueva para VP ("demonios"). De VP sólo modelos y tipo de ataque; vida y daño con nuestras reglas Rush.

| Tanda | Común nuevo | Élite (extra de VP) | Jefe |
|---|---|---|---|
| 1 | Zombi | Flesh Golem | Flesh Golem (el jefe de la tanda 1 es la élite 0) |
| 2 | Acólito (dist.) | Lurker | Fel Stalker |
| 3 | Zergling | Trol de nieve | Ice Spectrum |
| 4 | Hidralisco (dist.) | Carro de carne | Felguard |
| 5 | Banshee (dist.) | Esqueleto berserker | Fallen Witch |
| 6 | Necrófago | Escorpión | Reina nerubiana |
| 7 | Esqueleto mago (dist.) | Destructor | Queen of Suffering |
| 8 | Demonio nerubiano | Abominación | Demonio guardián |
| 9 | Gárgola (vuela) | Mutante | Infernal Stalker gigante |
| 10 | Demonio de lava (dist.) | Demonio guardián | Vulcanus |

Faceless queda fuera: el jefe de la tanda 1 es la élite del tipo 0 (`DevJefe_Id`), así que esa élite es Flesh Golem.

## v25r: raza 7 (hecha, sin jugar)

- `scripts/objetos_v25r.py`: zc7k/ze7k/zj7k con aspecto de VP (vida y daño de la ranura de pattack, regla de
  artillería de v23l), presentación yp/yk/yi, carteles YN. Modelos en `modelos/razas-v25r` (SHA256SUMS): Lurker,
  Troll_SnowTroll, SkeletonBerserker, The Decay, HellstoneGolem, MastermindMissile + Lurker.blp y TrollSnow_Lite.blp.
- `scripts/jefe_pres_v25r.py`: retratos y barras de los 10 jefes. `scripts/v25r.py`: rangos 8 × 256, nombre
  "Demonios", plural "Las Banshees", máscaras de distancia común 986 / élite 74 / jefe 116 con
  `Raza_DistanciaE/J` y perfiles de IA `DevWave_PerfilE/J`, barras, círculos de impacto, IA hasta k 79, medidas.
- Terreno de VP en el mapa (vp_pegar.py con `puntos/vp154-terreno`).
- Ningún escenario normal usa aún la raza 7; en `v25r-prueba` los tres escenarios traen demonios.
- Falta: puntos de Leon en `puntos/VP-Puntos.w3x`, escenario 3 (Esc_Datos, puntos, tienda, munición,
  Arena_Camara, orden tras Gold Port, `Raza_DeEsc(3) = 7`), y el diálogo rehecho tras el cambio del mapa.

## v25s: escenario 3 en tres tramos (hecha, sin jugar)

Pedido de Leon (26/11, tras guardar `puntos/guardado-vp-1747`): cliffs del tipo natural ("el de village lleva el
deforme"), zonas de decoración quitadas por él, tres tramos (izquierda tandas 1-3, derecha 4-6, centro 7-10) con fundido
rápido al cambiar, obligatorio limpiar el tramo, Pozo del Sol decorativo morado que vuelve a su color al terminar, y el
diálogo arreglado.

- Terreno (`scripts/vp_leon_v25s.py`, tras `vp_pegar_sur.py` sobre el terreno de v25q): sur de su guardado con todos los
  cliffs en CZdi (62125 vértices; él tenía CZlb/CYsq), wpm con la máscara fuera de VP otra vez (el editor la
  recalcula), doodads y rampas de VP del guardado (1499 doodads, 16 rampas). Norte idéntico al de v25q.
- Tramos (`scripts/vp_tramos_v25s.py`, salida `v25s/tramos-v25s.json`): las tres zonas con paso del sur, cada marcador
  con la suya. Izquierda 17 `nPto`, 3 tiendas, 8 munición; derecha 16/3/8; centro 21/4/11. Inicio: corona de 8 en
  un punto despejado (centro a 500-900 de la Fuente). Visión por tramo (caja + 384); cámara de toda VP
  (-2208, -27904, 16800, -15232), 1,5:1.
- `scripts/v25s.py`: escenario 3 tras Gold Port (Raza 7, `Esc_Final` con 3, diálogo 42-55, área jugable hasta
  Y -29824); `DevWave_Marcadores3`/`DevTienda_Datos3` por `Tramo`. La bolsa del jefe que lleva a la tanda 4 (tramo 0)
  o a la 7 (tramo 1), cogida o a los 60 s, deja `Jefe_Espera` y arranca `Tramo_Tic` (0,5 s): sin unidades de la oleada
  en el mapa ni por salir durante 1 s (o 12 s sin ninguna en el mapa) → negro 0,35 s, `Tramo_Mover` (munición vieja
  apagada, bolsas fuera, Refuerzo cortado, tienda al tramo nuevo, héroes y respawn, cámara, visión, puntos de oleada
  rehechos) y fundido de entrada; allí `Fase_Siguiente` y, si se cogió, el Refuerzo.
- Pozo (`scripts/efectos_v25s.py`, `scripts/objetos_v25s.py`): `nPzS` copia de `nfoh` (textura de paso 12x12, Avul,
  Aloc, sin el aura), `war3mapImported\PozoSol.mdx` (VP con Spell en bucle y morado fijo), escala 0,8, en
  (7428, -22717). Spell mientras dura VP; al acabar la última tanda Stand (agua azul, partículas doradas) con destello
  y la victoria a los 6 s.
- Diálogo `scripts/dialogo_v25s/guion_v25s.py` (56 mensajes; el de VP sobre el borrador aprobado, con los tramos,
  el pozo morado y sin las torres) y las voces de la unidad en 6 de sus páginas.
- `v25s-prueba`: entra directamente en VP; registro `lat\v25s-1.txt` con la espera y el cambio de tramo y el pozo.
- Validated (26/11): `hacer-v25s.sh` con pJASS correcto en las tres variantes, terreno de dos pasadas idéntico y
  igual al revisado (`vleon2`), reextracción por cmp y `mpq verify`. v25s `6e128f7e…`, v25s-intro-original
  `69a86d4d…`, v25s-prueba `3509bd78…`; copiados a WOE `Maps/Test`.
- Partida de Leon con v25s-prueba (26/11, `lat\v25s-1.txt`): tramo 0 → 1 a 264 s y tramo 2 correctos, tandas
  hasta la 8. Fallo: tras cambiar de tramo el HUD sale en una franja en medio de la pantalla (captura tanda 8).
  Causa: `Camera__ControllerHeight` sólo se calibraba al abrir la conversación del escenario; `Tramo_Mover` lleva
  `Camera_DummyUnit` a un suelo de otra altura.
- **v25t** (`scripts/v25t.py`, `hacer-v25t.sh`): recalibra a 0,12 y 0,24 s del cambio, en negro. Además (Leon,
  26/11: "las mejoras tomadas del golem ahora saldran en fila a la derecha, en vertical") el panel del premio
  (Refuerzo y premio del jefe) pasa a 4 filas en columna a la derecha: centro X 1690, filas Y 290/440/590/740,
  cuadro DS1V 380 × 140, icono a la izquierda, entra y sale por la derecha. Sólo cambia el j; pJASS correcto,
  reextracción y `mpq verify`. v25t `8fbe8e80…`, intro-original `e8bed142…`, prueba `4e3bfeeb…`
  (`lat\v25t-1.txt`). Sin jugar.
- Sin comprobar en el juego: que el pozo quede en bucle con `SetUnitAnimationByIndex` (hay refuerzo cada 3,7 s), que
  la textura de paso del edificio con Aloc bloquee, el fundido y la cámara del cambio de tramo.
- **v25u** (`scripts/v25u.py`, `hacer-v25u.sh`), tras la captura de Leon con v25t-prueba ("necesitan un ajuste y
  tienen mas espacio arriba"; "agrega su icono a la habilidad que esta aplicando como al arma"): título en Y 128,
  filas a Y 228/396/564/732 (cada 168), cuadros 400 × 148 en X 1680, icono dentro del marco y segundo icono arriba
  a la derecha: categoría del arma (`Cat_Tex`) o técnica de la carta 153/154 (`Pan_Tex(e)`). Sólo el j; pJASS,
  reextracción y `mpq verify`. v25u `5f118589…`, intro-original `1e2e1ec8…`, prueba `2088c77d…`
  (`lat\v25u-1.txt`). Sin jugar.
- Captura de Leon con v25u-prueba: espacio correcto, pero el segundo icono sólo se veía en la fila de abajo (orden
  de lo translúcido por distancia real al ojo, como en v22m). **v25v** (`scripts/v25v.py`): segundo icono a rango
  370 con tamaño ×370/400 (≈ 450 frente a ≈ 480 del fondo en la fila 0). v25v `33f81c9d…`, intro-original
  `191a9e46…`, prueba `87c879be…` (`lat\v25v-1.txt`). Sin jugar.
- Leon: las mejoras de técnica salían para Lanza ancestral, que Cairne ya no usa. **v25w** (`scripts/v25w.py`):
  `Rush_TecCartas` deja fuera 64 Rugido y 66 Garra (Tauren, sin botón), 75 Lanza ancestral (Cairne, sin botón),
  69 Disparo encantado y 77 Réplica (activas, pero sin factor de técnica). Quedan Tauren 63/65/67/68 y Cairne
  70/71/72/73/74/76. v25w `950cbda3…`, intro-original `c29f3609…`, prueba `1498e1ef…` (`lat\v25w-1.txt`). Sin jugar.

## v25x (27/11/2026), sobre v25w — Validated

Leon, tras la partida de v25w-prueba: quitar el Refuerzo de la bolsa del último jefe; "otro dialogo de los personajes,
debe ser muy referido a la infeccion ... lore de slendytubbies Devil Among Us ... la infeccion es Evo"; "los refuerzos
que son arrojados, se detendran y chocan con algo como arbol o precipicios, y lanzara ahora un maximo de 1500".

- Bolsa del jefe: Refuerzo sólo si `Jefe_Pend > 0` (en los tres escenarios no hay Refuerzo tras el último jefe).
- Lanzamientos (`DevWave_Destino`, `Lanz_Paso`): rumbo al azar a 700-1500 en recta, comprobada cada 32 con
  caminabilidad y sonda de objeto (precipicios, árboles, bloqueadores, borde); para en el último punto libre. Hasta 5
  rumbos mientras el recorrido sea < 200, se queda el más largo. Al chocar, frenada cuadrática y polvo
  (ImpaleTargetDust). Antes: sólo caminos libres de 550-950.
- Diálogos (`scripts/dialogo_v25x/guion_v25x.py`): los cuatro de llegada reescritos con Evo y EVO (14 cada uno) y un
  epílogo de 14 (páginas 56-69) al cerrarse el cuadro de resultados de la última tanda del escenario final; luego la
  victoria (respaldo a 90 s si el cuadro no cerrara). Voces en 56, 59, 62, 64 y 69. Lore en
  `WDev/skills/claude/mapa-dev-mission/references/lore-infeccion-evo.md`.
- Prueba: `lat\v25x-1.txt` con los 60 primeros lanzamientos (`lanza D choque 0/1 rumbos N`), `epilogo` y
  `epilogo fin, victoria`.
- pJASS correcto en las tres; reextracción y bytes-diff sólo war3map.j; dos construcciones iguales.
  v25x `e2717a81…`, intro-original `cf8e004d…`, prueba `3d1a03f5…`.
- Sin jugar: el choque con árboles y precipicios y el epílogo.

## v25y (27/11/2026), sobre v25x — Validated

Leon (captura de v25x-prueba, VP tramo izquierdo): enemigo y bolsa del jefe encerrados junto al agua; "derrotar al
jefe ya no renovara las armas, el jugador tendra que usar las cajas".

- Registro v25x-1: bolsa del 2.º jefe en (-384, -21312) sin coger y golem del Refuerzo en (-384, -21120): punto de
  oleada 9 y tienda 2 del tramo 0 sobre roca sin paso.
- `scripts/revisar_puntos_v25y.py` (wpm + puntos del j por escenario y tramo). Movidos a la casilla más cercana de la
  zona principal con 128 de holgura: Swamped oleada 54 (2048,2240→2160,2320), 61 (4416,1664→4336,1552),
  14 (-1600,4160→-1360,4272), 98 (1984,-2240→1840,-2096); VP tramo 0 oleada 9 (-384,-21312→-144,-21104) y tienda 2
  (-384,-21120→-240,-21008); VP tramo 1 oleada 8 (5632,-22848→5680,-23120). Ciudadela y Gold Port sin fallos.
- DevJefe_Muere sin ArmC_Municion; siguen las cajas verdes.
- pJASS correcto; sólo war3map.j cambia. v25y `93917cc3…`, intro-original `dd85f676…`, prueba `de9fb40c…`. Sin jugar.

## v25z (27/11/2026): decoración sin luz de la Ciudadela en adelante

Leon: revisar que ninguna decoración de la ciudad en adelante tenga iluminación que choque con la nuestra (en el mapa 1
ya se quitó en v14ze).

- Revisión: los 241 modelos de `war3map.doo` de v25y (doodads y destructibles), extraídos del mapa o de los MPQ, con
  el chunk `LITE`. Sólo cuatro del juego tienen luz y no estaban reemplazados: LanternPost de Cityscape (`YOlp`, faro:
  Ciudadela 4, Gold Port 31), muro con farol `YSll` (2 + 2), CrystalShield `XOcs` (Ciudadela 1) y Lightningbolt `YOlb`
  (Ciudadela 1). VP no tiene ninguno propio; sus antorchas `LOtz` y faroles `LOlp` ya iban sin luz desde v14ze.
- `scripts/doodads_v25z.cjs`: misma ruta del juego, sin luz; el faro además sin halo aditivo ni Unshaded (como
  LanternPost0/1). Originales en `fuentes/doodads-juego/orig-v25z/`; muestra en `scripts/visor_doodads_v25z.cjs`.
- Quedan con brillo aditivo pero sin luz (no iluminan a otros): MagicRunes, MineCart, FireRockSmall, Pier.
- Hashes: v25z `a45e4a7e…`, intro-original `56be9194…`, prueba `06d87a2e…`. Validated; sin jugar.
