---
name: mapa-dev-mission
description: "Entregar versiones del mapa Dev Mission (TerrainDev-Titulo-vNN) a Leon: dónde se construye, qué variantes y parámetros lleva cada entrega, qué se comprueba antes y cómo se informa. Usar al preparar, probar o entregar una versión del mapa; complementar build-warcraft3-vjass-127b para el código y probar-warcraft3-classic-linux para el juego."
license: MIT
metadata:
  creado: 2026-11-04
  origen: indicaciones de Leon en el chat Integration
---

# Entrega del mapa Dev Mission

Objetivo Warcraft III Classic 1.27b (JASS, sin Blz/Frame/Lua). Esta skill fija **cómo se entrega** el mapa; las reglas
de código, sincronización y prueba siguen en [build-warcraft3-vjass-127b](../build-warcraft3-vjass-127b/SKILL.md) y
[probar-warcraft3-classic-linux](../probar-warcraft3-classic-linux/SKILL.md). Leer antes el AGENTS.md de Proyect y
`docs/traspasos/coordinacion-chats.md`: Integration es el único escritor del mapa.

## Dónde y con qué nombre

- Carpeta de trabajo: `Proyect/work/titulo-devmission-20261026/` (`$M`). Cada versión es `vNN` + letra (v14h, v14i…).
  No reescribir una versión ya entregada: la siguiente parte de la anterior y comprueba que su `war3map.j` es el del
  mapa anterior (como hace `hacer-v14h.sh`).
- Fuentes de cada versión en `scripts/`: `vNN.py` (parche del j), `objetos_vNN.py`, `efectos_vNN.py` si hay modelos o
  texturas, `prueba_vNN.py` (puente de registros) y `hacer-vNN.sh`, que construye todo de forma reproducible.
- Los puntos que coloca Leon en el editor (`nPto`, `nPtA`, `nPtB`, `hpea`…) se copian a `puntos/guardado-…/` y se leen
  del `war3mapUnits.doo` de esa copia. El mapa que guarda el editor sólo aporta posiciones; nunca se usa como base.
- Plan y estado en `Proyect/docs/planes/devmission-<tema>-vNN.md`; fallos reales en `Proyect/informes/errores/`.

## Qué lleva cada entrega

| Mapa | Uso | Registros |
|---|---|---|
| `TerrainDev-Titulo-vNN.w3x` | el que juega Leon | **ninguno**: sin registros, rastreador ni atajos de prueba |
| `TerrainDev-Titulo-vNN-prueba.w3x` | prueba propia de un jugador | Preload en `CustomMapData/lat/vNN-*.txt` |
| `TerrainDev-Titulo-vNN-lan.w3x` | sólo si el cambio toca `GetLocalPlayer` | Preload `lat/j<id>-*.txt`, sumas del estado sincronizado |

- Lanzadores `scripts/entrar-vNN.sh` y `entrar-vNN-prueba.sh`: comprueban `pgrep -x war3.exe`, mandan a la papelera los
  registros viejos de esa versión, copian el mapa a `Maps/Test/DevMission-vNN.w3x` y abren con `-window -loadfile`.
- Variantes para que Leon juegue él mismo (desde v14j, a petición del 04/11/2026): `vNN-prueba` (entrada directa,
  `Entrada_Directa`) y `vNN-prueba-intro` (intro y título). Ninguna trae atajos ni muertes automáticas; las dos llevan
  un registro ligero de cámara, tienda y ronda cada 2 s en `lat/vNN-*.txt`, con tope. Las pruebas automáticas con
  rondas aceleradas se guardan con otro nombre.
