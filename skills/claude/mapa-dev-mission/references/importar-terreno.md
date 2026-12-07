# Importar el terreno de otro mapa a Dev Mission

Método usado con la ciudad (v22x), Gold Port (v23i), Village Protectors (v25r-v25s) y Toy Soldiers (v26a-v26e).
Objetivo Warcraft III Classic 1.27b. Las cifras son las de v26e; comprobarlas en el mapa vigente antes de usarlas.

Carpeta: `Proyect/work/titulo-devmission-20261026/` (`$M`). Scripts de referencia en `$M/scripts/`:
`ciudad_pegar.py`, `goldport_pegar.py`, `vp_pegar_sur.py`, `vp_leon_v25s.py`, `toys_pegar.py`, `puntos_toys_v26a.py`,
`toys_cliffs_v26c.py`, `tiles_v26e.py`, `v26a.py` (escenarios), `hacer-v26a.sh` (construcción completa). Su cabecera
explica cada decisión: leerla antes de copiar el método.

## Reglas que no se negocian

- El mapa original nunca se toca: copiar sus miembros (`war3map.w3e`, `wpm`, `shd`, `doo`, `w3d`, `w3b`, imports) a
  `$M/puntos/<nombre>-terreno/` con `SHA256SUMS` y comprobarlos en cada construcción.
- No se reescribe una versión entregada; la nueva parte de la anterior y comprueba su hash y su `war3map.j`.
- Un solo escritor por mapa. El editor sólo aporta posiciones o la malla que Leon guarde; guardar en el editor rompe
  el script, así que su guardado nunca es la base.
- El mapa entero debe quedar dentro de ±32768 (con el borde en 33792 el editor se cierra en "Loading Vertices").
  Ampliar hacia donde quede margen (VP creció al sur; v32s creció 96 columnas al oeste: origen actual -27648, -31744,
  malla 449 × 449 vértices; queda margen al oeste hasta -32768, unas 40 columnas).

## 1. Elegir el recorte y el sitio

1. Leer la malla del original (cabecera del w3e: tiles, cliffs, ancho, alto, origen) y decidir el recorte en
   vértices: sólo lo jugable, sin selección de héroe ni zonas de decoración.
2. Buscar un hueco libre en la malla grande. Si no lo hay, ampliar la malla añadiendo filas o columnas (desplazar el
   origen si se crece al oeste o al sur) y correr con ella todo lo guardado por casilla (ver abajo).
3. El desplazamiento debe ser múltiplo de 128 en X e Y: `DX = ox + OX·128 − (ox_orig + CX0·128)`. Comprobarlo con
   `assert`. Todo lo del original (doodads, puntos) se mueve con ese DX, DY.

## 2. Malla (w3e): alturas, capas, agua, tiles y cliffs

Cada vértice ocupa 7 bytes: altura (2), agua y bordes (2), byte 4 = banderas (nibble alto) | tile (nibble bajo),
byte 5 = variación, byte 6 = tipo de cliff (nibble alto) | capa (nibble bajo).

- Alturas, agua y capas se copian tal cual dentro del recorte.
- **Tiles: máximo 16 en el w3e.** El índice es de 4 bits y el juego no admite más ni siquiera por script:
  `SetTerrainType` con un tile fuera de la lista pinta suelo rojo y `GetTerrainType` no lo devuelve (v26d, memoria
  `setterraintype-limite-16`). Si la lista está llena:
  - contar el uso de cada tile por zona (`Counter` por región) y fusionar los poco usados con otro parecido
    (v26e: Ydrt y Ydtr → Zdrt, Yblm → Ysqd);
  - meter los del terreno nuevo en los huecos, en las mismas posiciones, respetando su orden relativo del original
    (el índice decide qué tile se dibuja encima en los bordes);
  - para los que no quepan, un sustituto parecido (`Terrain.slk`: carpeta, nombre, edificable). Avisar a Leon de lo
    que cambia en otras zonas.
