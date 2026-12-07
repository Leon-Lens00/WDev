# Importar héroes de Battle Stadium D.O.N 1.8c a Dev Mission

Método aprendido con Goku (v16t-goku y v16t-gokum, 13/11/2026). Leon prueba en privado; los recursos y el código son
de D.O.N (Valkemiere y autores de los recursos). Memoria `dbz-fidelidad-don`: las habilidades quedan tal cual el
original; sólo el motor de movimiento pasa a nuestro Missile.

## Fuentes

| Qué | De dónde |
|---|---|
| Código | `work/devmission-don18c-20261112/BattlestadiumDON-1.8c-original.w3x` (`war3map.j`, optimizado, SHA `7fb3f034…`) |
| Objetos y recursos | `DevMission-DON18c-f2.w3x` (`8da58de9…`): mismas filas, rutas de modelos ya cambiadas a `DON_` cuando chocaban |
| Ficha del héroe | w3u de f2: `uabi` (habilidades iniciales) y `uhab` (de héroe). Las activas son las del puente; `AId5`/`AIat` cabezas, ojos y pasivas no |

Héroes localizados: Goku H00C, Freezer H0GX (forma final), Future Trunks H037, Naruto modo sabio H01A.

## Tubería (scripts en `work/titulo-devmission-20261026/scripts/`)

1. **Trasplante** (`goku_trasplante.py`): triggers del héroe en `main` de D.O.N (creación, eventos, condiciones,
   acciones, estado inicial) y el cierre de funciones que alcanzan. Renombrar por fichas, fuera de cadenas y de
   `$hex`, a `<Pref>F_`/`<Pref>V_`; rawcodes de 10 cifras → `'xxxx'`. Sonidos, grupos, rects y tablas que `main`/`mC`
   crean se copian a mano y se comprueban con `assert` (si falta uno, el `assert` lo dice). Comprobar que no hay
   `ExecuteFunc` (el renombrado lo rompería).
   - Ramas compartidas (fin de canalización `Ca`/BA7, empuje `js`): copiar sólo la rama del héroe.
   - Cambios obligatorios: `GetHeroStatBJ` → fuerza calculada por nivel; filtro `UNIT_TYPE_HERO` → personajes de
     jugadores; ruido de cámara → cámara lógica (`Sacude_Mag`, la interfaz tiembla con ella); texttags por un anillo
     propio (presupuesto 100); `Je` → `bj_FORCE_ALL_PLAYERS`; enumeración de destructibles (`kb`) vacía: no tala árboles.
2. **Movimiento con Missile** (`goku_misil.py`), ver abajo.
3. **Integración** (`goku_v16t.py`): globales antes de `endglobals`; funciones antes de `Game_Cuerpo` (después de
   Missile y GroundCollision); cuerpo y controlador del héroe; relevo de botones; guardas de RapidPair; comando de nivel.
4. **Objetos** (`objetos_goku.py`): unidad = fila del Tauren h005 con nombre, modelo, icono y escala del héroe;
   habilidades reales sin enfriamiento, maná ni marca de héroe; dummies, auxiliares y buffs con sus ids originales.
5. **Recursos** (`recursos_goku.py`): rutas de objetos y del j, más texturas y modelos citados dentro de cada MDX
   (recursivo); se omiten los ya iguales en la base.
6. Tabla MPQ, `mpq_escribir.py`, reextracción por hash y `mpq verify`.

## Botones puente

- Controlador: Canal (fila de Arp1), 1 de maná, sin enfriamiento, orden propia única por botón.
- El relevo ordena al cuerpo la **orden de la habilidad base**, sacada de `classic-assets/Units/*Func.txt`
  (`[AOsw] Order=ward`). Error real: Kamehameha es AOsw y se ordenó `shockwave`; no salía. Órdenes comprobadas:
  AOsw ward, AHtb thunderbolt, ACmp impale, AOvd voodoo, ANrf rainoffire. Comprobar cada base nueva (ACro, Absk,
  Aenr, ACfl, AOsh, AOmi, ANcr, AUau…).
- Habilidad de área: Canal con `Ncl3 |= 2` y `aare` = radio del daño en D.O.N, para que se vea el círculo.

## Movimiento con Missile

Reconocer en D.O.N los triggers periódicos que mueven una pieza: `TriggerRegisterTimerEventPeriodic(T, p)`, se
encienden con `EnableTrigger(T)` al lanzar y en su acción hacen `set L = fb(posición, paso, AngleBetweenPoints(o, q))`
seguido de `SetUnitPositionLoc`. Para cada uno:

