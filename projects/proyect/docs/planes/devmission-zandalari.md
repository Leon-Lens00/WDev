# Dev Mission · Zandalari (v26m)

27/11/2026. Leon: "ahora importaremos este mapa, yo pondre los puntos, sera de momento el ultimo de nuestro modo
rush ... desde el inicio se hablara de ir a un templo que es ese ... ese terreno al igual que del toy tendra 2 tramos
para 2 waves, nos sobran los orcos y elfos sanguinarios verdad? en las waves sumaremos dinosaurios que ya te compartire
luego los modelos".

Fuente (sólo lectura): `work/zandalari-127b/Zandalari Map Template - Classic 1.27b.w3x` y su extracción `mpq/`.
Base: v26l (`befb61f9…`, intro-original `445ab873…`, prueba `13cd9f60…`). Construcción: `scripts/hacer-v26m.sh`.

## Decisiones

- Dos escenarios en la misma malla (353 × 449, sin ensanchar), como Toys (base militar y campo de Yetix):
  - 7, **Selva Zandalari**: recorte de casillas 67..121 × 35..155 en (266, 30); raza 3, orcos.
  - 8, **Templo Zandalari**: recorte 3..69 × 77..153 en (272, 268); raza 4, elfos de sangre. `Esc_Final`.
  - Razas 3 y 4 no se usaban en ningún escenario.
- Orden: 0 1 2 3 6 4 5 **7 8** y epílogo final.
- Paleta (16 losetas): el hueco 1 (Dlav, lava) pasa a Bdrg, la loseta invisible de la plantilla. 134 vértices de lava
  junto a VP pasan a Zdrt. Equivalencias del resto a losetas ya presentes.
- No se copian las texturas de TerrainArt que sustituye la plantilla (ruinas, aldea): cambiarían el suelo de los demás
  escenarios. Sólo Barrens_DirtGrass (Bdrg).
- Luces: SpiritLodgeGurubashi sin su luz (doodads_v26m.cjs); OmniLightOrangeSmall (sólo luz) no se importa: 50 piezas
  fuera. Límite de 8 luces.
- 82 tipos de doodad propios con códigos nuevos; 173 imports (~47 MB) en un archivo de recursos mezclado.
- Lore: el templo se nombra desde Swamped; tercer juego de diálogo (`DialogueData3`): selva, templo y epílogo final
  ("apenas es el comienzo"). Detalle en `skills/claude/mapa-dev-mission/references/lore-infeccion-evo.md` (WDev).
- Puntos **provisionales** (`puntos-v26m.json`, `puntos_zandalari_v26m.py`): zona conexa mayor, discos de 3 casillas
  libres. Leon colocará los suyos en `puntos/Zandalari-Puntos.w3x` (`hacer-puntos-zandalari-v26m.sh`; sloc 0 = centro
  de la selva, sloc 1 = centro del templo; se leen con `puntos_editor_zandalari_v26m.py leer`).
- `-prueba`: entra en la selva (7) y sigue al templo (8); registro `lat/v26m-1.txt`.

## Pendiente

- ~~Puntos de Leon → v26n.~~ Hecho en v26n.
- ~~Dinosaurios en las waves~~ Hecho en v26n.
- Jugar: loseta invisible Bdrg con máscara/niebla, rendimiento con 35480 doodads, cámara y minimapa de 7 y 8.

## Resultado (27/11/2026)

Estado: **Validated** (pJASS correcto en las tres; dos pasadas iguales del terreno y del j; reextracción del j, 6
miembros de terreno/objetos y los 173 imports iguales; bytes-diff sólo con esos miembros más 173 nuevos; `mpq verify`
2059 legibles; cabecera HM3W conservada). El shd no cambia: la plantilla no tiene sombras. Nada jugado.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v26m.w3x | `970957015c00ef60c641a41e15d652c46e441cf09978de8b26403a12fc65fc29` |
| TerrainDev-Titulo-v26m-intro-original.w3x | `65cf67e9dc990687f050e56dafd13ba1534b3a5b541ae158939739244235bb53` |
| TerrainDev-Titulo-v26m-prueba.w3x | `cb962e5b537d57385cd017843448116bc891e1fd29ae0a8924fd1fbc4de2a0d1` |
| puntos/Zandalari-Puntos.w3x (sin marcadores en las zonas, a petición de Leon) | `2d2c27b0db00128ed4c46346b9ea9a94d91d0f4225e893a6610d8fa7631f8ab5` |

Tamaño ~100 MB por mapa (v26l + ~47 MB de imports Zandalari). Copiados a WOE `Maps/Test` y comprobados con cmp.
Lanzadores: `scripts/entrar-v26m.sh`, `entrar-v26m-prueba.sh`, `entrar-v26m-intro-original.sh`.

## v26n (27/11/2026): dinosaurios, puntos de Leon y cambios de economía