- **Cliffs: máximo 2 tipos** (índices 0 y 1). En `CliffTypes.slk` mirar `cliffModelDir` del tipo destino:
  `Cliffs` son las piezas deformes (naturales) y `CityCliffs` las rectas de ciudad. En Dev Mission el 0 es CZdi
  (`Cliffs`) y el 1 CZlb (`CityCliffs`). Un terreno natural va al 0: Toys salió con cliffs rectos en v26a por
  llevarlo al 1 y se corrigió en v26c. Los índices de cliff mayores que 1 del original (trampas de protección, VP traía
  393 con 15) se cambian por el más común de sus vecinos.
- Rampas y doodads especiales de cliff (`YCr*`, `YCg*`) se guardan por casilla: correrlos lo mismo que la malla.

## 3. Pathing (wpm) y sombras (shd)

Se copian por casilla dentro del recorte. Fuera de la zona con paso y en el relleno, sin paso (a pie, volando y
construir). El wpm no incluye árboles: su paso lo ponen los destructibles.

## 4. Doodads (doo), w3d y w3b

- Copiar los doodads del recorte con su posición movida. Los tipos del juego se quedan como están.
- Los tipos propios del original van con códigos nuevos en w3d/w3b (Toys: D002 → Dzt2…) para no chocar con los del
  mapa; los que pisan un tipo del juego con otro modelo (la hierba LPrs de Toys) también reciben código nuevo.
- Fuera: luces, sonidos, logotipos, sombras falsas, cajas negras y lo que dependa de su script.
- **Nunca pasar un tipo propio a su tipo base del juego sin comprobar sus campos** (fallo de v32s con Overcraft,
  corregido en v32u; detalle abajo en «Tipos propios del decorado»). Antes de cambiar un tipo:
  1. listar los campos de cada tipo propio del w3d/w3b (escala dmis/dmas, bmis/bmas; giro bfxr/dfxr; textura de paso
     dptx/bptx; tintes dvr/dvg/dvb, dmm*; modelo dfil/bfil; objetivos btar) y los tipos del juego que el original
     modifica en su propia tabla (Overcraft cambiaba ZObz, DOsw, ZTnc, ZTtw…);
  2. comparar la escala de cada entrada del doo con minScale/maxScale del SLK del tipo destino (Doodads.slk,
     DestructableData.slk), y el giro con fixedRot. Si una sola entrada queda fuera del rango, o el tipo cambia
     giro, paso, tinte o modelo, conservarlo como tipo propio con código nuevo y esos campos;
  3. sólo se pasan al tipo base los que no tienen campos con efecto visible o de juego (dsmm/bsmm es sólo minimapa).
  Señal en el editor: obeliscos enteros donde había suelo, arcos enormes, muros cruzados o girados todos igual.
- Los imports que pidan esos modelos van a la lista de miembros nuevos (`imports.tsv`: ruta en el mapa y archivo).

## 5. w3i, área jugable y cámara

- Si la malla crece, actualizar el w3i (márgenes 15/10/15/10 de siempre, área jugable y cámara).
- El área jugable del script sale de `SetCameraBounds` del config de `main`, no del w3i. Desde v23f `main` termina con
  el rect del w3i; comprobar que cubre la arena nueva, porque las comprobaciones "dentro del mapa" (`Cop_Dentro` del
  Tauren, misiles, aparición cercana de oleadas) fallan sin error fuera de él. Ver la sección de cámara de la skill.
- Cámara de la arena: límites apaisados ~1,5:1 (`Esc_Cam`), centrados en la arena.

## 6. Puntos del escenario

Si Leon no los marca en el editor, generarlos (`puntos_toys_v26a.py`): centro, 8 de inicio, 20 de oleada, 4 de tienda
mirando al inicio, 10 de munición, rect de visión y cámara. Sólo en casillas con paso y lejos de destructibles. Sacar
una imagen con los puntos (`puntos-vNN.png`) para revisarlos.
Pasar siempre `scripts/revisar_puntos_v25y.py WPM J` sobre oleada, tienda y munición (en VP había puntos sobre roca
sin paso y el jefe quedó encerrado, v25x).

## 7. Conectar el escenario en el j

Patrón de `v26a.py` y `v26b.py`:
- `Esc_Datos`: `Esc_CX/CY[e]`, `Esc_SX/SY[e·8+p]`, `Esc_TiendaN/RecN[e]`, `Esc_Vis/Cam[e·4+i]`, `Esc_Nom` (con color)
  y `Esc_NomW`.
