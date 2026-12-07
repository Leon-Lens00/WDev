# Torre AAA v1.9fL: qué genera su script (lista para recrearlo en Dev Mission)

06/12/2026. Fuente: `/home/snz/Documentos/Torre - AAA!v1.9fL.w3x` (sólo lectura), `war3map.j` extraído (5,6 MB,
YDWE/vJASS compilado). Lectura estática: **Validated** sólo como lectura del código; nada jugado.

## Cómo se arma un escenario en AAA

1. Votación (`TowerVoting`): gana 1 Pueblo, 2 Bosque de Otoño o 3 Santuario. `ScenarioBuilder_ApplyScenario(winner,
   ActiveScenarioRect, OriginalScenarioRect)`. El rect original es `RectEditorManager[1]` (cuadro vacío de 76×76
   casillas en el w3e, p. ej. Spawn_y_Vision1 −9984..−256); el activo es un subrect **al azar** del original
   (`CreateRandomSubRect`). Hay dos cuadros y se alternan entre etapas.
2. Secuencia por relojes (`s__Sequence_onLoop`, título "Generando Mundo..."): estado 0 borra decorado
   (`DecGen_ClearDecorations`), 1 pinta todo de negro (`cOc1` Abyss, sin paso), 2 pinta el suelo del escenario y fija
   sus objetos, 3..14 crea el decorado por tandas (`DELAY_DECOR_1..13`), al final `TrgOnScenarioBuildComplete`.
3. Suelo (estado 2): `TowerStageVarTerrain_SetVarTerrain<Escenario>` deja en `TerrainIO_TerrainCodeT/H` una cuadrícula
   comprimida (dos variantes por `GetRandomInt(0,1)`; aquí se leyó la primera). `TerrainIO_LoadTexturesOnlyFromGlobalsToRect`
   la **estira al subrect**: paso = ancho del rect / (celdas − 1), `SetTerrainType` en el centro de cada celda
   (radio 2 si el paso pasa de 128) y paso transitable en todo el rect. Las alturas (Bosque, Hielo) las aplica con
   `TerrainDeformCrater` sólo si cambian más que un umbral.
4. Todo el decorado son **unidades** (`DecorGenerator_createDecorById`), no doodads. Las puertas usan `GateSystem`:
   unidad `nDX1` (Gate.mdl) más bloqueadores `nDC0` (dummy.mdl) cada 128; abrir = animación "death alternate" y
   apartar los bloqueadores.

Decodificador propio: `work/titulo-devmission-20261026/scripts/aaa_terreno_script.py WAR3MAP_J DIR` → por escenario
un JSON (tiles por fila de sur a norte con leyenda, alturas) y un PNG. Copia en `work/.../puntos/aaa-suelos/`.

## Suelos (cuadrícula del script)

| Escenario | Celdas | Tiles de AAA (más usados) | Alturas | ¿Se usa? |
|---|---|---|---|---|
| Pueblo | 56×56 | Jdtr 824, Xblm 755, Xhdg 375, Xdrt 364, Xrtl 184, Xbtl 133 | planas | sí (1) |
| Bosque de Otoño | 57×56 | cBc1 1339, Bdrh 724, Jdtr 674, Xdrt 343, cOc1 112 | −128..128 | sí (2) |
| Santuario | 56×56 | Ksqt 1150, Xwmb 898, Xsqd 685, Xrtl 146, Xbtl 114, Xblm 84 | planas | sí (3) |
| Hielo | 57×56 | cWc1 2355, Xwmb 393, Xsqd 292, cOc1 112 | 0..128 | **no**: ninguna votación lo llama |

Las cadenas traen más celdas que ancho×alto (Pueblo +395, Bosque +551, Santuario +590); el cargador sólo pinta las
primeras ancho×alto, igual que el decodificador. A Hielo le faltan 57 (se rellenan con la última).

## Decorado por escenario