- Recursos importados: texturas en potencia de dos y ≤ 512; rutas de `war3mapImported\` salvo las que el modelo pide
  en la raíz. Créditos de recursos ajenos en el plan (p. ej. Vinz).

## Antes de entregar

1. `hacer-vNN.sh` sin errores: pJASS correcto en la normal y en la de prueba.
2. Reextraer del `.w3x` y comparar por hash el j, w3u, w3a y cada import nuevo o cambiado; `wc3ctl mpq verify`.
3. Prueba propia con la variante `-prueba` y evaluación de sus registros; capturas sólo para lo visual. LAN de dos
   clientes cuando se toque lo local. Ver la memoria `pruebas-por-registros` y `pruebas-segun-local-player`.
4. Actualizar el plan con hashes, resultados y lo no comprobado.

## Cómo se informa

- En español. Cambios en lenguaje de juego, luego el estado con su nivel: **Validated**, **Tested in map** (un
  jugador) o **Tested in multiplayer** (indicar si fue LAN en esta PC). Nunca uno por otro.
- Lo que no se pudo comprobar, dicho aparte.
- SHA-256 abreviado de cada mapa entregado.
- El lanzador en un bloque `bash` propio para que Leon lo ejecute él:

  ```bash
  bash /home/snz/Documentos/ChatGPT/Proyect/work/titulo-devmission-20261026/scripts/entrar-vNN.sh
  ```

- Sin commit salvo que Leon lo pida.

## Parámetros del mapa vigentes (v14i)

Comprobar en el j antes de confiar en ellos; cambian por versión.

- Terreno Swamped Temple; menús en (0, 8700); 100 puntos de oleada `nPto`, 10 de tienda `nPtA`, 20 zonas de munición
  `nPtB`.
- Rondas: 10; descanso único de 45 s; tienda móvil (golem 'ngst') que baja al acabar la oleada.
- Presupuesto de texttags: 100 en total (memoria `texttags-presupuesto`).
- Oleadas (v14i): por tipo 6 × J más la base `ceil(A/2) × min(6, 1 + floor(A/2))` × factor (`DevWave_PCT_BASE` 100);
  límite `min(5 × ronda × J, 240)` y 40 por bot; una aparición cada 0,10 s; élites a `i × Total / (E + 1)` muertes, una
  por jugador; aparición cercana 15% a 400-800 con tolerancia.

## Terreno, minimapa y cámara (v14j)

- Leon ensancha o amplía el terreno en el editor; se toma de su guardado sólo la malla, el w3i (límites y área jugable)
  y las piezas especiales del `.doo`. Doodads, unidades y script siguen saliendo de la versión anterior.
  Ver `scripts/terreno_v14j.py`.
- Al crecer al oeste o al sur, los doodads especiales del final de `war3map.doo` (cueva `YCr2`, rampas `YCg*`) se
  guardan por casilla: correrlos lo mismo que creció la malla. Si no, aparece una cueva en forma de caja sobre suelo
  llano. Ver [map-analysis-toolchain](../build-warcraft3-vjass-127b/references/map-analysis-toolchain.md).
- El minimapa dibuja la zona de `SetCameraBounds` encajada con su proporción, y lo que está bajo máscara negra no se
  pinta. Desde v14j la partida, la intro, el título y la tienda usan los mismos límites apaisados de todo el mapa
  (`bj_mapInitialCameraBounds`, X -13440..12032, Y -7296..9728). Los menús fijan la cámara con
  `SetCameraTargetController` a `Menu_Ancla[0]` (título) o `Menu_Ancla[1]` (tienda), nunca con límites de punto. No
  compensar con ZOFFSET la altura que informa el bloqueo: la escena queda igual sin compensar.

### Arena nueva o terreno agregado (v22x–v22z, aceptado por Leon el 23/11/2026)

Al añadir otra arena (v22x: la ciudad de pattack al norte de Swamped), repetir estos cuatro pasos o el minimapa y la
cámara fallan:

1. **Límites de la partida apaisados, unos 1,5:1, sólo alrededor de la arena.** Nunca todo el mapa si queda más alto
   que ancho: en v22x el cuadro negro sobresalió por arriba de la consola y la cámara salía arriba. v22y usa
   `Arena_Camara` (ciudad: X -8192..7936, Y 12288..23040, menos márgenes), centrado en la arena. Se ensancha en X sobre
   la zona con máscara, que en el minimapa no se pinta.
2. **Menús con sus propios límites.** `bj_mapInitialCameraBounds` y `SetCameraBounds` del config siguen con los de
   Swamped (título, intro, tutorial, tienda y cartas en su franja norte). Los regresos a la partida (`Title_Partida`,
   `Shop_Cerrar`, `Cua_MuestraFin`) ponen el rect de la arena. Buscar todos los `SetCameraBoundsToRect` y clasificar
   cada uno como menú o partida.
3. **`Camera_DummyUnit` dentro de los límites de la arena.** La cámara del héroe es
   `SetCameraTargetController(Camera_DummyUnit, x, y)`, y la unidad nacía en (0, 0). Fuera de los límites la cámara
   se va a otro lado (v22y: recuadro blanco debajo del minimapa, vista negra). v22z la lleva al centro de la arena en
   `Title_Partida`, antes de los límites y de la calibración de altura. `applyCameraForPlayer` resta su posición al
   desplazamiento. La tormenta también sigue a esa unidad.

4. **Área jugable del script que cubra la arena.** `bj_mapInitialPlayableArea` sale de `SetCameraBounds` del config de
   `main`, no del w3i. Si el j no se regenera al ampliar el terreno, el área sigue siendo la vieja. De v22y a v23e
   llegaba sólo a Y 9728 y la arena de la ciudad está en Y 12288..23040. Fallaron sin error todas las comprobaciones de
   "dentro del mapa" de misiles y habilidades:
   - Tauren (`Cop_Dentro`): la Q no avanzaba, la piedra no botaba y la R no soltaba rocas;
   - las ondas de Kurama morían al entrar en la arena;
   - Naruto (`Rs_Paso`) recortaba posiciones;
   - la aparición cercana de las oleadas (`DevWave_Libre`) no salía nunca.

   v23f termina `main` con el rect del w3i: X -13440..12032, Y -7296..24064. Se asigna después de las
   inicializaciones, para que el reciclador de misiles aparque donde antes. No usar ese rect como límites de cámara.
   En cada terreno nuevo:
   - comparar ese rect con el área jugable del w3i y con la arena;
   - buscar todos los usos de `bj_mapInitialPlayableArea`.

Además, en cada arena: el rect de visión de `Game_Enter`, `DefineStartLocation`, los puntos de oleada, tienda y
munición, y los recorridos de `Recarga_*` si cambia el número de zonas (ver `scripts/v22x.py`).

## Héroes de D.O.N 1.8c

Para traer un héroe de Battle Stadium D.O.N 1.8c (trasplante del código, unidad atada a la pareja, botones puente y
movimiento con Missile), seguir [importar-heroes-don.md](references/importar-heroes-don.md) y anotar allí cada
hallazgo nuevo.

- Límite de coordenadas: el mapa entero (w3e) debe quedar dentro de ±32768. Con el borde este en 33792 el editor
  (worldedit121) se cierra en "Loading Vertices" con "Memoria insuficiente" (26/11/2026, VP al este). Para ampliar,
  crecer hacia donde quede margen (VP fue al sur, origen Y -31744) y comprobar los cuatro bordes antes de entregar.

## Guías para agentes

- Traer el terreno de otro mapa (malla, 16 tiles, 2 cliffs, doodads, área jugable, escenario en el j, construcción):
  [importar-terreno.md](references/importar-terreno.md). Complementa "Arena nueva o terreno agregado".
- Técnicas propias como las de Tauren y Cairne (habilidad puente, piezas `Cop_*`, tiers, área, calibración):
  [poderes-tauren-cairne.md](references/poderes-tauren-cairne.md).
- Personaje elegible nuevo (celda, retrato, botones, números de técnica libres, objetos, construcción):
  [personaje-nuevo.md](references/personaje-nuevo.md).
- Raza de oleada nueva, variantes de comunes y élites, unidades importadas con voz al morir (ids con letra, tablas por
  id, construcción): [razas-y-variantes.md](references/razas-y-variantes.md).
- Misión Secreta (rescate de 10), cuadro único e interruptores del juego simplificado de v33o (botín, linterna,
  armas, técnicas): [mision-secreta-y-simplificacion.md](references/mision-secreta-y-simplificacion.md).
- Selección de personaje con la cámara horizontal de v33r (cámara, píxeles a mundo, piezas por jugador, clics,
  cierre, personaje nuevo): [seleccion-horizontal.md](references/seleccion-horizontal.md).
- Poderes estilo Mega Man X de v34o-v34q (retirados en v34r) y técnicas Q W E R por mapas de v34r (mejoras de forma,
  versión cargada, clones de la R, Tec_Lanzar; v34s cargadas aparte, gotas y mejoras propias del Tauren; v34t ×5 y niveles propios en los 9; v34u R normal a la mitad): [poderes-megaman-x.md](references/poderes-megaman-x.md).

**Guía obligatoria:** todo lo que se implementa, añade o edita en el mapa se anota en la guía de `references/` que le
corresponda (o en una nueva enlazada aquí) en la misma entrega: qué se tocó, dónde, cómo y lo que falló, para que la
siguiente vez ya esté listo cómo está hecho.

## Lore y diálogos

Antes de escribir o rehacer un diálogo de Cairne y el Tauren, leer
[lore-infeccion-evo.md](references/lore-infeccion-evo.md): la infección Evo y EVO según The Devil Among Us, el canon que
ya se dijo en cada escenario, los hilos abiertos y el tono de los dos. Sumar allí lo nuevo de cada diálogo.

## Indicaciones de Leon

Añadir aquí, con fecha, cada indicación nueva sobre la entrega o los parámetros obligatorios del mapa.

- 04/11/2026: crear esta skill para fijar cómo se entrega el mapa; Leon irá indicando más parámetros.
- 04/11/2026: entregar también mapas de prueba con intro y sin intro para jugarlos él mismo; anotar en la skill lo
  aprendido del terreno ensanchado (doodads especiales por casilla).
- 01/12/2026 (v29g): por ahora sólo se construyen **2 mapas**, el normal y el `-prueba` (con sus dos lanzadores);
  ya no las 6 variantes. Las demás (intro-original, lan, jugadores, jugadores-registro) se rehacen cuando Leon las
  pida: partir del último mapa de esa variante (v29f) y aplicar en orden los parches de versión, que no dependen de la
  variante (lo propio de la `-prueba` se decide dentro, por la función `Reg`). Método en la cabecera de
  `scripts/hacer-v29g.sh`. La `-prueba` empieza en el mapa 1 y su registro lleva el nombre de la versión
  (`lat/vNN-1.txt`).
- 06/11/2026: en todos los mapas de prueba (`-prueba`, `-prueba-intro` y automáticos) el héroe tiene **vida
  ilimitada**: un reloj de 0,03 s le devuelve la vida máxima (ver `prueba_v14zf.py`). No usar invulnerabilidad, que
  bloquea la IA de salto de los enemigos. Nunca en el mapa normal.
- 13/11/2026: ir anotando en `references/importar-heroes-don.md` lo aprendido al importar y adaptar habilidades de D.O.N,
  para importar fácilmente las siguientes.
- 23/11/2026: registrar los fallos que se repiten entre personajes (efecto de la X que no sigue, temblor sin fin) en
  la lista "Fallos repetidos" de `references/importar-heroes-don.md`. Repasarla antes de entregar cada personaje nuevo.
- 23/11/2026: anotar el método de cámara y minimapa para arenas o terrenos agregados (sección "Arena nueva o terreno
  agregado") y repetirlo en cada terreno nuevo.
- 23/11/2026: anotar el fallo del Tauren en v23d. El área jugable del script no cubría la arena y cortaba misiles y
  habilidades (paso 4 de "Arena nueva o terreno agregado") para no repetirlo en otros terrenos.
- 27/11/2026: perfil de lore en `references/lore-infeccion-evo.md` (infección Evo de The Devil Among Us, historia del
  mapa y personalidad de Cairne y el Tauren); ampliarlo con cada diálogo nuevo.
- 27/11/2026: en cada terreno nuevo, pasar `scripts/revisar_puntos_v25y.py WPM J` sobre los puntos de oleada, tienda y
  munición. En VP había marcadores sobre roca sin paso, y el jefe y su bolsa quedaron encerrados (v25x).
- 27/11/2026: guías para pasar a un agente: importar un terreno (método de Toys y VP) y hacer poderes como los de
  Tauren y Cairne, en `references/importar-terreno.md` y `references/poderes-tauren-cairne.md`.
- 28/11/2026: toda prueba o test se lanza con MangoHud (FPS, `procmem` y `procmem_virt` encima del juego). Lo pone
  `scripts/lan-run.py`, que usan todos los lanzadores; no quitarlo en lanzadores nuevos (`MANGOHUD=0` sólo si Leon lo
  pide). Requiere `mangohud` y `lib32-mangohud`. Memoria del proceso: la de Proton por defecto (`forcelgadd`, ~4 GB);
  no forzar `PROTON_FORCE_LARGE_ADDRESS_AWARE=0` salvo petición. Al pedir una partida larga, dar también
  `scripts/medir-memoria.sh NOMBRE` en su propio bloque.
- 28/11/2026: los jugadores 1 a 8 (Player(0)..Player(7)) son los jugables; del 9 en adelante son siempre enemigos
  controlados por el ordenador y nunca entra ahí un jugador real. Un disparador que sólo atañe a los héroes no debe
  escuchar a esos dueños (las oleadas generan muchos eventos).
- 30/11/2026: de todo lo que se implemente, añada o edite, crear/actualizar una guía en `references/` (sección "Guías
  para agentes") en la misma entrega, para no tener que volver a averiguar cómo está hecho. Primera: `personaje-nuevo.md`.
- 01/12/2026: cada mapa entregado lleva su versión en el nombre y en la descripción que muestra el juego
  (`scripts/nombre_version.py`, p. ej. "Proyect Dev Us v29l" y "Versión v29l." al inicio de la descripción).
- 06/12/2026: al traer el decorado de otro mapa, no cambiar sus tipos propios por los del juego sin comparar escala,
  giro, paso, tinte y modelo (Overcraft en v32s salió irreconocible: el juego limita la escala al rango del SLK).
  Comprobación obligatoria en `references/importar-terreno.md`, sección 4.