- `DevTienda_DatosN` y `DevWave_MarcadoresN` con sus despachadores (`elseif Esc_Elegido == N`).
- `Raza_DeEsc` (raza de las oleadas) y, si la raza es nueva, rangos, nombre, máscaras, barras, `UnitHitShape` y
  medidas de presentación (patrón v25r/v26a).
- `Etapa_Montar`: tope de escenarios y `Esc_Final`; precargas con `exitwhen e > último`.
- Diálogo: 14 mensajes por escenario. Un juego de datos admite 8190 prefijos y el validador 80 mensajes; si no cabe,
  segundo juego cargado encima con `Dlg_Datos` (v26a). Voces en `Dlg_VozArchivo`.
- Cada cambio con `cambia(viejo, nuevo)` que comprueba cuántas veces aparece; si el bloque ya lo cambió otra versión,
  reconstruirlo y comprobar que está tal cual antes de sustituirlo (v26b.py).

## 8. Construir y comprobar

`hacer-vNN.sh` (modelo `hacer-v26a.sh` para terreno nuevo, `hacer-v26e.sh` para sólo w3e):
1. Hashes de las bases y de los originales copiados.
2. Generar terreno, objetos y puntos dos veces y comparar.
3. j: dos pasadas iguales y pJASS.
4. `wc3ctl mpq add` de cada miembro, cabecera HM3W conservada, reextracción comparada por hash.
5. `mpq bytes-diff` con la lista exacta de miembros que deben cambiar y los nuevos; `mpq verify`.
6. Copia a WOE `Maps/Test` comprobada con cmp; lanzadores `entrar-vNN*.sh`.

Informar **Validated** y, aparte, lo que Leon debe mirar en el juego: cliffs, tiles, bordes del recorte, rampas,
puntos generados y zonas de otras arenas afectadas por fusiones de tiles.

## Caso v32o: arena marina de Dev Us Dimensional (06/12/2026)

Leon pidió traer la zona de arriba a la derecha de `Dev Us Dimensional v0.76a.w3x` (rodeada por un cuadrado de
bloqueadores de ruta) para las criaturas marinas. Scripts en `work/titulo-devmission-20261026/scripts/`:

- `dimensional_pegar.py DIR_MAPA DIR_DIM SALIDA`: recorte de casillas (146, 175)-(227, 252) del origen, desplazado
  (14464, -32256) al hueco libre del sureste (comprueba que el hueco no tenga paso ni doodads). Tiles: la loseta libre
  Bdrg pasa a Zdtr y el resto se traduce a las 16 del mapa. wpm copiado; fuera del cuadrado se cierra a pie (0x0E) y se
  conserva el agua. Doodads con id nuevo y tipos propios Ddm0/Ddm6/Ddm7 en el w3d (formato con niveles). **Fuera el
  anillo de bloqueadores `YTfc`** (si no, las oleadas no entran nadando) y la puerta LTg3 oculta (flags 0).
- `puntos_dimensional.py WPM SALIDA.json [PNG]`: puntos generados por muestreo del más lejano, deterministas.
  Oleadas en **agua profunda** (sin 0x40 y sin paso a pie) alrededor del cuadrado más unas pocas dentro; tienda en
  tierra (0x40) con holgura 192; munición con holgura 96; inicio en círculo de 208. Visión = recorte; cámara 1,5:1
  sobre el cuadrado sin pasar X 28416.
- `revisar_puntos_v25y.py` sólo mira los escenarios 0-3 y el paso a pie (además le faltan los import: ejecutarlo con un
  envoltorio que importe sys, re, struct, math). Para agua: comprobar a mano que tienda, munición, inicio y oleadas de
  dentro están en la zona a pie unida al centro y que todas las oleadas están en la zona anfibia (paso a pie o agua).
- Las oleadas nacen directamente en el marcador (CreateUnit), así que el agua profunda vale si la unidad es anfibia
  (`umvt` "amph"). Lo que usa `DevWave_PasoLibre` (refuerzos lanzados por el jefe) sólo acepta suelo caminable:
  desde el agua se quedan cortos.