Leon: "orcos con dinos y sanguinarios con dino, dupla ... te dejo a recomendacion que unidades y dino seran comunes
elite o boss"; además aparición por puntos, runas de vida, refuerzo de vida y cajas verdes cada 2 tandas.
Construcción: `scripts/hacer-v26n.sh` (objetos_v26n.py, jefe_pres_v25r.py, puntos_zandalari_v26n.py, v26n.py,
dialogo_v26n/guion_v26n.py).

| Raza | Tipo | Antes | Ahora |
|---|---|---|---|
| 3 selva | 0 | Grunt (élite = jefe de la tanda 1) | Velociraptor; élite/jefe Raptor negro |
| 3 | 3 / 5 / 7 / 9 | chamán / incursor / jinete de viento / tauren | Edafosaurio / Tricerátops / Suchomimus / Tiranosaurio "Rey Tirano" |
| 3 | 1 2 4 6 8 | orcos | sin cambios |
| 4 templo | 0 / 1 / 3 | alta elfa / ingeniero / teniente | Raptor del templo / Paquicefalosaurio / Ceratosaurio |
| 4 | 7 / 9 | dragonhawk / fénix | Alosaurio / Espinosaurio (jefe final) |
| 4 | 2 4 5 6 8 | elfos de sangre | sin cambios |

- Balance de las filas igual (vida, daño, armadura, velocidad, colisión); dinos cuerpo a cuerpo, sin vuelo.
- Aparición del común: 15 % nPto más cercano al héroe (≥ 400), 85 % cualquier nPto.
- Élite: 'nbm0' runa roja +2 de vida máxima (antes munición). Refuerzo del golem: +10 de vida máxima (antes 4 cartas).
- Cajas verdes: al empezar el mapa, al cambiar de tramo y en las tandas 2, 4, 6 y 8. Hasta 100 zonas por escenario.
- Puntos de Leon (`puntos/guardado-zandalari-1408`): selva 93/12/66, templo 73/8/37. Ocho caían en el borde sin paso
  de la plantilla y se acercaron ≤ 192 (lista en el log de puntos_zandalari_v26n.py).
- Tercer diálogo: la selva habla de orcos que arrean dinosaurios y del tiranosaurio; el templo, de las bestias de los
  Zandalari y el espinosaurio del altar; el epílogo suma los dinosaurios.

Estado: **Validated** (pJASS correcto en las tres; objetos, presentación y j iguales en dos pasadas; reextracción de
j, w3u, imp, 24 imports nuevos y 40 de presentación iguales; bytes-diff sólo con esos; `mpq verify` 2083 legibles;
cabecera HM3W conservada). Nada jugado: tamaños, animaciones y golpe de los dinos sin ver en el juego.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v26n.w3x | `55bc256b9f79005fcce2a456a34877c2a35b662539af40bd4a766639bc8e8495` |
| TerrainDev-Titulo-v26n-intro-original.w3x | `e20a154f5a230644f10acb2ca0f7d2fc8d3c59671208774702bca7a15825dcd3` |
| TerrainDev-Titulo-v26n-prueba.w3x | `2d64ea99074d5bbfa1d586cbc8dbe752bef609ab9ef8a284cf81536e5465d439` |

Copiados a WOE `Maps/Test` y comprobados con cmp. Lanzadores: `scripts/entrar-v26n.sh`, `entrar-v26n-prueba.sh`,
`entrar-v26n-intro-original.sh`.

## v26o (27/11/2026): Refuerzo con mejoras y vida

Leon: "ese refuerzo de vida era un adicional, asi que seran mejoras aleatorias y refuerzo de vida permanen de +10".
El Refuerzo del golem vuelve a dar sus 4 mejoras al azar (RefP_Jug) y además +10 de vida máxima. Textos: "REFUERZO DE
MEJORAS Y VIDA", "ESC en la tienda: mejoras y +10 de vida · N s". Sólo cambia el j (`scripts/v26o.py`, `hacer-v26o.sh`).
Estado: **Validated** (pJASS en las tres, j igual en dos pasadas y reextraído, bytes-diff sólo war3map.j, verify 2083).
Nada jugado. SHA-256: v26o `d1e6c568…`, intro-original `035c5e7e…`, prueba `4c8d0079…` (registro `lat/v26o-1.txt`).

## v26p (27/11/2026): borde de la selva, músicas de los 9 mapas y prueba con jugadores

Pedido de Leon (27/11/2026):
- El borde este de la selva no dejaba pasar bajo el arco, al norte del puente. Mi recorte de v26m cerraba en X 25120
  un pasillo que la plantilla deja pasar. `selva_borde_v26p.py` copia el paso de la plantilla hasta X 25536
  (war3map.wpm: 5824 subcasillas, 4914 caminables).
- Rótulo "Modo de Juego: Viaje-Rush Mode" bajo el título de la selección de héroe.
- Al terminar la selección, celdas, marcos, iconos, retrato y brillos se quitan antes del fundido.
- Temas Rush según la posición del mapa en el viaje: mapa 1 temas 11/12 (After The Fire, Vital Burner); mapas 2-6 los
  1-10 de antes; mapa 7 13/14 (Survive, Evolution); mapa 8 15/16 (Super Survivor instrumental, Super Survivor); mapa 9
  sólo 17 (Challengers) las 10 tandas. Mismo tono, volumen y bucle que los demás. Pistas a −8,7 LUFS
  (`musica_v26p.py`, `musica-v26p/nivelada`); originales copiados en `musica-v26p/origen`.