- Quitar su temporizador. Tras `EnableTrigger(T)` lanzar un misil propio (`Gk_MisLanzar(k)`): instancia hecha a mano
  del módulo MissileStruct, como RapidBolt (struct id libre, 71 para Goku), sin modelo y `collision = 0`. Velocidad =
  paso / periodo (Kamehameha 60/0,03 = 2000/s). Si la velocidad cambia en D.O.N, actualizarla tras cada paso.
- Reemplazar el `fb(...)` por `Location(Gk_MisX, Gk_MisY)`. Los `RemoveLocation` de D.O.N siguen valiendo.
- Ejecutar la acción con `TriggerExecute` al ritmo original (acumulador de `Missile_TIMER_TIMEOUT` contra 0,03/0,04):
  contadores, fases y efectos por paso dependen de él. `TriggerExecute` permite las esperas de la acción.
- Choque: `GroundCollision_trace` desde el punto anterior (radio 24, `units = false`); en precipicio o árbol la pieza
  se queda en el último punto libre y `Gk_MisChoque` se suma a la condición de fin propia de D.O.N (`a07`, `Uu4`).
  Si el fin depende de una fase (Dragon Fist antes de lanzarse), condicionar el choque a esa fase. Piezas por el aire
  (Spirit Bomb) sin choque.
- Destino recortado a `WorldBounds` (el núcleo no mueve el dummy fuera). Si el misil se retira sin que D.O.N lo
  pidiera, un último paso con choque cierra la habilidad. Al relanzar, destruir el misil anterior de ese tipo.
- Empujes compartidos (`js`/I0): conservar su temporizador y trazar cada paso; si choca, mover al punto libre y
  poner su fuerza a 0.
- Teletransportes con `SetUnitPosition(Loc)` no cambian.

El estado de D.O.N es de una sola instancia: un héroe de cada tipo por partida.

## Tubería genérica (v16u, 13/11/2026)

Para un héroe nuevo basta con añadir su entrada a `scripts/don_heroes.py` y una línea al bucle de `hacer-v16u.sh`
(o de la versión siguiente). Pasos para la entrada:

1. **Ficha**: `uabi`/`uhab` de la fila del héroe en el w3u de f2. Activas → botones; `AId5`/`AIat`/auras → pasivas.
   Atributos `ustr/uagi/uint` y `ustp/uagp/uinp`; si falta uno, sale de `UnitBalance.slk` de la base (Trunks: INT de
   Hvwd, 15 +2,3).
2. **Triggers principales**: los que reaccionan a sus habilidades (`GetSpellAbilityId()==<rawcode>` en sus
   condiciones). `don_heroe.py` añade por cierre los que estos encienden, apagan o ejecutan, y las ramas de BA7.
3. **Registro de entrada**: en `pH`/`yL` de D.O.N, `set s8[N]=GetEnteringUnit()` bajo la condición del tipo del
   héroe (comparar el entero del rawcode, p. ej. H037 = 1211118391). Va en `registro` (`set <P>V_s8[N]=b`).
4. **Ids de unidad en condiciones** (`GetUnitTypeId(...)==H01A`): remapeo `H01A=hNar,…`; formas por morfo
   (`Eme1`/`Emeu` de ANcr) necesitan su propia fila y que las habilidades añadidas sean permanentes.
5. **Órdenes** de cada base en `*Func.txt` (comprobadas: ACro roar, Absk berserk, Aenr entanglingroots,
   ACfl forkedlightning, AOsh shockwave, AOmi mirrorimage, ANcr chemicalrage, más las de Goku). Orden del puente única
   entre todas las Canal del mapa (el script lo comprueba).
6. **Niveles**: `alev` de la fila si existe; si no, el **nivel por defecto de la base** (`levels` de
   `classic-assets/Units/AbilityData.slk`: ACro, Absk, AOvd 1; ANrf, ANcr 3). No usar "el máximo nivel con datos"
   (error de v16u: A0IY a nivel 4 tomaba datos de otra habilidad; corregido en v16y). Ojo con niveles que apuntan a
   otras filas (A00U nivel 4 → H00C/H00D): fijar el nivel a mano (`NIVELES`).
7. **Relanzar sin enfriamiento**: el estado de D.O.N es de una sola instancia; el relevo debe rechazar el botón
   mientras el motor que enciende siga activo (`Don_EnCurso`, v16y), salvo habilidades con lista propia (Destructo
   Disc, `vg..wg`).