- Voladoras en una arena con agua: mantener `umvt` anfibio y alzarlas con `Vol_Altura` (Amrf); con "fly" cambian las
  comprobaciones de voladoras del script.
- Construcción `hacer-v32o.sh`: lista de miembros desde la extracción de la base (como v32n) con `mpq_crear.py` y
  `mpq rebuild`, cabecera de 512 bytes de la base; bytes-diff = los 17 cambiados + 1 nuevo.

## Caso v32p: ArenaGrom Fn2.7 con cambio de bioma (06/12/2026)

Leon: "Descárgala y agrégala a nuestro mapa, sus tiles ya irían con los que tenemos, cambiar su bioma con lo que
tenemos como con sus árboles". Original de Epic War (257398, HikonoXVIII) en `~/Descargas/ArenaGrom-Fn2.7/` (sólo
lectura, SHA256SUMS); para descargar, la URL de descarga lleva un token que caduca: pedir la página del mapa y usar el
enlace `download/?token=...` que trae, con la página como referer.
- `grom_pegar.py DIR_MAPA DIR_GROM SALIDA`: recorte = área jugable del w3i del original sin el borde vacío, pegado en
  el hueco libre del suroeste (vértice 26, 20). Comprobar el área jugable de nuestro w3i (X -12928.., Y -29568..): el
  primer intento en el vértice 22 quedaba fuera.
- Cambio de bioma sin tiles nuevos: cada tile del original a uno de los 16 que ya están (Barrens -> ruinas), cliffs
  naturales los dos al 0 (CZdi) y el nibble de cliff a 0, árboles BTtw -> ZTtw, cactus -> ZPsh.
- Tipos que el original reemplaza en su w3d por un modelo importado (ZPsh -> AnimatedGrass.mdl) quedan con el modelo
  del juego; los propios con import (D000, D003) y las verjas que abría su script se quitan.
- Luces: buscar el chunk `LITE` en cada .mdx del recorte (extraídos del MPQ del juego); en Grom ninguno lo tenía.
  Cuidado al nombrar archivos con `echo` en zsh: `\b` se vuelve retroceso (usar `tr` sobre `read -r`).
- Imagen antes/después con las texturas reales del juego (`puntos/grom-antes-despues-v32p.png`).
- v32p sólo pega el terreno (el j es el de v32o); falta decidir escenario, raza y puntos.
- v32q conecta Grom como escenario 7 reutilizando el hueco de la Selva Zandalari (datos, tienda, oleadas, Raza_DeEsc,
  diálogo del tercer juego, charlas 21-23, misión con Tambor de guerra). `puntos_grom.py` añade al wpm los árboles
  (ZTtw, 2 x 2 celdas de 64 por árbol) porque el wpm no los lleva, y limita la cámara al área jugable del w3i.
  `objetos_v32q.py` = `objetos_v32o.py` con movimiento a pie, tinte nativo (común y jefe) y altura de vuelo nativa.
  Antes de reutilizar un escenario fuera del viaje, buscar sus ramas: `Esc_Elegido == N`, `e >= N`, `Raza == R`,
  `Jefe_Cod`, `Ronda_TemaIndice` (temas que ya no están) y `Bar_Crear` (objetivo de misión).
- Élites y jefes propios por tipo (v32r, como VP): `objetos_v32r.py` con un diccionario `CAMBIOS[(raza, k)] =
  (élite, jefe)`; cada entrada es una unidad del juego (`nat`) o un modelo importado con el aspecto de una unidad
  (`imp`). Comprueba que el ataque cuerpo/distancia coincide con la máscara de `Raza_Distancia` (VP élite: la de
  `Raza_DistanciaE`). Modelos sólo con «Stand Alternate»: uani/ualp/ubpr = alternate y sólo como élite (los jefes se
  animan por nombre); `medir_mdx_v23c.stand` ya acepta esos modelos. Altura de vuelo de UnitData.slk moveHeight.
  `v32r.py` actualiza Raza_Barras, UnitHitShape, Hud_EscTipo y Vol_Altura (quitar filas que dejan de volar). Los iconos
  JefeIconoRaza que salen iguales no se meten en el mapa (bytes-diff los exige distintos). Los jefes 0 (zj10, zj30)
  no tienen barra ni círculo: no salen en las waves.