- Heat Capacity (DialogoTema.mp3) en el diálogo de llegada a cada mapa, salvo el epílogo. Se para al terminar; READY
  pone el tema de la oleada.
- "Tus mejoras (4/4)" omite las del héroe en nivel 7, las armas T7 y las técnicas en nivel o tier 7. Si no queda
  ninguna, muestra "Todas tus mejoras están al máximo."
- 35 vidas sólo en `v26p-jugadores`.

Estado: **Validated**. Comprobado:
- pJASS correcto en las cinco variantes.
- j y wpm iguales en dos pasadas; pistas iguales en dos pasadas.
- Reextracción del j, el wpm y las 8 mp3 iguales.
- bytes-diff: sólo cambian j y wpm, más las 8 mp3 nuevas.
- `mpq verify` 2091 legibles; cabecera conservada.

Nada jugado.

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v26p.w3x | `c8d5b14ae3e3e3a533d380f92708bb46652c2cd189c9ecfece51e157c81ca8f5` |
| TerrainDev-Titulo-v26p-intro-original.w3x | `a0a87dcb735386c221396a889c0317fbda3975ccb502113347ed076cb79b1df8` |
| TerrainDev-Titulo-v26p-prueba.w3x (selva directa, `lat/v26p-1.txt`) | `b3a79f5577a0dc1c4fe414e4a936c3d80d4961fbd6197f1b456601fd7396c3ce` |
| TerrainDev-Titulo-v26p-lan.w3x (selva directa, `lat/v26p-lan-j<id>.txt`) | `3bb343eeff7b4a0079854c2cd9596f296ea852652bdfdfd801e50610c65330ff` |
| TerrainDev-Titulo-v26p-jugadores.w3x (completo, sin registros, 35 vidas) | `546a114066b7bc9d7076ef193136789913ff5094e68e9cc71a53386476b8a193` |

Lanzadores: `scripts/entrar-v26p.sh`, `entrar-v26p-prueba.sh`, `entrar-v26p-intro-original.sh`,
`entrar-v26p-jugadores.sh` y `lan-v26p.sh`, que usa ydhost y `v26p-lan/map.cfg`.

## v26q (27/11/2026): panel de diálogo visible para todos

Leon: el cuadro de diálogo sólo lo veía el jugador rojo, y un jugador cerca de él veía el panel del rojo. Sólo el
rojo pasa la conversación con ESC.

Causa: el panel (unidades y texttags en el mundo) se proyecta con la cámara del primer jugador. Cada cámara seguía a
su propio héroe.

Cambio: mientras dura un diálogo (llegada o epílogo), todas las cámaras siguen al héroe del primer jugador con la
misma orientación. Al cerrarse, cada una vuelve a su héroe. ESC ya era sólo del primer jugador desde v24l. Sólo cambia
el j (`scripts/v26q.py`, `hacer-v26q.sh`).

Estado: **Validated**. Comprobado: pJASS en las cinco variantes, el j igual en dos pasadas y al reextraerlo, bytes-diff
sólo en war3map.j, verify 2091. No está probado en LAN ni con varios jugadores.

| Mapa | SHA-256 |
|---|---|
| v26q | `9a419095…` |
| v26q-intro-original | `6bdc738a…` |
| v26q-prueba | `d74ddcdc…` |
| v26q-lan | `effa1b1e…` |
| v26q-jugadores (35 vidas, sin registros) | `f0a927a2…` |

## v26r (27/11/2026): calibración al abrir el diálogo

Leon jugó v26q con dos clientes. Centrar las cámaras en el rojo está bien. Al entrar al mapa el panel salía
descuadrado, y `-calibrar` en ambos lo arregló.

Causa: Montar calibra a los 0,10 s. Desde v26q, en ese momento las cámaras de los demás aún van hacia el héroe del
rojo, así que la altura medida sale mal.

Cambio: Dlg_Abrir repite la calibración de todos (ConversationUI___CalibrateCamera, la misma medida que -calibrar) a
los 0,05 s y a los 0,50 s de abrir el panel. Sólo cambia el j (`scripts/v26r.py`, `hacer-v26r.sh`).

Estado: **Validated**. Comprobado: pJASS en las cinco variantes, el j igual en dos pasadas y al reextraerlo, bytes-diff
sólo en war3map.j, verify 2091. v26q: Tested in multiplayer (LAN de Leon) con el panel descuadrado al entrar.
v26r: sin jugar.

| Mapa | SHA-256 |
|---|---|
| v26r | `deab6a73…` |
| v26r-intro-original | `d420a440…` |
| v26r-prueba | `f2a4440e…` |
| v26r-lan | `84e4e681…` |
| v26r-jugadores (35 vidas, sin registros) | `663cde0a…` |