Posiciones: `distPct` × semilado menor del subrect desde el centro, ángulo en grados (0 = este, 90 = norte). En el
suelo pegado 1:1 (55 casillas) el semilado es 27,5 casillas. Habitaciones: `aPct` × semilado, `sides` lados (8 =
octógono), girada `ang`; muros cada `wSpace` (110) y puertas separadas `gSpace`. Puertas por lado (arriba, abajo,
izquierda, derecha; los lados 5..8 repiten ese orden): **N > 0** = N puertas con unidad, **N < 0** = N huecos sin
puerta, **0** = muro entero. Ciclo de puertas `gInterval` s (`gOnce` una sola vez, `gSimult` todas a la vez,
`gStartOpen` empiezan abiertas). `PartialRoom` construye sólo `buildPct` del perímetro (0,75 = 3 paredes).

### Pueblo (1)

| Estado | Llamada | Pieza | Dónde |
|---|---|---|---|
| 4 | 8 × SingleDecoration | nDA3 ElvenFarm (granja élfica), cara 270 | 0,50 y 0,85 en 45/135/225/315 (±9,7 y ±16,5 casillas en diagonal) |
| 6 | RoomGroup octógono | muros nDX3 StoneWall04; puertas nDY2 StoneWall02 | centro, aPct 0,20 (5,5 casillas), girado 45; 1 puerta arriba e izquierda (y sus repeticiones); ciclo 30 s, una vez, juntas, cerradas |
| 8 | RoomGroup cuadrado | muros nDX3 | borde (aPct 1,00); 3 huecos por lado; abierta |
| 10 | RoomGroup cuadrado | muros nDX3; puertas nDX1 Gate.mdl, gSpace 550 | aPct 0,65 (17,9 casillas); 2 puertas por lado; ciclo 8 s, repetido, alternas, abiertas |
| 12 | DecorGenerator estilo 2 | 40 × nDA1 LordaeronSummerTree | hasta 0,85, sin una cruz de 4 barras de 20 % de ancho; autocompletar |
| 12 | ExtremesGroup 16 barras | nDD2 City_ColumnSingle (columnas) | borde (área 0,98) |

### Bosque de Otoño (2)

| Estado | Llamada | Pieza | Dónde |
|---|---|---|---|
| 3 | 8 × SingleDecoration | nDE3 MoonWell (pozo lunar) | 0,75 en 3/93/183/273 (≈20,6 casillas en los ejes) y 0,86 en diagonales (±16,7) |
| 4, 8, 11, 14 | ExtremesGroup 3 barras, círculo | nDE2 RockChunks3 | a 0,30 en 315/45/135/225, área 0,15 |
| 5 | RoomGroup octógono | muros nDX3; puertas nDY3 DalaranMagicalPenWall | como Pueblo estado 6 (centro, 0,20, 30 s) |
| 6, 7, 10, 12 | ExtremesGroup 12/17/12/15 barras | nDE1 SimpleTree (importado) | anillos a 0,50 / 0,60 / 0,70 / 0,78 |
| 9 | ExtremesGroup 3 barras, círculo | nDA1 LordaeronSummerTree | centro, área 0,30 |
| 13 | ExtremesGroup 18 barras | nDE2 RockChunks3 | borde 0,98 |

### Santuario (3)

| Estado | Llamada | Pieza | Dónde |
|---|---|---|---|
| 2 | DecorGenerator estilo 2 | 30 × nDA2 City_LowWall_TallEndCapWithLantern (farol) | hasta 0,40, sin cruz de 10 %; autocompletar |
| 3 | ExtremesGroup 14 barras | nDA2 | anillo 0,80 |
| 4 | 8 × SingleDecoration | nDD3 ArcaneVault (bóveda arcana) | 0,40 en los ejes (11 casillas) y 0,85 en diagonales |
| 5 | ExtremesGroup 18 barras | nDF1 Tree_CrystalsongForestX (importado) | borde 0,98 |
| 6, 8, 10, 12 | RoomGroup octógono | muros nDX3 | a 0,80 en 45/135/225/315, aPct 0,25 (6,9 casillas); 1 hueco arriba e izquierda; abiertas |
| 7, 9, 11, 13 | PartialRoomGroup (3 paredes) | muros nDX3 | a 0,65 en 90/180/270/0, aPct 0,15, girada como su ángulo; 1 hueco por lado |
| 14 | RoomGroup octógono | muros nDX3; puertas nDY2 | centro, 0,20, ciclo 30 s |