8. **Formas** (morfo): comprobar en la ficha de la forma qué habilidades tiene y rechazar en el relevo las que no
   (Kyuubi H0D9 sin A00T ni A0AI); atributos de la forma en `<P>_Stat` y `umvs` 350 en las dos filas.
9. **Piezas sin final**: buscar `CreateNUnits` de piezas sin vida temporal ni variable (`h09P` del RasenShuriken
   Kyuubi); D.O.N también las deja. Darles la vida de la pieza principal.

Hallazgos del trasplante genérico:
- `SelectUnitForPlayerSingle` (Trunks, lu7) se quita: seleccionaría el cuerpo y el jugador manda con el controlador.
- Un token dentro de una cadena puede arrastrar código muerto al cierre (PanCamera de Trunks en CD): inofensivo,
  pero el informe lo marca `REVISAR`.
- Los triggers de ataque (Frog Taka de Naruto, `vU`) no entran: el cuerpo no ataca de forma nativa.
- Varios héroes comparten triggers de D.O.N (`js` empuje): cada uno lleva su copia con prefijo; no se pisan.

Movimiento genérico (`don_misil.py`, sin parchear cada habilidad a mano):
- Motor: trigger periódico cuya acción alcanza `SetUnitPositionLoc*` → sin temporizador, `Don_Motor(T, periodo)` tras
  cada `EnableTrigger(T)` (instancia de Missile struct 72, velocidad 0, uno por trigger por tabla hash). Evalúa las
  condiciones del trigger antes de ejecutarlo, como haría el evento.
- Colocación: `Don_Pon(u, L)` traza desde la posición actual de la unidad; no necesita conocer la fórmula `fb`.
- Límite: no añade finales por choque; si hace falta (rayo que acaba en la pared), parchear el final de esa habilidad
  como en `goku_misil.py`.
- Inicio de cada héroe en su propio hilo (`ExecuteFunc("<P>_InitDON")`): sus inicios crean muchos triggers y sonidos.

Título: celda k ↔ `Hero_Icon[k]` = fila `DT..` de w3b (copia de D000 con `btxf` = icono). `Hero_ShowPortrait` y
`Strat_ShowPortrait` ya dejan sin retrato las celdas ≥ 2. Unicidad en `Hero_Lock` y prioridad de quien fijó la celda
al crear el cuerpo.

Elegir personaje: desde v16a la partida entra directa (`Tut_Entrar`) y el título no se ve; `Hero_Choice` queda en 0
(Tauren). Para probar héroes, el comando `-pj N` (v16v, `pj_v16v.py`) rehace la pareja en partida.
Con la entrada directa tampoco corre `Hero_Build`: `Hero_Icon[]` vale 0 en todas las celdas. No usarlo para decidir
si una celda existe fuera del título (fallo de v16v, corregido en v16w).
Cambiar el cuerpo en partida exige cambiarlo en las tres listas de blancos: `DevWave__Targets`, `WaveAI__TargetUnit`
(`WaveAIUnregisterTarget`/`WaveAIRegisterTarget`) y `nearUnits` de `Ronda_Wave`; si falta la IA, los enemigos se quedan
quietos (v16w, corregido en v16x).

Trampa propia: no reutilizar nombres de scripts de otra versión (`don_trasplante.py` era el de v16t-don); comprobar con
`ls` antes de crear uno nuevo.

## Fallos repetidos con personajes de 2.1a (v21s-v22c): revisar antes de entregar

Leon (23/11/2026): "ve registrando los errores ... para los siguientes personajes". Cada fallo de esta lista ya
apareció en más de un personaje. Repasar toda la lista en cada personaje nuevo.

1. **El efecto de la X no sigue al personaje** (Trunks v21w→v21x, Vegeta v22b→v22c). La carga de transformación de
   2.1a crea efectos en un punto. Tiene dos partes:
   - las auras (`AddSpecialEffectLoc`) pasan a `AddSpecialEffectTargetUnitBJ("origin", cuerpo, …)`;
   - la pieza `h0G1` (u otra unidad de la carga) se crea en el punto de partida. Hay que moverla al cuerpo con
     `SetUnitX`/`SetUnitY` en cada paso del reloj de carga (el trigger `…2` de 0,04 s).

   Arreglar solo las auras no basta: a v22b le faltó mover la pieza.