## v26s (27/11/2026): memoria de la música, presentación del jefe y registro del jefe

Leon jugó v26r-jugadores (protegida) con 4 jugadores, todos con Cairne. Problemas:

- Cierre por falta de memoria (CAnimObjStatus) en el mapa 3, tras el Caballero.
- La barra del Atracador mur'gul (tanda 2, mapa 1) se llenó y se fue sin bajar. El HUD nunca pasó a "Batería 100%",
  así que el jefe no salió o murió en menos de 0,2 s.
- Tirón en la presentación.

Con 1 jugador iba bien. Evidencia e hipótesis en
`informes/errores/2026-11-27-231920-devmission-v26r-memoria-jefe.md`.

Cambios (`scripts/v26s.py`, `hacer-v26s.sh`; sólo el j):

1. **Música.** Cada tema se crea al sonar (`Ronda_TemaCrear`) y se destruye al pararse. Antes, los 17 temas y Heat
   Capacity se creaban al inicio y quedaban cargados toda la partida. Los Preload de los mp3 se quedan.
2. **Presentación.** Las 36 piezas fijas por jugador se crean una vez: al abrir cada diálogo de llegada o, si falta
   alguna, en la primera presentación. Entre presentaciones quedan ocultas. Cada vez sólo se crean el nombre y el
   modelo del jefe: con 4 jugadores, 8 unidades en lugar de 152.
3. **Registro del jefe** en -prueba, -lan y la nueva **-jugadores-registro**, un archivo por jugador en
   `CustomMapData/lat/v26s-registro-j<id>.txt`. Anota:
   - la puerta del jefe, con su motivo;
   - el inicio de la presentación;
   - la barra llena y su salida, con la causa;
   - la aparición, con vida y posición;
   - los golpes de los 3 primeros segundos y los de más del 20 % de la vida;
   - la muerte, con su asesino;
   - la pérdida del jefe sin evento de muerte.

`scripts/medir-memoria.sh NOMBRE` lee la memoria de war3.exe cada 2 s, sin tocar el juego.

Estado: **Validated**. Comprobado: pJASS en las seis variantes; el j es igual en dos pasadas y al reextraerlo;
bytes-diff sólo en war3map.j; verify 2091. Sin jugar. Falta medir la memoria y ver si la música vuelve a sonar al
cambiar de mapa y de tanda.

| Mapa | SHA-256 |
|---|---|
| v26s | `e1774ae4…` |
| v26s-intro-original | `f140bf20…` |
| v26s-prueba | `fd488a57…` |
| v26s-lan | `00564913…` |
| v26s-jugadores (35 vidas, sin registros) | `319c39db…` |
| v26s-jugadores-registro (35 vidas, registro del jefe) | `4f845a56…` |

## v26t (27/11/2026): fondo de la presentación del jefe en un solo modelo

Leon: el fondo, las ráfagas y los demás detalles deben ser un solo modelo; el nombre y el jefe siguen siendo unidades
aparte, porque cambian en cada presentación.

- `JefePresFondo.mdx` (unidad `'upjF'`, copia de `'uidb'`) reúne en 36 geosets el fondo, las 28 ráfagas, la franja,
  el WARNING y los 5 rayos. Lleva grabada en su secuencia la animación que antes calculaba `JefePres_Poner`. Tiene
  billboard en la raíz y 1 unidad = 1 px a la profundidad 380.
- Por jugador, la presentación usa 3 unidades (fondo, nombre y jefe) más las 2 de la barra: 20 con 4 jugadores. No
  hace ningún cambio de textura por destructible para el fondo.
- Se quita la reutilización de piezas de v26s.
- Las ráfagas salen de una semilla fija y son iguales en cada presentación.
- Diferencia visual posible: el jefe queda delante de la franja y los rayos donde se tocan.

Scripts: `jefe_fondo_v26t.py` (genera el MDL), `mdl_a_mdx.cjs`, `objetos_v26t.py`, `v26t.py` y `hacer-v26t.sh`.

Estado: **Validated**. Comprobado:
- pJASS en las seis variantes; el j es igual en dos pasadas.
- El mdl, el mdx, el w3u y el imp son iguales en dos pasadas y al reextraerlos.
- bytes-diff: sólo cambian el j, el w3u y el imp, y se añade el mdx; verify 2092.
- Cuadros compuestos a partir del MDX con sus texturas a 0,75, 1,07 y 2,0 s: misma composición que el vídeo de v26r.

Sin jugar. Falta ver en el juego que el billboard de la raíz arrastra a los huesos hijos y el orden de dibujo
dentro del modelo.

| Mapa | SHA-256 |
|---|---|
| v26t | `576f5a56…` |
| v26t-intro-original | `4322f858…` |
| v26t-prueba | `556e758f…` |
| v26t-lan | `d927253d…` |
| v26t-jugadores (35 vidas) | `866f65b9…` |
| v26t-jugadores-registro (35 vidas, registro del jefe) | `d201992b…` |