### Escenario 21 (sin uso)

`ApplyScenario21` (terreno al azar Xsqd/Xrtl/Xhdg con `TGenEx_GenerateTerrainEx`, grupos al azar de nDB1 SnowPine,
nDB2 Icecrown_Crystal0 y nDB3 Frostmourne) no lo llama la secuencia: sólo hay 1..3.

### Objetos de juego por escenario (`TowerStageVarObject_*`)

Taberna al sur (0,37–0,38, 270); 6 tipos de oro (pequeño, mediano, grande, moneda de experiencia, guardias 5 y 6) en
el centro con área 0,9/0,6; dos runas a 0,43–0,45 (Pueblo 315/135, Bosque 180/0, Santuario 45/225); pilar (Pueblo
0,55/45, Bosque 0,40/315, Santuario 0,35/225); campo en el centro (0,21); torre élfica a 0,70 este. Equivalencias
posibles en Dev Mission: zonas de munición (`nPtB`) y bolsas, no tienda.

## Modelos de las unidades de decorado

| Id | Modelo | Id | Modelo |
|---|---|---|---|
| nDA1 | Tree\LordaeronSummerTree.mdl (importado) | nDD1 | Modelo ArbolTrampilla\Tree_CrystalsongForest.mdl |
| nDA2 | Doodads\Cityscape\Structures\City_LowWall_TallEndCapWithLantern | nDD2 | Doodads\Cityscape\Structures\City_ColumnSingle |
| nDA3 | buildings\other\ElvenFarm | nDD3 | buildings\human\ArcaneVault |
| nDB1 | war3mapImported\SnowPine.mdl | nDE1 | war3mapImported\SimpleTree.mdl |
| nDB2 | Doodads\Icecrown\Rocks\Icecrown_Crystal\Icecrown_Crystal0 | nDE2 | Doodads\Terrain\RockChunks\RockChunks3 |
| nDB3 | buildings\other\Frostmourne | nDE3 | buildings\nightelf\MoonWell |
| nDC1 | war3mapImported\PalmTree.mdl | nDF1 | Arbol Brillante Delgado\Tree_CrystalsongForestX.mdl |
| nDC2 | Doodads\Ruins\Rocks\Ruins_Spires\Ruins_Spires7 | nDF2 | Doodads\Felwood\Props\FelwoodObilisk |
| nDC3 | buildings\other\PigFarm | nDF3 | buildings\undead\UndeadShipyard |
| nDX1 | Doodads\LordaeronSummer\Terrain\Gate\Gate.mdl (puerta) | nDY1 | Doodads\LordaeronSummer\Terrain\IronGate |
| nDX2 | Destructible Arbol Grande Tropical\DestructibleGenesiaTree5.mdl | nDY2 | Doodads\LordaeronSummer\Terrain\StoneWall0\StoneWall02 |
| nDX3 | Doodads\LordaeronSummer\Terrain\StoneWall0\StoneWall04 (muro) | nDY3 | Doodads\Terrain\DalaranMagicalPenWall |
| nDC0 | war3mapImported\dummy.mdl (bloqueador de puerta) | nDA0/nDB0 | TempArtB (marcadores) |

Los del juego (Doodads\…, buildings\…) se pueden poner en Dev Mission como doodads o destructibles del mismo modelo;
los importados (SnowPine, SimpleTree, PalmTree, árboles Crystalsong) habría que traerlos aparte.