2. **La transformación deja un temblor interminable** (Trunks, Vegeta; Goku lo tuvo en v21h). `Gk_SacudeEQ(m)` guarda
   `Sacude_Mag = 2·m` y nada lo baja; solo se quita con `Gk_SacudeQuitar` o poniendo `Sacude_Mag` a 0. En D.O.N, la
   carga de la X nunca limpia su temblor. Remedio al acabar la carga (en `…XFin`):
   - quitar solo donde `Sacude_Mag` sigue valiendo exactamente el de la X (`Gk_SacudeFinX`, 10 = 2·5, desde v22c);
   - el registro de prueba indica cuántos jugadores se limpiaron.

   En cada personaje, listar todas sus llamadas `Gk_SacudeEQ`/`Gk_SacudeBlanco` y comprobar que cada técnica tiene su
   `Gk_SacudeQuitar` en la misma familia de funciones. Ejemplo de búsqueda con awk:
   `awk '/^function /{f=$2} /Gk_Sacude/{print NR, f}'`.
3. **Choques de proyectiles** (Kurama v21z→v22a): en árboles y precipicios el proyectil se **para** y estalla o termina
   al acabar su vida. No debe morir al chocar.
4. **Técnicas a un blanco** pasan a área (`Fz_Area`).
5. **Fuera del trasplante:**
   - efectos de pantalla completa (`CinematicFadeBJ`…);
   - escrituras de `SetUnitUserData`, porque el dueño es UnitIndexer.
6. **Retrato:** el cuerpo de 2.1a suele no tener cabeza (va colgada en "head"). Hay que pegarla al retrato
   (`retrato_tr21.cjs`, `retrato_vg21.cjs`). Antes de entregar, comprobarlo en el visor MDX (23/11, Vegeta):
   - Montar en el scratchpad una página con `ModelEditor/viewer/x3/viewer.min.js`, servida con `preview_start`
     (`launch.json`, `python3 -m http.server`). Dibujar tres vistas:
     - el retrato con la cámara del propio MDX: `camera.perspective(fov,1,near,far)` y
       `moveToAndFace(position, targetPosition, [0,0,1])`;
     - una vista girada;
     - el frente del MVP.
   - El cargador de texturas recibe la ruta del MDX. Pasarla a minúsculas y cambiar `\` por `/`, devolver un
     `ArrayBuffer` ya descargado y escuchar `viewer.on('error')`. Si no se escucha, el visor se queda en
     "cargando" sin decir por qué.
   - El suelo blanco que se ve es el brillo de equipo sin textura; no es un fallo.
   - **Texturas que faltan:** comparar `textures[].path` con lo importado. Una textura ausente solo es aceptable si su
     geoset tiene alfa 0 en las secuencias que se usan (mirar `geosetAnimations` KGAO). Ejemplo: `Vegeta_SS4.blp` solo
     sale en las secuencias Alternate, que Vegeta no usa.
   - **El retrato no cambia con la forma.** La cabeza de cada forma es un modelo colgado (A080/A081/A0JN…) y el retrato
     solo tiene la cabeza que se le pegó. Revisar qué cabeza usa cada forma (el modelo de arte de cada A0xx en el w3a)
     y avisar a Leon de las formas en que el retrato no coincide. Ejemplo: en Vegeta, base, SSJ y SSJ2 usan la cabeza
     rubia, pero Blue usa `VegetaHeadBlue.mdx` y el retrato sigue rubio. Si Leon quiere que coincida, hace falta un
     retrato por forma.
7. **Formas:**
   - X y muertes (25/50/75 de la wave) llaman al mismo `…2`;
   - la vuelta a la base va atada a `Frm_Corte`;
   - la forma no cambia el tipo de unidad, porque si lo cambia `Pj_Fila` deja de dar tiradas.

## Comprobaciones

pJASS de la normal; reextracción por hash; `mpq verify`; el lanzador `scripts/entrar-<versión>.sh` para Leon. Leon
juega él: no lanzar el juego. No reescribir una versión entregada.

## Trampas del entorno

- En el shell de Claude, `grep` es una función del perfil que puede no imprimir nada: usar `/usr/bin/grep`.
- `gio trash` no cruza de `/tmp` a la papelera: borrar temporales del scratchpad con `rm` guardado por `case`.
- Un `assert` con regex de destructibles amplia (`Destructable\(`) coincide con `GetEnumDestructable(`.
- Límite ~90 `elseif` por función; 100 texttags en total.