### v26t: prueba con 4 clientes como la partida del 27/11 (preparada, sin jugar)

Leon jugó v26t (prueba propia) y la presentación va más ligera. El registro de un jugador `lat/v26s-registro-j0.txt`
salió correcto: 3 jefes; el Atracador apareció con 1401 de vida y murió a los 22 s. La memoria quedó estable en unos
940 MB de RSS.

Para repetir el entorno de la partida que falló:
- `scripts/lan4-v26t.sh`: ydhost con 4 clientes en esta PC y v26t-jugadores-registro.
- `v26t-4j/map.cfg`: sólo están abiertos los huecos rojo, verde azulado, amarillo y rosa (ids 0, 2, 4 y 7); los demás
  van cerrados (estado 1).
- `medir-memoria.sh`: ahora registra cada war3.exe.

Límites: los 4 clientes están en la misma PC, sin latencia real, y sólo se maneja un héroe a la vez.

## v26u (28/11/2026): los jefes ya no mueren al salir con varios jugadores

La partida de 4 en LAN con v26t reprodujo el fallo. Causa y cifras en
`informes/errores/2026-11-27-231920-devmission-v26r-memoria-jefe.md`.

Resumen: la mejora `Rdjv` añadía vida fija y las restas de vida posteriores sólo contaban contra la vida base del
tipo. Cuando lo restado pasaba la base, el jefe moría.

v26u quita la mejora y multiplica la vida por jugadores al final de `Mut_Aparece`. Sólo cambia el j (`v26u.py`,
`hacer-v26u.sh`).

Para repetir la prueba de 4 clientes: `lan4-v26u.sh` con `v26u-4j/map.cfg` (huecos 0, 2, 4 y 7).

Estado: **Tested in multiplayer** (LAN de 4 clientes en esta PC, 28/11, lan4-v26u.sh). Los jefes de las tandas 1 a 4
salieron vivos con la vida ×4 y murieron por disparos (21,7 a 66 s). Comprobado antes: pJASS en las seis variantes,
el j igual en dos pasadas y al reextraerlo, bytes-diff sólo en el j, verify 2092. Falta llegar al mapa 3 (cierre por
memoria de v26r).

| Mapa | SHA-256 |
|---|---|
| v26u | `b26e7296…` |
| v26u-intro-original | `bccbd97a…` |
| v26u-prueba | `3e287fb1…` |
| v26u-lan | `e7d00477…` |
| v26u-jugadores (35 vidas) | `2a82cc98…` |
| v26u-jugadores-registro | `e5a20d5c…` |

## v26v (28/11/2026): texturas de decorado a la mitad y TGA a BLP

Petición de Leon: aplicar las propuestas 3 y 4 del inventario de memoria. La precarga se queda como está, también por
decisión de Leon. Sólo cambian texturas, 8 modelos y `war3map.imp`; el j sólo cambia el nombre de los registros.
Scripts: `texturas_v26v.py`, `blp_jpeg.py`, `blp_comparar.cjs`, `v26v.py` y `hacer-v26v.sh`.

- **26 BLP JPEG de decorado** de 512 o 1024 (selva Zerus, Zandalari, Uldum/tol'vir, rocas y hierba) quedan a la mitad
  quitando su primer mipmap. No se recomprimen: la imagen nueva es igual bit a bit al mipmap que el juego ya pintaba a
  media distancia (comprobado con war3-model).
- **25 TGA de Uldum y tol'vir** pasan a BLP JPEG con alfa, con el mismo formato que los BLP que ya cargan (4 canales
  BGRA, 1×1, sin marca Adobe). Los de 512 o más quedan a la mitad. Diferencia media frente al original: 1–2 de 255
  por canal.
  - Los 3 TGA de la estatua tol'vir que tenían un BLP gemelo en `war3mapImported\` usan ese gemelo.
  - Los modelos sólo cambian la ruta en TEXS; los 8 se leen con los mismos geosets.
- **No se tocan:** HUD, menús, presentaciones, personajes, efectos, intro, tiles de terreno, ni los 3 TGA pequeños de
  pathing e iconos.
- **Ahorro calculado** (texturas decodificadas con mipmaps, ya que los doodads de todos los escenarios cargan al
  inicio): 81 → 18 MB, unos 62 MB menos. El mapa pasa de 132,6 a 117,4 MB.