## Lo pegado en ajustar6

`scripts/agregar_aaa_v32u.py` (06/12): suelos 1:1 (una celda = una casilla, sin estirar), capa 2, sin agua, paso
transitable; tiles a los 16 del mapa: Xdrt→Zdrt, Jdtr→Zdtr, Bdrh→Vdrr, Zsan→Zsan, Xbtl→Ybtl, Xrtl→Yrtl,
Xhdg→Yhdg, Xsqd/Xwmb/cGc1→Ysqd, Xblm/Ksqt→Zbks, cBc1→Vgrt, cBc2/cWc1→Zsan, cOc1→Adrt. Se juntan algunos (Santuario:
Xwmb y Xsqd; Hielo: nieve y arena): si molesta, cambiar un tile de los 16 que se use poco.

| Pieza | Casillas x | Casillas y | Centro (mundo) |
|---|---|---|---|
| Pueblo | 2..56 | 98..152 | (−23872, −15680) |
| Bosque | 62..117 | 98..152 | (−16128, −15680) |
| Santuario | 122..176 | 98..152 | (−8512, −15680) |
| Hielo | 2..57 | 160..214 | (−23808, −7744) |
| Laberinto (w3e de AAA) | 64..118 | 160..213 | (−15936, −7808) |
| Plaza del centro (w3e, con sus 25 doodads) | 124..145 | 160..193 | plaza en (−10240, −10496) |

Los 25 doodads: 12 YSlt, 5 KOdr y 8 `ara5`, que en AAA es YSll sólo con nombre propio («Farol en extremo de pared
Rosa»): se puso YSll (misma escala, giro, paso, tinte y modelo). Escalas dentro de rango (escala_tipos: 0 piezas).

## Pendiente: puertas por wave (modo viaje)

Idea de Leon (anotada en devmission-misiones-v30h.md): 2–3 puertas parten la arena en tramos; al pasar la wave 1 se
abre la puerta 1 y se activan las recargas (`nPtB`) y salidas de enemigos (`nPto`) de ese tramo; al pasar la wave 2,
el último. Piezas útiles de AAA: puerta nDX1 Gate.mdl con "death alternate" para abrir y bloqueadores cada 128
(en Dev Mission bastaría `SetTerrainPathable` o destructibles invisibles), y los muros nDX3.

## v33n: decorado del generador en Dev Mission (07/12/2026)

- **Generador.** `scripts/torre_v33n.py ZONAS.json J SALIDA_J SALIDA_JSON` reproduce las llamadas del generador
  original sobre las cajas de la Torre. Tiene métodos `sola`, `cuarto`, `extremos`, `relleno` y `torre`.
  - Pueblo: granjas, 3 cuartos con puertas, árboles y columnas.
  - Bosque: pozos lunares, rocas, barras de árboles y puerta mágica central.
  - Santuario: faroles, bóvedas, árboles y octógonos.
  - Hielo y Laberinto: sólo la torre.
- **Torre élfica grande.** `Bx0A` va en el centro de cada tramo, a escala 1,8.
- **Destructibles.** Son `Bx00`-`Bx0A` sobre `LTw0`, con paso propio: muro 4x4; granja, bóveda, pozo y torre 8x8;
  farol, columna y rocas 2x2.
- **Puertas.** Sus piezas no tienen paso; lo hacen bloqueadores `YTpc` cada 128.
- **Por qué destructibles.** El héroe (GroundCollision) sólo choca con terreno, objetos y destructibles; las unidades
  no lo frenan.
- **Ciclo de puertas.** Igual que el original: intervalo, una vez, simultáneas o intercaladas, abierta al empezar.
  `Tor_Tic` avanza cada 0,25 s.
- **Diferencias con el original.**
  - El relleno al azar es aproximado (semilla fija).
  - Se quitan las piezas cercanas a puntos de oleada/salida (radio + 64) y a tienda/munición (radio + 250).