- v32s (`terrenos_v32s.py`): dos terrenos en una pasada y crecimiento al oeste. Buscar huecos con el wpm (todas las
  subcasillas sin paso) y sin doodads a 2 casillas; si no cabe, crecer y correr columnas en w3e/wpm y la X de los
  doodads especiales (offset 8 de cada entrada de 16 bytes). El mapa no tiene war3map.shd. Custom del original que sólo
  cambian la escala del editor -> su tipo base; árboles con modelo importado -> árbol del juego. Revisar `LITE` con
  `read -r` (sin -r, bash se come las barras de las rutas y no se lee ningún modelo).
- v32t (`terrenos_v32t.py`): cuatro arenas apiladas tras quitar las zonas rojas de Leon. Lo aprendido:
  - **Reforged a Classic**: vértice w3e de 8 bytes `<hHHBB` (tile = u & 0x3f, flags = u >> 6, cliff 15 = ninguno) a
    7 bytes `<hHBBB`; en el doo, 4 bytes de skin en el offset 36 de cada registro (igual al id): quitarlos.
  - **Girar** con `np.rot90` k=1 (casilla nueva x = y vieja, y = W-1-x vieja); vértices igual con Wc; ángulo de los
    doodads -π/2. Los cliffs fuera de la tabla de 2 se arreglan por mayoría de vecinos.
  - **Empaquetar**: máscara de ocupación (wpm con paso + doodads) y búsqueda por FFT; pegar sólo casillas a más de 3
    de lo ocupado y de las otras arenas, y comprobar que no queda paso de la base pegado a paso nuevo.
  - **Customs del original**: crear doodads nuevos sólo para los que tienen piezas en lo pegado; ids libres por
    prefijo (Dg**, De**); rutas `models\` -> `war3mapImported\BG_<nombre>.mdl`; el w3d del mapa es versión 2.
  - **Luces**: copias sin luz con `doodads_v32t.cjs`; sobrescribir un modelo del juego por su ruta afecta a todas sus
    piezas del mapa.
  - `revisar_puntos_v25y.py` tiene el origen fijo de antes de v32s y le faltan imports: usar una copia con el origen
    de la malla vigente.

## Reordenar arenas a mano (v32u, 06/12/2026)

Leon mueve las arenas en el editor sobre una copia sin decorado (doo vaciado, se conserva la cola de doodads
especiales). Al copiar y pegar, el editor altera cliffs en los bordes, pierde los doodads especiales, puede añadir
tiles/cliffs a las listas (17 y 4) y regenera el j (14 KB): de su guardado sólo vale la malla como guía.
1. Medir el desplazamiento de cada arena: casillas transitables de la arena en v32s comparadas por textura+altura+capa
   con el guardado; buscar cerca de donde Leon dice que la puso. Las cajas no deben incluir la arena vecina (falsos
   «recortes» de Grom/VP).
2. `scripts/rehacer_ajuste_v32u.py ORIGEN GUARDADO SALIDA`: pega de ORIGEN los vértices (7 bytes) a ≤12 casillas de lo
   transitable de cada arena, el wpm y el decorado a ≤20, cada casilla para la arena más cercana; menús en su sitio;
   doodads especiales desplazados por casilla. Listas de tiles/cliffs de ORIGEN.
3. Armar sobre el mapa de ORIGEN (no sobre el guardado, que perdió imports y script) cambiando w3e, wpm, doo, w3i,
   shd, minimapa y mmp.
4. Después mover puntos (nPto/nPtA/nPtB), Esc_Cam y demás coordenadas del j con el mismo desplazamiento.

### Tipos propios del decorado (v32u, 06/12/2026)

No pasar los doodads/destructibles propios de otro mapa a su tipo base sin mirar sus campos. Overcraft 2.1 tenía
dmis 0,01 / dmas 10 y bfxr -1: con el tipo base, el juego y el editor limitan la escala al rango del SLK y fijan el giro,
y el decorado se ve otro (obeliscos aplastados que vuelven a ser obeliscos, arcos grandes, muros girados). Comparar
la escala de cada entrada del doo con minScale/maxScale del SLK; si hay entradas fuera, crear tipos propios con los
campos del original (nombres literales, sin TRIGSTR). Método: `scripts/overcraft_propios_v32u.py`.

Herramienta general (v32u): `scripts/escala_tipos_v32u.py DIR SLK SALIDA PREF_D PREF_B cajas…` revisa las piezas de
las cajas dadas contra el rango efectivo de su tipo y corrige (rango en los propios; tipo propio nuevo para las piezas
de tipos del juego fuera de rango). Pasarla en cada terreno nuevo. ESD (v32t) tenía 2.316 árboles a escala 2 y
Battlegrounds tipos con escala 2 a 5. Al pegar de una malla a otra con distinto origen, el desplazamiento del mundo es
`origen_destino − origen_fuente + 128·dcasillas` (v32u lo tuvo al revés: 64 casillas corrido); comprobar con un aserto
que cada doodad cae en la casilla esperada.

Terrenos generados por script (Torre AAA): si el doo casi no tiene piezas y el j crea unidades de decorado, el w3e es
sólo suelo; las salas, muros y puertas no se pueden copiar como terreno.

Suelo pintado por script (Torre AAA, ajustar6): `scripts/aaa_terreno_script.py J DIR` decodifica las cadenas de
TerrainIO (base 75 con `PHMap_chars`, fichas separadas por `|`, `+N` = repetir, cabecera `ancho,alto`; alturas en 2
caracteres + MINIMUM_Z) a JSON y PNG; `scripts/agregar_aaa_v32u.py` las pega 1:1 con tabla de tiles a los 16 del mapa.
El hueco libre del oeste es agua profunda (capa 0, bandera 0x40): lo pegado se pone en capa 2 y sin agua; el wpm de
ahí está sin paso y hay que ponerlo transitable. `agregar_bg_esd_v32u.py ... ESD` pega sólo ESD. Lista del generador
de AAA en Proyect/docs/planes/aaa-generador-v32u.md.

Panda Wars y Sanctuary Streets (ajustar7, `scripts/agregar_pw_ss_v32u.py`): pegado con giro de 90° (vértices
`sub.transpose(1,0,2)[:, ::-1]`, celdas `cel.T[:, ::-1]`, doodads `(lx, ly) → (128·(alto−1) − ly, lx)` y ángulo
+π/2). Además de los tipos propios de la fuente, revisar los tipos del juego que **nuestro** mapa ya cambia (p. ej.
LWw0 teñido): si la fuente los usa sin cambios, darles un tipo propio sin campos para que no hereden el cambio.
Texturas importadas del decorado a la mitad con `blp_jpeg.quitar_mip0` (regla de v26v y BLP ≤ 512).

Decorado importado pesado (ajustar7b): `scripts/optimizar-decorado-v32u/lote.sh` (una línea por modelo con ratio por
geoset y tolerancia de rotación). Reglas que salieron al compararlo en render: no reducir tarjetas de hojas (se
deforman); troncos, rocas y hierbas tipo loto aguantan 40-50 %; columnas con fustes redondos se ven cuadradas al 60 %;
separar vértices por normal o se pierden las aristas duras; mirar si hay geosets duplicados con UV rotas. Las animaciones
de balanceo muestreadas a 30 fps se simplifican a lineal con 0,002 rad (−85 % de claves). Hacer siempre dos pasadas y
leer el resultado con mdx-m3-viewer.

Cuando Leon acomoda terrenos en un mapa **sin decorado** (ajustar8): no se rehace a mano; `scripts/ajustar8_v32u.py`
toma su w3e/wpm/especiales y mueve los doodads del mapa con decorado según la traslación de cada pieza. La traslación
se busca comparando altura+tile+capa por pieza (cuidado: piezas repetidas, como copias, dan falsos positivos; las
piezas a las que Leon cambió altura se hallan sólo por tiles). Revisar que el editor no haya añadido un tile 17 a la
lista (Zbkl en ajustar8) y quitarlo si nadie lo usa. Mosaico en espejo para agrandar un terreno pequeño: original,
volteado X, volteado Y y 180° hacen que todas las costuras repitan la misma fila/columna (casan exacto); ángulo de
doodads π−a al voltear X, −a al voltear Y.

### Volver al decorado original después de pegarlo con tipos base (v32u, Altar)

Si al importar se cambió un tipo propio por uno base (Altar v32s: árboles NewOak/NewBirch → ATtr) y Leon luego quiere
el original, no hace falta volver a pegar: buscar en su guardado los registros del tipo base cuya posición coincide
con el original más la traslación más votada (diferencias redondeadas entre cada pieza original y cada candidata),
cambiarles el id por un tipo propio nuevo (copiado del w3b/w3d original, variación 0 si el original tiene una) y
añadir los modelos y texturas con su ruta original al MPQ **y** al war3map.imp (bandera 13), o el editor los quita al
guardar. En bash, leer las rutas con `read -r`: sin -r se pierde la barra invertida de `war3mapImported\`.
Ver scripts/viaje_b_v32u.py.

### Puntos en arenas cuyo decorado pone el script (Torre AAA)

La malla de paso no sirve: el w3e está entero transitable porque los muros los crea el script. Los puntos se ponen
con una máscara que quita lo que ocupará el decorado según la lista del generador (sala central, borde, muros, salas,
granjas, pozos, anillos de árboles) y se revisan otra vez cuando el decorado ya esté recreado.

## Caso v32u: integrar el mapa reordenado por Leon (06/12/2026)

Cuando Leon mueve arenas en el editor y guarda (Viaje-Puntos), el mapa del editor **no** es la base: se toman piezas.
Scripts: `terreno_v32u.py`, `objetos_textos_v32u.py`, `puntos_v32u.py`, `v32u.py`, `revisar_puntos_v32u.py`,
`hacer-v32u.sh`.

- **w3e:** el editor puede dejar 17 tiles o 3 cliffs en la lista aunque ningún vértice los use (v32u: Zbkl, CAdi).
  Contar el uso por vértice (tile = byte 4 & 15; cliff = byte 6 >> 4) y quitar los sobrantes del final. Si alguno
  se usa, hay que repintarlo antes.
- **w3i:** el de la versión anterior con sólo los 56 bytes de cámara, márgenes y tamaño jugable del guardado (tras las
  4 cadenas de nombre, autor, descripción y jugadores recomendados).
- **w3b/w3d:** el editor pasa todos los nombres a `TRIGSTR_n`. Si se mantiene el wts de la versión anterior, cambiar
  cada `TRIGSTR_n` por su texto del wts del guardado (961 en v32u). Comprobar que los tipos anteriores siguen iguales
  y que cada tipo del doo está definido (w3d, w3b o los SLK del juego).
- **imp:** el de la versión anterior menos lo que ya no usa ninguna arena, más los importados nuevos del guardado
  (comprobar que existen los archivos).
- **Puntos:** quedarse sólo con los del componente transitable principal de cada zona. Si las cajas de dos zonas se
  solapan, los marcadores de la vecina salen como «descartados»: contar los no usados contra **todos** los escenarios
  antes de informarlos (v32u: 24 «descartados» de la Costa eran del Altar). Revisar también las arenas viejas: el
  guardado puede traer marcadores nuevos (Grom) que el script no lee.
- **Coordenadas viejas:** al desplazar arenas, los rects de visión y cámara (también los de los tramos) y los puntos
  del borde pueden salirse de los límites nuevos. Encajarlos dentro y pasar el revisor por **todos** los escenarios,
  incluidas las funciones de datos nuevas.
- **Antes de añadir escenarios:** comprobar las razas (`'ze00' + Raza*256` debe existir en el w3u; en v32u sólo hay
  0-8) y los archivos que pide el script. Desde v32n faltaban los temas 11-17.
  Razas nuevas y variantes: [razas-y-variantes.md](razas-y-variantes.md) (v32v, ids con letra desde la 10).
- **Codificación del j:** se lee y escribe en latin-1, pero los textos visibles son UTF-8. El texto nuevo pasa por
  `t.encode('utf-8').decode('latin-1')`.

## Borde del mundo y la interfaz (v33e, 07/12/2026)

La interfaz por script (cuadros, tarjetas) son unidades colocadas desde el ojo de la cámara, ~1597 al sur del héroe.
Si una arena se puede caminar a menos de ~1600 del borde sur del mundo (`GetWorldBounds`), las piezas salen del mapa:
primero desaparecen los cuadros y luego el juego se cierra (Ciudadela, v33c). Desde v33e `UI_PonerYa` y `UI_Tick`
limitan X/Y al mundo − 64; en un terreno nuevo, dejar además ~1600 de margen al sur o aceptar la interfaz desplazada.
Corrección v33f: v33e no bastaba; la pieza más al sur es la unidad soporte de los textos (1583 bajo el héroe). Margen
calculado: ≥ 1600 al sur de lo caminable (mejor 13 casillas, 1664), ~320 al este/oeste, nada al norte. v33f limita
también `s__UIText_update`, `s__Camera_win2World` y `UserInterface_GetTerrainZ`.

## Subir todo el mapa (v33i, 07/12/2026)

Cuando falta margen en un borde que no puede crecer (±32768), se traslada el contenido. `scripts/desplazar_v33i.py
BASE W3E_LEON W3I_LEON SALIDA DY [--recortar]` mueve w3e (filas de la malla nueva; repetir la fila 0 abajo y dejar las
marcas de borde 0x4000 en su posición absoluta), wpm (rejilla nueva rellena con 0x0A), doo (Y + DY; especiales en
casillas), war3mapUnits.doo (algunos `sloc` traen un entero menos: probar los dos formatos), w3r y w3i. En el j hay
que subir todas las Y literales: tablas de puntos, rectángulos de 4 (índices 1 y 3), menús, rects de visión,
constantes, precargas, límites de main, `DefineStartLocation` y `bj_mapInitialPlayableArea` (absoluta). Ver
`scripts/v33i.py`. Comprobar que cada punto conserva su paso en el wpm nuevo.

## Texturas de modelos tomados de mapas protegidos (v33j, 07/12/2026)

No adivinar el bloque de la textura por tamaño. Pasar `wc3ctl deprotect MAPA --json` (sólo lectura): da el nombre de
cada bloque recuperado (p. ej. «Fetish.blp» = bloque 56 de pattack). En v32v se tomó el bloque 92 y el Negro Cabeza
salió con la textura deformada.

## Comunes y élites del modelo del jefe (v33k, 07/12/2026)

Leon pide que cada jefe tenga comunes y élites con su modelo, que salgan desde su wave. Al crear una raza o cambiar un
jefe (`Jefe_Cod`), comparar el modelo de 'zj' r k con el de 'zc'/'zv' y 'ze'/'zw'. Si no coincide, añadir la raza a
`objetos_v33k.py`/`v33k.py`, que generan 'zb' y 'zx', sus máscaras (Raza_JefeC/E/D) y sus tablas (HUD, barras, golpe).


## Ajustes por escenario de v33n (07/12/2026)

- **Puertas del mapa original.** Algunas, como las de Overcraft, el script original las abre con `ModifyGateBJ`. Al
  traer el terreno, ese script no viene. Para abrirlas, `Ovc_Puertas` recorre el rect del escenario y aplica
  `KillDestructable` + `"death alternate"` a sus tipos (`Bo04`/`Bo05`/`Bo07`/`Bo08`). Comprobar en el doo que todas
  caen dentro del rect.
- **Objetos que caen en agua profunda.** Si el punto no es transitable, crear un objeto (`ches`) allí y leer su
  posición: el motor lo deja en el punto transitable más cercano. Así lo hace `Bolsa_Soltar` en la Costa.
- **Unidad que se defiende por tramos.** Ejemplo: el Pozo del Sol de VP.
  - En el w3u queda sólo `Avul`, sin Aloc, para que se pueda atacar.
  - Al llegar a su tramo: `SetUnitOwner` a un jugador, quitar `Avul`, `WaveAIRegisterTarget` y daño fijo por golpe,
    como `Pro_Golpe`.
  - Al terminar el escenario se deshace todo.
- **Decorado por tramos (Torre).** Usar destructibles con paso, no unidades: el héroe no choca con unidades. Ver
  `Proyect/docs/planes/aaa-generador-v32u.md`.