Fallo cazado al construir: `mpq add` con `war3mapImported/…` crea otra entrada en lugar de reemplazar
`war3mapImported\…`. El manifiesto usa `\` y `hacer-v26v.sh` comprueba que los cambios sean exactamente los del
manifiesto.

Estado: **Validated**. Comprobado: pJASS en las seis variantes; texturas iguales en dos pasadas; cada archivo
reextraído igual al generado; bytes-diff igual al manifiesto (35 reemplazados, 22 añadidos, 25 quitados); verify 2089.
Sin jugar. Falta ver en el juego las estatuas, Uldum y la selva, y medir la memoria con MangoHud.

| Mapa | SHA-256 |
|---|---|
| v26v | `407a0beb…` |
| v26v-intro-original | `80c9bf50…` |
| v26v-prueba | `f9cad605…` |
| v26v-lan | `d1ad68b8…` |
| v26v-jugadores | `574bc32c…` |
| v26v-jugadores-registro | `8aebc113…` |

## v26w (28/11/2026): la mitad de unidades, jefes más ligeros entre tandas y revisión de Cairne

Leon: "verifica las habilidades de cairne, que no tenga fugas … las unidades base a un jugador … bajala a un 50%, hay
que reducir el escalado de vida que se da entre los boss de las tandas, un 35%". `scripts/v26w.py` y `hacer-v26w.sh`;
sólo cambia el j, sobre v26v.

- Unidades: la tanda m con 1 jugador pasa de 3,375 × (4 + 2 m) a 1,6875 × (4 + 2 m), es decir de 20..81 a 10..41;
  cada jugador más sigue sumando +25 % sobre esa base. El tope por fase usa la base nueva (8 + 0,5 × base). Las
  llamadas del jefe también bajan a la mitad (20 → 10 por llamada con 1 jugador).
- Jefes: la vida sube 260 por tanda en lugar de 400: 2000 + 260 (t − 2), con la tanda 10 en 4080 (antes 5200). Siguen
  igual el +65 % por mapa, el −30 % de Rush y el × jugadores.
- Cairne (Scanned): las piezas `Cop_*` liberan unidad, efecto y grupo en `Cop_Quitar`; aturdimientos y rayos se
  liberan en `Cop_EstadosTick`; se reutilizan grupos y location globales; todas las piezas (tipos 8 a 17) llegan a
  `Cop_Quitar`. No hay fugas de handles. Sí crecía la tabla de cadenas: `Cop_Quitar` armaba un texto nuevo por pieza
  para `Cop_Anotar`, que está vacía en todas las variantes. Se quitan las 22 parejas `set Cop_Log` /
  `ExecuteFunc("Cop_Anotar")`, incluidas las de las copias D.O.N y las áreas. En prueba y lan quedan las 6 que también
  escriben `Reg(Cop_Log)`.

Estado: **Validated**. Comprobado: pJASS en las seis variantes; el j es igual en dos pasadas; difiere sólo war3map.j;
cabecera conservada; verify 2089. `v26w-lan/map.cfg` y `v26w-4j/map.cfg` rehechos (huecos 2, 4, 6 y 7 cerrados).
Sin jugar.

| Mapa | SHA-256 |
|---|---|
| v26w | `de65fd06…` |
| v26w-intro-original | `59bcb1d1…` |
| v26w-prueba | `5fd8ffd1…` |
| v26w-lan | `9718f71e…` |
| v26w-jugadores | `da78476f…` |
| v26w-jugadores-registro | `9c060f8b…` |

## v26x (28/11/2026): llamadas del jefe a 30 y título "Mapa N - Wave T"

Leon: "la llamada de jefe que se conserve, y que suba a 30 con un poco de tiempo adicional a su intervalo" y "en este
modo sera Mapa 1 - Wave 1-2-3 etc". `scripts/v26x.py`, `hacer-v26x.sh`; sólo el j, sobre v26w.

- Llamadas del jefe: 30 unidades por llamada con 1 jugador (antes 20 en v26v y 10 en v26w), +25 % por jugador más.
  No cambia el multiplicador de refuerzos 2, 3, 5, 6, 8.
- Intervalo entre llamadas de 25 a 30 s (antes 20 a 25). La primera sigue a los 15-20 s de aparecer el jefe.
- Título en Rush: "Mapa N - Wave T", donde N es el mapa en curso (Etapa_Hechas + 1) y T la tanda en curso (1..10).
  Fuera de Rush sigue "Wave N".
- Tandas a la mitad y jefes +260 por tanda, como en v26w.

Estado: **Validated**: pJASS en las seis variantes, difiere sólo war3map.j, verify 2089, map.cfg de lan y 4j rehechos.
Sin jugar. Falta ver en el juego que "Mapa 9 - Wave 10" quepa en el recuadro del título.

| Mapa | SHA-256 |
|---|---|
| v26x | `8bc81aa5…` |
| v26x-intro-original | `e0fbcdef…` |
| v26x-prueba | `6c7e83d2…` |
| v26x-lan | `88dc3a97…` |
| v26x-jugadores | `ac6765d7…` |
| v26x-jugadores-registro | `185a4d8f…` |

## v26y (28/11/2026): sonidos reutilizados (memoria)

Medición con v26x-jugadores-registro, 1 jugador, ~40 min. Se tomaron las memorias de war3.exe desde `/proc` y dos
fotos separadas 5,3 min (smaps y censo de textos de la memoria anónima).
- La memoria residente sube ~1,7 MB/min; la virtual se queda plana en 2517 MB.
- Lo que crece es la memoria del juego (+8,1 MB) y wine-mapping (+3,6 MB).
- Lo que más se multiplica son las rutas de sonido: SonSub3 +796, SonFus3 +328, SonCarne1..4 +280 cada una, SupTic +259
  y SonExplota +155, junto con la etiqueta interna `+snd`.
- Sospecha, no demostrada: un sonido por disparo o impacto con `KillSoundWhenDone`, que no libera si no llega a sonar.

Cambio (`scripts/v26y.py`, `hacer-v26y.sh`): `SonP_Toma` reutiliza en rueda k sonidos por archivo, creados una sola vez.
Lo usan `Son_3D` (6), `Son_Crear`/`Son_Disparo` (6, que ya no borra al cortar), SupTic (6), `Punt_Sonar` (4) y
`Racha_Sonar` sin registrar (2). El tono pasa a ser fijo por hueco (0,95 + 0,02 k). En prueba, lan y jugadores-registro,
cada 60 s se escribe "handles N sonidos M", donde N es el id del handle nuevo más alto.

Estado: **Validated**: pJASS en las seis variantes, difiere sólo war3map.j, verify 2089. Sin jugar. Falta medir con
`entrar-mangohud-v26y.sh` (memoria.csv y la línea de handles) y oír que los disparos suenan igual.

| Mapa | SHA-256 |
|---|---|
| v26y | `fa2905e7…` |
| v26y-intro-original | `8f38b917…` |
| v26y-prueba | `3fbbd01f…` |
| v26y-lan | `11bf00bb…` |
| v26y-jugadores | `bed13ef4…` |
| v26y-jugadores-registro | `bd1ee1ab…` |

## v26z (28/11/2026): sonidos por jugador y cadencia, clics sólo del héroe

Un tercer censo de v26x, 22 min después del primero (+33,6 MB), mostró que lo que crece son sobre todo estructuras
del motor y no textos. Las etiquetas que más crecen: `uoed` +266/min, `+snd` +191, `uped` +190, `ordt` +176.
Interpretación: datos de eventos de órdenes y sonidos.

Cambios (`scripts/v26z.py`, `hacer-v26z.sh`):
- **Disparos:**
  - grupo por archivo y por jugador de k = duración × 1,5 / intervalo + 2 sonidos (tope 16), con duraciones medidas
    de los wav; el hueco reutilizado ya terminó de sonar;
  - ya no se corta el disparo de 4 tiros atrás; el anterior sigue bajando a un tercio.
- **Impactos y explosiones:** 8 por archivo y jugador. La interfaz usa un grupo común.
- **Búsqueda del grupo:** por StringHash.
- **RapidPair:** la orden a un punto se registra sólo en las unidades de control (`TriggerRegisterUnitEvent`), no en
  los 16 jugadores.
- Leon (28/11): los jugadores 1-8 son los jugables y el resto son siempre enemigos del ordenador; anotado en la skill.

Estado: **Validated**: pJASS en las seis variantes, difiere sólo war3map.j, verify 2089. Sin jugar: falta oír los
disparos, comprobar el movimiento con clic y medir con `entrar-mangohud-v26z.sh`.

| Mapa | SHA-256 |
|---|---|
| v26z | `0e2fdcf1…` |
| v26z-intro-original | `88f2f8c0…` |
| v26z-prueba | `8f53533d…` |
| v26z-lan | `5f2dc083…` |
| v26z-jugadores | `79d17482…` |
| v26z-jugadores-registro | `aab65ab8…` |

## v27a (28/11/2026): AbilitySilence sin disparador permanente

Medición de v26z a 16 min (censos z1 y z2):
- sonidos resueltos: `+snd` +3/min, frente a +191 en v26x;
- handles estables, entre 14 600 y 15 600;
- `uped` bajó a +112/min; `uoed` sigue en +223/min y `ordt` en +177/min;
- memoria en uso entre los minutos 5 y 16: 2,4 MB/min, frente a 3,2 en v26x.

`AbilitySilence` sólo oculta Mover, Patrullar y Mantener posición en las unidades de control, dos veces por jugador al
empezar. Aun así, su disparador escuchaba durante toda la partida las órdenes sin objetivo de todas las unidades.

Cambio (`scripts/v27a.py`): `AbilitySilence_Prepare` sólo crea el dummy. `SetUnitAbilitySilenced` crea un disparador
para el dueño de la unidad y lo destruye al terminar, porque la orden 852479 llega dentro de la misma llamada.
`UnitDex` no se toca, porque necesita las órdenes para detectar las bajas.

Estado: **Validated**: pJASS en las seis variantes, difiere sólo war3map.j, verify 2089. Sin jugar. Falta comprobar
que el héroe sigue sin los botones de Mover, Patrullar y Mantener, y medir `uoed` y `ordt`.

| Mapa | SHA-256 |
|---|---|
| v27a | `226eb2ef…` |
| v27a-intro-original | `69585485…` |
| v27a-prueba | `eec9e9ef…` |
| v27a-lan | `3abb613e…` |
| v27a-jugadores | `3cae076e…` |
| v27a-jugadores-registro | `8233f9b1…` |

## v27a-auto4 (28/11/2026): prueba de memoria con 4 en LAN

Con 1 jugador en v27a, la memoria en uso se queda plana con el héroe quieto (~972 MB durante 4 min). Sube con la
actividad y con cada carga de mapa. La memoria reservada se queda en ~2514 MB de 4 GB: Proton lanza con
`WINE_LARGE_ADDRESS_AWARE=1`, aunque war3.exe no tiene la marca LAA, así que en Windows el tope es 2 GB.
Queda medir el caso del cierre: 4 jugadores en el mapa 3.

Prueba preparada:
- `scripts/auto4_v27a.py` y `hacer-v27a-auto4.sh` sobre v27a-jugadores-registro. Cada 0,3 s los jugadores 2-8 mandan
  a su unidad de control una de las seis órdenes de técnica, en rueda, a 400 delante del héroe. Leon (rojo) juega
  normal.
- `lan4-v27a-auto4.sh`: LAN de 4 con `memoria-war3-varios.py`, que mide los cuatro war3.exe cada 5 s en
  `v27a-auto4/memoria.csv`.
- Validated: pJASS, difiere sólo war3map.j, verify 2089. SHA-256 `351261aa…`. Sin jugar.

## v27b y v27b-auto4 (28/11/2026)

Sobre v27a (`scripts/v27b.py`, `hacer-v27b.sh`): jefes 2000 + 169 (t − 2) (antes +260, −35 %); comunes con la mitad de
`Vida_Comun` al aplicarla (lo que crece sobre ella baja igual; élites sin cambio); daño por bala subido para que el daño
por segundo sostenido (con recarga) sea una parte del de la escopeta del mismo tier: misiles 80 %, subfusiles 90 %,
rifles 95 %, francotiradores 90 %, explosivos 60 %; nunca baja; escopeta y cuerpo a cuerpo igual (35 valores).
SHA-256: v27b `5cdfe375…`, intro-original `b367fed0…`, prueba `86e82a32…`, lan `273b7b3b…`, jugadores `e3a657c4…`,
jugadores-registro `a7b7b4e0…`. v27b-auto4 (`auto4_v27b.py`): cada 0,25 s los 8 jugadores (rojo incluido) se mueven
350 a izquierda/derecha cada 2 s, disparan al enemigo más cercano (< 1100) y lanzan técnicas al frente; `30db1015…`;
lanzador `lan4-v27b-auto4.sh` con memoria de los cuatro. Validated; sin jugar.

## v27c y v27c-auto4 (28/11/2026)

Sobre v27b (`scripts/v27c.py`, `hacer-v27c.sh`): daño por segundo sostenido por tier sobre el de la escopeta de v27b:
escopeta 110 %, rifles 120 %, francotiradores 120 % (21 valores de daño por bala). 500 vidas para revivir
(`Vidas_INICIO`) en jugadores y jugadores-registro (antes 35); las demás siguen con 5. SHA-256: v27c `066b9fd7…`,
intro-original `01c89848…`, prueba `4a2178b0…`, lan `a61c1d8f…`, jugadores `e647e74d…`, jugadores-registro
`47f0bf53…`, v27c-auto4 `b099d470…` (lanzador `lan4-v27c-auto4.sh`). Validated; sin jugar.
Medido en v27a-auto4 (4 en LAN): a los 23:41 la memoria en uso de los cuatro bajó de ~950 a ~600 MB a la vez: el
sistema (16 GB) se quedó sin RAM y pasó ~300-370 MB de cada juego a swap; la reservada siguió plana en ~2,44 GB.
v27c-auto4b (`auto4b_v27c.py`): como v27c-auto4 y con balas infinitas (el disparo deja el cargador en al menos 1, en
cualquier arma); `91a08c5a…`, lanzador `lan4-v27c-auto4b.sh`. Validated; sin jugar.

## Prueba v27c-auto4b y v27d (28/11/2026)

v27c-auto4b jugada en LAN de 4 en esta PC: 179 min, sin cierres, registros idénticos en los 4. Reservada plana
2,52-2,55 GB; en uso ~1000 MB hasta el mapa 3 y 1250-1290 MB al final (+2,5-3 MB/min); swap máx. 44 MB. Handles de ~18 000
(mapa 1) a ~49 000 (min 158). Censo a 5 min (`scripts/censo-memoria.py`): 'lga+tveu' (eventos) +238/min. Causa en el
código: Reg_Tr (curación de enemigos, v24k) registraba un evento por enemigo y no se rehacía. El registro llegó al tope
(1500) en el min 158.
v27d (`scripts/v27d.py`): Reg_Tr se rehace con los vivos cada 200 enemigos muertos (o 2 min con alguno); tope del
registro 3000. SHA-256: v27d `724eba93…`, intro-original `1966def8…`, prueba `fdc786f6…`, lan `718f4096…`, jugadores
`e81dd063…`, jugadores-registro `8509fa5f…`. v27d-auto4b (`auto4b_v27d.py`, sin detalle de jefes en el registro)
`a7720c1f…`, lanzador `lan4-v27d-auto4b.sh`. Validated; sin jugar.
