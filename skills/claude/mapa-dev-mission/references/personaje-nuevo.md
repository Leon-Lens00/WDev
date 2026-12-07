# Añadir un personaje elegible a Dev Mission

Guía viva (Leon, 30/11/2026: "de todo lo que vas implementando o agregando como editando crearas una guia"). Se basa
en cómo entró Ivan (v27g-v27q) y se amplía con el Fénix (v27x). Nombres y líneas de v27w: comprobarlos en el j
vigente antes de usarlos. Las técnicas en sí se hacen como en [poderes-tauren-cairne.md](poderes-tauren-cairne.md).

Fuentes: `$M/scripts/v27g.py` (j), `objetos_v27g.py` (objetos), `hacer-v27g.sh` (modelos, imports y construcción),
`retrato_ivan_v27g.cjs`, `mvp_frente.cjs` y `mvp_limpio.cjs`. El Fénix: `v27x.py`, `objetos_v27x.py`,
`hacer-v27x.sh` y `retrato_fenix_v27x.cjs` (plan `Proyect/docs/planes/devmission-fenix-v27x.md`).

## Lista de enganches en el j

Todo se hace con `cambia`/`cambia_en`/`antes_funcion` de `vNN.py`, que comprueban que el texto aparece las veces
esperadas.

| Dónde | Qué añadir |
|---|---|
| `Pj_Registro` | `call Pj_Fijar(cuerpo, celda, 0, frenteMVP, escala, iconoCelda, barraVida, "Nombre", tecA, tecN)` |
| `Game_Cuerpo` | `if Hero_Choice[p] == celda then set id = cuerpo`; eventos propios del cuerpo (Ivan: escudo) |
| `Don_Botones` | rama `elseif id == cuerpo` con `UnitAddAbility(Game_Ctrl[p], puente)` de Q W E R |
| selección (función que pone `Hero_Icon[2]`) | `set Hero_Icon[celda] = iconoCelda` y `call Ret_Crear(celda, retrato)` |
| `Hab_Datos` | `Hab_N[celda]`, `Hab_Orden[celda * 8 + i]` = técnicas en orden Q W E R pasiva, `Hab_Nom[x]`, `Hab_L[x * 8 + renglón]` (8 renglones; el último, la recarga en gris) |
| `Hab_Build` | `set Hab_Ico[x] = Title_Pic('uidb', X, 528, 38, 38, 402, carta)` + escala 0; X por hueco: 1403 Q, 1445 W, 1487 E, 1529 R, 1571 pasiva, 1613 pasiva 2 |
| `Hab_Mostrar` | el bucle oculta `Hab_Ico[40..110]`: ampliar si las técnicas pasan de 110 |
| `Tec_Init` (desde v27w, tras `Cua_Tex[110]`) | por técnica: `Tec_Puente`, `Tec_Real` 0, `Tec_Max` 6, `Tec_T6`, `Tec_Base`, `Tec_Tecla`, `Tec_Ini`, `Cua_Nom`, `Cua_Des`, `Cua_Tex` |
| `Tec_FacAb` | el bucle salta 78→89, 93→105 (v27x): añadir el rango nuevo o no habrá factor de tier; también a la lista de +10 % de área por tier si es de área |
| `Tec_Aplicar` | pasivas sin botón: `set v = false` |
| `UnitHitShape_register` | forma de golpe del cuerpo nuevo (Ivan 1.6, 48 como `h005`) |
| `Prc_P ... GetUnitTypeId(Game_Hero[Prc_P]) == ...` y `Prc_Golpe` | si tiene pasiva al acertar |
| `Pj_Cambiar` (`-pj`) | subir el tope `k > N` y el texto de uso |
| `Preload` (tras `NuclearExplosion.mdx`) | modelos que sólo crea el código (huevo, retrato) |
| arranque de eventos (tras `RegisterSpellEffectEvent('ACb1', ...)`) | `RegisterSpellEffectEvent(puente, function X)` |
| `UI_Sounds` (tras `Hero_NewVoice(11, ...)`) | 3 voces en `celda*3 + 0..2` (elegido, fin del reloj, listo); duración medida del wav (v28s) |
| `Hero_StopVoices` | subir `exitwhen i > N` a la última voz (v28s: 14) |
| `Hero_Say` y `Hero_Idle` | la celda en la rama del retrato animado (`Hero_Ret[celda]`, 0 reposo, 1 habla) |

Los nombres de función no pueden repetir los de una global: en v28s `Ink_E` (efectos de las piezas) chocaba con la
función de la E; los botones se llaman `Ink_BotQ/W/E/R`. pJASS lo avisa ("already defined as global").

### Números de técnica

- `Tec_Niv[p * 200 + x]` y `Rush_TNiv[...]`: x < 200.
- Ocupados: cartas 0-39, Tauren 63-69, Fénix 89-92, Cairne 70-77, cartas 78-88, Ivan 105-110, bonificaciones 111-126,
  mutaciones 130-154.
- **Fénix (v27x): 89-92. Libres: 40-62 y 93-104** (eran de D.O.N). `Tec_EsTec` ya trata 40-77 y 89-104 como técnicas del
  libro; usar esos rangos para personajes nuevos.
- **v28s**: Fénix 89-94, Invoker 95-100, Ivan 104-110. **Libres: 40-62 y 101-103.** En `Tec_FacAb` el salto pasa a
  `x == 101 → 104`.
- **v28v**: Invoker 95-102 (`Pj_Fijar(..., 95, 8)`, salto de `Tec_FacAb` en 103 → 104). **Libres: 40-62 y 103.**
  Una técnica nueva de un personaje ya hecho sólo cabe si sigue contigua a su rango.
- Cuidado: los 105-110 de Ivan coinciden con las bonificaciones viejas 105-110 (`Car_InfDes`, `Her_Aplicar`,
  `Cua_Nom[105]` se escribe dos veces). Funciona porque `Car_Disp` las tiene apagadas salvo la 108. No repetirlo.

## Objetos (`objetos_vNN.py`)

Copiar filas existentes (mismo formato que `objetos_v27g.py`, con `parse`/`encode` y comprobación de ida y vuelta):

- **Cuerpo y controlador**: copia de `h006` con `umdl`, `uico`, `unam` y `upro`.
- **Retrato del panel**: copia de `dpg2` con el retrato ligero animado (desde v28l, `scripts/retrato_v28l.cjs`: añadir
  una fila `[salida, original, reposo, habla, zoom, tx, ty]`; habla -1 crea una con cabeceos si el retrato sólo trae
  `Portrait`). Secuencia 0 reposo, 1 habla. Comprobar la pared en el archivo final y dibujarlo antes de importar.
  Encuadre (v28m, `retrato_v28m.cjs`): igualarlo al retrato nativo del HUD en partida, no dejar la cabeza entera
  suelta en el marco. Medir en un vídeo del nativo y de la selección una distancia (ojos, ojo-pico) y la posición de un
  rasgo en unidades del marco: zoom nuevo = zoom × razón; tx/ty = posición deseada − zoom × proyección. Ivan 1,3/-0,4/-0,1,
  Fénix 1,3/0,85/0,77. El brillo de partículas del nativo no se conserva (el método quita los emisores).
  Fondo (v28n, `retrato_v28n.cjs`, octavo campo de la fila): el resplandor rojo del nativo detrás del Fénix es su plano de
  team glow (geoset con textura reemplazable 2, opaco), no partículas; pasar la textura (TeamGlow00 = rojo) lo conserva
  contra la pared y llena el marco; null lo quita. Habla creada: cabeceo suave ≤ ~7° con ritmo de sílabas
  (env·(0,06 + 0,05·sin 6πu + 0,02·sin 14πu), env = sin πu) y giro lateral 0,04; un |sin| de 26° se veía a rebotes.
  Losa y horneo (v28o, campos 9 y 10): un retrato con capas pegadas (pelo sobre la cara, Ivan) sale entrecortado si la
  losa es fina (±0,45 → capas a 1 unidad quedan a ~0,01 y el búfer de profundidad no las separa): Ivan losa 4 y horneo
  desde error 1 (máx. 2,8 → 1,0 por ~14 KB). El error de pantalla no mide esto; mirar el vídeo del panel.
  En el j: `Hero_Idle` (reposo de `Hero_Ret[celda]`), `Hero_Say` (habla) y tres voces `Hero_NewVoice(celda*3+0..2)`
  en `UI_Sounds`; subir el tope de `Hero_StopVoices`. Los retratos fijos de v27g/v27x (`retrato_ivan_v27g.cjs`) no hablan.
- **Frente del MVP**: copia de `hMf1` con `mvp_frente.cjs` + `mvp_limpio.cjs` sobre el modelo.
- **Barra de vida**: copia de `hbi1`; el modelo es HealthIconTauren con la ruta del icono cambiada (260 bytes fijos).
- **Icono de celda**: copia de `DT2R` (w3b) con `btxf` = BTN.
- **Puentes**: copia de `ACb1` (punto), `ACb5`/`ACb3` (sin blanco) o `ACb4`; cambian `anam`, `ahky`, `aart`,
  `atp1`, `aub1`, `acdn`, `amcs` 0 y `Ncl2` (0 sin blanco, 1 unidad, 2 punto).
- **Una orden (`Ncl6`) distinta por puente** de la misma unidad: como Tauren, Q blizzard, W flamestrike, E impale,
  R banish y extra sleep. Si se copian todos de la misma fila (el Fénix en v27x-v27z, todos blizzard) las teclas se pisan:
  la R lanzaba con la Q (corregido en v28a).
- **Cambiar de botón** (invocar/lanzar): hacerlo desde un reloj, no dentro del evento de la técnica, y comprobar la
  cuenta real de piezas (v28a, `Fnx_Tick`).
- **Pasiva**: copia de `ACbP`.
- **Cartas**: copias de `DL07` (w3b) con el icono.
- **Copia visual** del héroe para las técnicas: Ivan usa `hCpI`.

## Modelos e imports

- Originales del juego en `fuentes/vNN/` con `SHA256SUMS`, comprobados por `hacer-vNN.sh`.
- Los modelos se generan dos veces y deben salir iguales.
- `war3map.imp` + 1 entrada por archivo (byte 13 y ruta).

## Construcción

`hacer-vNN.sh` para las seis variantes:
- comprueba el SHA de las bases;
- objetos e imports iguales en todas;
- j en dos pasadas; pJASS; reextracción;
- `bytes-diff` con la lista exacta de cambios;
- `mpq verify`; `map.cfg` LAN y 4 jugadores; copia a `Maps/Test`.

## Técnicas con copias, rayos y piezas (Fénix, v27x)

- **Nombres de variables**: pJASS rechaza un global con el nombre de una función (`Fnx_R` array y `function Fnx_R`).
  Elegir prefijos distintos para arrays y funciones.
- **Copia que vuela**: unidad `otau` (copia de `hCpI`) con el modelo del héroe; `CreateUnit(Player(p), ...)`,
  `SetUnitPathing(false)` y `UnitAddAbility/UnitRemoveAbility('Amrf')` antes de `SetUnitFlyHeight`.
- **Lista única de piezas** (`Fnx_*`): un tipo por pieza, un reloj de 0,03 s, recorrido de la última a la primera y
  quitada por intercambio con la última (lo que crea una pieza nueva dentro del paso queda al final y no se pisa). Cada
  pieza guarda `Cop_Fac`/`Cop_AFac` al nacer y los repone antes de dañar; el reloj los deja en 1 al acabar.
- **Rayos** (lightning): `AddLightningEx("AFOD", ...)` + `SetLightningColor(l, 1, .6, .2, a)` da fuego naranja;
  `MoveLightningEx` cada paso para que mida lo que hay entre copia y blanco; apagar bajando el alfa.
- **Daño de un rayo**: `Cop_Area` alrededor del blanco y después con `Cop_oSeg` (segmento origen→blanco) y un grupo
  compartido para no repetir; vaciar el grupo tras cada pulso. Daño 0 no golpea (`d > 0`).
- **Blanco de unidad**: puente ANcl con `Ncl2` 1 y `atar` nuevo (cadena, nivel 1). En el evento,
  `GetSpellTargetUnit()`; si no vale, el enemigo más cercano al punto. Sin probar con el controlador en la esquina.
- **Huevo / pieza con animación**: copia de `hIv5` (Aloc, `fly`) con `umvh` 0; `SetUnitAnimation("birth")` +
  `QueueUnitAnimation("stand")`; al final "death" y quitarla más tarde con la lista de Ivan (`Ivn_U/Ivn_K`).
- **Explosión con tamaño**: el modelo nuclear mide ±1370 a escala 1: escala = radio / 1370.
- **Ondas a la medida del área** (v28m): FireNova2 llega a ~350 a escala 1 (anillo a 500 de velocidad, 0,7 s): escala =
  radio × Amplitud / 350 con `Fnx_Efe` (dumi escalada; las partículas escalan con la unidad). Un anillo interior a d
  del centro usa escala ≤ (radio − d) / 350 para no pasar el borde. ThunderClap/WarStomp se tratan igual (~r/350-r/400).
- **Daños de referencia** (v28m): Ivan 250-600 por técnica y 1500 al estallar su R; Cairne/Tauren 100-500 por golpe.
  Fénix: Q 600, W 500 (grande 1000), rayo del cielo 15/40 por pulso, E 300 + quema 50/15, R espejo 400, huevo 600/50/15
  y 1500 al estallar. Una técnica nueva entra en esa franja antes del factor de tier.
- **Freno por área** (v28m, R de Ivan): `Cop_FrenarArea(p, x, y, r, s)` llama a `Cop_Frenar` (50 %, se renueva mientras
  siga dentro y devuelve la velocidad al salir). Sustituye a `Cop_Atraer` cuando no se quiere arrastrar.
- **Efectos que crecen con el área** (v28m): repartir hasta 0,7·r, efectos del centro a r/400 (`Ivn_Efe`, dumi en la
  lista de Ivan), piezas a √(r/580) (`Ivn_PiezaE`; `SetUnitScale` pisa la escala del objeto: pasar base × factor),
  sigilo EmpyreanSigil (327 de radio, su animación lo lleva a ~×1) a r/320, lluvia rehecha a ±r (`Ivn_OcasoLluvia`).
- **Planeta de la R de Ivan** (v28n): `hIv4` (earthLOW: esfera de radio ~105 apoyada en z 4-214 a escala 1) en el punto
  desde el paso 10, radio 0,3·r (`Ivn_PlanetaR`, crece del 10 % al 100 % en 25 pasos), escala rp/105 y vuelo 0,25·rp
  (`Ivn_PlanetaTam`, Amrf al crearlo; desde v28o vuela a `Ivn_PlanetaZ` = 500 + 0,5·rp y su centro queda 1,04·rp más arriba). Explosiones del original sobre él con `Ivn_PiezaZ` (pieza a una
  altura): hIv5/hIv6/hIv7 a 0,2/0,55/1,1 de la escala del planeta (las proporciones de Ivan_Eve frente al planeta ×3),
  ×0,6 las pequeñas. Al final estalla a su altura y se quita en `Ivn_OcasoFin`.
- **Rayo único más ancho** (v28m): filas propias en `Splats\LightningData.slk` (SRAW 110, SRAX 180, SRAZ 300; columna X6).
- **Elipse de Icarus** (DotA): s = (1 − 2k/N)·π, avance = L/2·(1 + cos s), lado = ±250·sin s. Signo opuesto = espejo.

- **Botón en dos tiempos** (v27y, W del Fénix): dos puentes con el mismo hueco (`abpx`) y tecla; uno invoca (sin
  blanco, con la recarga) y el otro lanza (al punto, 0,3 s). Se alternan con `SetPlayerAbilityAvailable`, que oculta
  sin quitar (la recarga sigue corriendo, sin probar). Ajustarlo también en `Tec_Aplicar` (que pone la disponibilidad
  de cada técnica) y en `Don_Botones`. El puente que lanza no está en `Tec_Puente`: pedir el factor con
  `Tec_FacAb(p, puenteDeLaTécnica)`.
- **Pieza que cambia de tipo**: un espíritu en órbita (tipo 5) pasa a bola (tipo 2) cambiando sus campos en la misma
  entrada de la lista, sin crear otra unidad.
- **Recargas**: copiar los bytes de `acdn` de Tauren (ATb1-ATb4) para que coincidan con los demás personajes.

## Efectos y sonidos traídos de DotA (Fénix, v27z)

- **Buscar los archivos**: los nombres de DotA 6.83d están ocultos; `ana/x683.j` da las rutas y la búsqueda por hash
  (`hash_s` de `scripts/mpq_crear.py`) da el bloque `x683/_unnamed/block_N`. Copiar a `fuentes/vNN/` con `SHA256SUMS` y
  comprobar que sus texturas están en los MPQ del juego (si no, importarlas también).
- **Rayo propio**: fila nueva en `Splats\LightningData.slk` del mapa (subir `B;Y..` y añadir las celdas `C;X1;Y26;K"…"`
  y siguientes antes de la `E`), textura importada en `war3mapImported\` (Dir y file por separado). Luego
  `AddLightningEx("CODIGO", …)` sin teñir. No hace falta entrada en `war3map.imp` para el slk.
- **Escala**: la de la unidad de DotA (resumen de `ana/resumen-codigo.txt`); los efectos sueltos no se escalan en
  1.27b: usar una unidad (copia de `hFn1`, Aloc, vuelo) con el modelo y `usca`.
- **Unidad con modelo en vez de dumi + efecto**: no usar `SetUnitAnimationByIndex` (eso sólo vale para la dumi); al
  acabar, `SetUnitAnimation("death")` + `Fnx_Soltar`.
- **Modelo a una altura exacta y escalado** (sol del huevo, v28b): no usar una unidad de vuelo (`umvt fly`): su altura
  no parte de `Cop_Z` y quedó corrida respecto de los rayos. Usar `dumi` (tierra + Amrf, como los misiles) con
  `SetUnitX/Y`, `SetUnitAnimationByIndex(u, 90)`, `SetUnitScale` y el modelo pegado en "origin" (`Fnx_Dumi`/`Fnx_Efe`).
- **Botón que cambia según un recurso** (W del Fénix, v28c): `SetPlayerAbilityAvailable` solo no bastó en pantalla;
  quitar/dar la habilidad en el controlador (`UnitRemoveAbility`/`UnitAddAbility`) unos pasos después de la orden, desde
  el reloj, y anotar el nivel real en el registro de prueba.
- **Sonido que dura lo que la técnica** (huevo, v28c): un sonido en bucle propio por jugador (`CreateSound` con
  looping), parado con `StopSound(s, false, true)` al terminar; repetir un wav con `Son_3D` deja colas.
- **Copias que van a un blanco y lo orbitan** (E del Fénix, v28d): fase 0 con `Fnx_Acerca` (paso fijo hasta su sitio en
  la órbita, con tope de pasos), fase 1 colocando por ángulo `Fnx_A + w·k`; choque por copia con un grupo propio que se
  vacía cada segundo, y al final lanzar otra técnica (`Fnx_Bola` m=0) desde la posición de cada copia.
- **Técnica que se carga con muertes** (W del Fénix, v28e): enganchar en `Oro_Muerte` (enemigos de oleada con asesino
  del jugador k), con tope; el puesto en el círculo se calcula en una pasada previa del reloj (`Fnx_Slot`, `Fnx_EspN`) y
  cada pieza va a su puesto con `Fnx_Acerca`. Reparto final a blancos barajados: pieza j → blanco j mod min(m, n).
- **Rayo más ancho** (v28i): el ancho de un rayo sólo lo fija `Splats\LightningData.slk` (columna Width, X6): añadir
  una fila nueva (SRAW, ancho 110) subiendo la cabecera `B;Y<n>;X14;D0`, y varios haces en círculo para más grosor.
- **Efecto que dura** (estela): pieza de la lista con `Fnx_E` y unos pasos de vida; `Fnx_Quitar` destruye el efecto.
- **Sonidos**: `Son_3D(ruta, x, y, vol, "SpellsEAX", Player(p))` con rutas del juego. Comprobar cada ruta en los MPQ
  (`war3`, `War3x`, `War3xlocal`, `War3Patch`): algunos de DotA no existen en 1.27b (VolcanoLoop).
- **Héroe que vuela sin ser volador**: en `Game_Cuerpo`, `UnitAddAbility/UnitRemoveAbility('Amrf')` y
  `SetUnitFlyHeight`. Subir también copias y orígenes de rayos.

## Pasivas que lanzan técnicas (v28p)

- **Pasiva sin botón**: técnica con `Tec_Real` 0 y un puente inventado (no hace falta objeto: sólo identifica el factor
  en `Tec_FacAb`); añadirla a la lista de pasivas de `Tec_Aplicar` (`v = false`) y al rango del héroe en `Pj_Fijar`
  (contiguo). Si el número cae en un hueco del bucle de `Tec_FacAb`, mover el salto (v28p: `x == 95 → 104`).
- **Al lanzar una técnica** (Raising Heart de Ivan): llamar a una función al final de cada técnica, después de
  `Cop_Punto` (así tiene `Cop_PX/PY`). Si lo que crea está más abajo en el script, guardar los datos en globales y
  `ExecuteFunc`; guardar y reponer `Cop_Fac/AFac/HX/HY/LA/LD/PX/PY`, porque `Tec_FacAb` y `Cop_Gesto` los cambian.
- **Al golpear** (Plumas ardientes del Fénix): disparos en `Prc_Golpe` (añadir el tipo del héroe a la condición de
  `Arm_Impacto`) y técnicas en `Cop_Area` tras el daño. La función de marca sólo toca listas; el daño y lo que lance
  salen de su propio reloj, así un golpe de esa técnica no vuelve a entrar en `Cop_Area` dentro del mismo golpe.
- **Con poca vida** (Renacer): en `Gua_Tick` (0,25 s), con recarga por reloj `s__RapidPair_clock`; poner la recarga a 0
  si el héroe muere o queda `down`. Invulnerable con `SetUnitInvulnerable` y al acabar volver a `Ronda_Descanso`, con
  un seguro por tiempo en el mismo tick. Reutilizar la pieza de la R con un modo (`Fnx_M` 1) que sigue al héroe.
- **Efecto sin Death** (ManaShieldCaster, círculos y rayos de TwilightsEve): destruido sigue a la vista. Pegarlo a una
  dumi, y al acabar `DestroyEffect` + `ShowUnit(false)` y quitar la dumi (`Fnx_Soltar` o `RemoveUnit`). Si sigue al
  héroe, mover la dumi con un reloj de 0,03 s que se pausa cuando no queda ninguna.
- **Modelos de otros mapas tumbados u horneados** (`modelos_v28p.cjs`): `SetUnitScale` es uniforme, así que largo y
  ancho distintos se hornean en el modelo; girar vértices, normales, pivotes y pistas KGTR/KGRT/KGSC y recalcular
  extensiones. Quitar las luces (`lights`, el motor tiene 8): borrar el pivote y bajar los objectId siguientes.

- **Regla de Leon (30/11, v28q)**: las pasivas sólo se activan con disparos (`Prc_Golpe`), nunca con daño de técnicas;
  la única excepción es Raising Heart de Ivan (técnicas y, con poca probabilidad, disparos).
- **Ocultar al héroe** dentro de una pieza (huevo de Renacer): `SetUnitScale(h, 0, 0, 0)` y al acabar su `usca` del w3u
  (Fénix 0,75); no alfa 0 (deja negro el retrato del controlador) ni `ShowUnit` (lo deselecciona).
- **Copiar medidas de otro mapa**: leer su w3u (`usca`, `umxp` −90 tumba columnas y círculos) y el disparador; hornear
  el modelo con sus proporciones para usar las mismas escalas.

## Panel de selección (v28p)

- `Hab_Datos`: `Hab_N[c]`, `Hab_Orden[c*8+i]` y textos `Hab_Nom[x]`, `Hab_L[x*8+renglón]` (8 renglones, ≤ 42 letras).
  Al retirar técnicas, quitarlas de `Hab_Orden` y bajar `Hab_N`; reescribir al final de `Hab_Datos` pisa lo anterior.
- `Hab_Clic` busca el icono i en X = 1487 + 42·(i − (N − 1)/2): `Hab_Build` debe colocar cada icono ahí (con N par
  quedan medio hueco corridos respecto a N impar).
- Nombre sobre el retrato: un texttag (`Hab_NomTag`) con `Tx_At(t, 1487, 222, 0.03, ancho)`, ancho ≈ letras × 0,03 ×
  580; se muestra en `Hab_Mostrar` (local) y se oculta con c fuera de 0-8. Cuenta para el presupuesto de 100 texttags.

## Invoker (v28s): otro aspecto del mismo modelo y piezas propias

Fuentes: `$M/scripts/v28s.py`, `objetos_v28s.py`, `modelos_v28s.py`, `hacer-v28s.sh`, `fuentes/v28s/`; plan
`Proyect/docs/planes/devmission-invoker-v28s.md`.

- **Mismo modelo con otra textura**: el Invoker de DotA es el Kael de Ivan con `Textures\Hero_BloodElf.blp` cambiada.
  La ruta va en un campo fijo de 260 bytes del bloque TEXS: se sustituye en su sitio (rellenar con ceros, comprobar que
  aparece una vez y que el tamaño no cambia), sin re-guardar el modelo. Igual para retrato, frente del MVP e icono de
  barra (ruta del BTN). El BTN se recolorea (rojo de la túnica → blanco plateado, filtro de tono, saturación y g < 0,4 r
  para no tocar la piel) y se guarda con `blp_jpeg`.
- **Lista propia de piezas** (`Ink_*`, 128, reloj 0,03 s que se pausa sin piezas): cada pieza guarda `Cop_Fac` y
  `Cop_AFac` al crearse y los repone antes de cada `Cop_Area` (`Ink_Area`). Los creadores no arrancan el reloj; lo
  hacen los botones y las pasivas con `Ink_Arrancar`, que sólo lo arranca si está parado (las pasivas llegan con cada
  disparo y reiniciar el reloj a cada golpe retrasaría los pasos).
- **Daño a unidades concretas**: `Ink_Tocan` deja en un grupo los enemigos que tocan un círculo (mismo filtro y forma
  que `Cop_Area`); `Ink_Dano` hace el daño como `Cop_Area` (`Her_Dano`, `Dano_Ataque(6)`, `Barras_Golpe`). Con un grupo
  por pieza, cada enemigo una vez.
- **Levantar sin invulnerabilidad** (Tornado): pausa propia (sólo si no estaba pausada), truco de `Amrf` y altura +350;
  `GroundCollision_isTarget` mira la clasificación de volador, no la altura, así que las técnicas le siguen pegando.
  Al acabar, altura por defecto, se despausa y daño de caída.
- **Empujón largo**: lista propia de 25 pasos que va frenando (no `Cop_Empujar`, de 5 pasos); para en suelo no
  transitable o fuera del mapa.
- **Quitar el ataque**: `UnitAddAbility(u, 'Abun')` y quitarla al acabar; no tocar a quien ya la tenga. Sin comprobar
  en el juego (v28s).
- **Anillo que crece** (Deafening Blast radial): enumerar todo lo que toca el radio actual y no está en el grupo de la
  pieza; como el radio sólo crece, eso es el frente del anillo.
- **Efectos más grandes sin hornear**: los efectos van pegados a una dumi y se escalan con ella (`Fnx_Dumi`), así que el
  meteorito ×2,5 no necesita una copia del modelo. Desde v28t el meteoro, el muro y las ondas son unidades (ver abajo).
- **Muro de efectos** (Muro de hielo, v28s): `AddSpecialEffect` sin dumi para cada bloque, guardados en la pieza y destruidos
  al final (su Death rompe el hielo); el daño con `Cop_oSeg` a lo largo de la recta.

- **v28t, efectos como DotA:** para teñir (`SetUnitVertexColor`), cambiar velocidad (`SetUnitTimeScale`) o elegir
  animación, el efecto va como **unidad con su propio modelo** (copia de `hFn1`, `Ink_Pieza`), no pegado a una dumi.
  Leer color/escala de las dumis de DotA en `n683/units/unitui.slk` (sin `green`/`blue` = 0: meteoro rojo). Mirar las
  secuencias del MDX antes: InfernalBirth sólo tiene Birth y ThunderClapCaster sólo stand (usar índice).
- **Giro de levantados sin Cyclone nativo** (Cyclone deja invulnerable): facing +40 por paso, vueltas de radio 20 sumadas
  a la posición actual (no pisan el empuje) y balanceo de altura. Si `SetUnitFacing` no gira a unidades en pausa,
  quedan las vueltas y el balanceo (sin comprobar).
- **v28v, reordenar teclas sin tocar recargas:** el botón (puente AVqN) se queda con su tecla y recarga; se cambia qué
  técnica apunta a él con `Tec_Puente`, qué hace su evento (`Ink_BotW`/`Ink_BotE`) y los textos del w3a. Una técnica que
  pasa a pasiva toma un puente falso (AVqE) para su factor y entra en la lista sin botón de `Tec_Aplicar`.
- **Pieza reutilizable para un efecto repetido** (anillo de Deafening Blast, `Ink_Anillo`): sacarlo de la R a su propio
  tipo de pieza permite lanzarlo varias veces y desde una pasiva. `SetUnitX` sólo dentro de `Cop_Dentro`.
- **Marcas que deben verse**: un efecto creado y destruido a la vez sólo muestra su Death (VampPotionCaster: 0,17 s).
  Si es una marca previa, guardarlo en la pieza y destruirlo al golpe.

## Soldado (v28x): técnicas por debajo de 63 y efectos de otro mapa

- Técnicas 40-45: `Tec_FacAb` empezaba en 63; ahora arranca en 40 y salta de 46 a 63. `Tec_EsTec` ya cubría 40-77.
  Panel: `Hab_Orden[celda*8+k]`, así que la celda 5 usa 40-47.
- Retrato animado ligero (`retrato_v28o.cjs`) falla si un geoset pasa de 256 grupos de matrices al fijar vértices
  (Marine de Toys): usar el retrato fijo (`retrato_soldado_v28x.cjs`, copia de `retrato_ivan_v27g.cjs`) y revisar el
  encuadre con `ver_retratos_v24b.cjs` (necesita la textura con el nombre exacto que pide el MDX).
- Piezas copiadas de hIk6: tienen `uhpr` -1 y 6 de vida (mueren solas a los 6 s); para piezas largas (torreta, marca)
  poner `uhpr` 0.
- Modelos de efectos con sólo Birth (EXground de Toys): pieza con índice 0 y `Fnx_Soltar`; con Death (Flare, Bullet,
  muzzleflash): `Fnx_Efe` en dumi. Proyectil que cae: efecto en `Fnx_Dumi` con índice de animación 0 (morro abajo).
- Sonidos traídos en mp3: convertir a WAV 22050 mono s16 con `-bitexact` (determinista) antes de usarlos con `Son_3D`.

- v28y: con 8 técnicas el panel queda lleno (`Hab_Orden[celda*8+k]`); una novena pide fusionar o ampliar el panel.
  Iconos de 8: X = 1487 + 42·(k − 3,5). Proyectil con estela de Toys: efecto del cohete y de la estela en la misma
  dumi; al caer, destruir sólo el efecto del cohete y soltar la dumi tras su Death (la Death es la explosión).
  Modelo que pide una textura ausente: cambiar la ruta en su campo de 260 bytes por una de los MPQ.
- v28z: el tope de 256 grupos ya no obliga al retrato fijo: `retrato_soldado_v28z.cjs` hornea sólo los vértices que
  caben por geoset (los de más error primero) y la pared mete el resto. Personaje sin habla: una sola secuencia (su
  Stand renombrada Portrait, porque el ajuste ignora las que empiezan por "stand") y Hero_Say no la cambia.
  `ver_retratos_v24b.cjs` no anima: para un retrato animado, revisar con `DUMP=dir` (fotograma de más error, exacto
  frente a ajustado). Modelo del MVP mal encuadrado: subirlo por tipo en `Mvp_Sube` (px de 1920×1080, Y hacia abajo).
  Recargas: sólo en el acdn de los puentes del w3a; sus descripciones usan punto decimal ("Recarga 9.75 s") y el
  panel coma (`Hab_L`).
- v29a: un retrato generado de nuevo hereda las rutas de textura del original; si el mapa importó la textura con otro
  nombre (Marine: `war3mapImported\SldRanger.blp`), cambiarla en el propio script y comprobarla en el builder. Con la
  textura ausente el retrato no se ve en absoluto (v28z).
- v29b: para que el retrato de la selección se vea como el del HUD, usar la secuencia Portrait del modelo (la que pone
  el juego), no Stand. Comparar antes las dos con `DUMP` (posición exacta con la cámara del modelo). Objetos que se
  prenden en cadena: una pieza Ink por objeto; al estallar, recorrer `Ink_T` del mismo jugador y fijar `Ink_Fase`/
  `Ink_D` (paso de estallido) en los cercanos, sin quitar piezas fuera de su propio Paso.
- v29c: si el retrato pisa el borde del marco (arma o hombro encima), la pared (`XL`/`YL`) debe ser la abertura
  visible (≈12,1 × 9,4), no 12,9 × 10,2; lo que toca la pared se hornea. En zsh, `for cfg in "a 1 2"; set -- $cfg`
  no separa palabras: probar variantes con `bash -c`.

## Lob y Yetix (v29e): dos personajes a la vez desde otro mapa

- Técnicas 48-62 (Lob 48-54, Yetix 55-62): quitar el salto `x == 48 → 63` de `Tec_FacAb` y las excepciones viejas
  de 58 (`x != 58` en el texto de Rush y en `Rush_TecCartas`). Buscar antes restos que nombren esos números
  (`Tec_Niv[p * 200 + N]`, `Cua_Tex[N]`); Naruto dejó `Rara_Carta` (Tec_A == 57) y `Cua_Tex[85]`, inofensivos.
- Escala horneada (Leon): con `usca` grande los efectos pegados salen enormes. `hornear_escala_v29e.cjs` multiplica
  vértices, pivotes, pistas de traslación, extensiones, colisión, cámara y partículas 2 (velocidad, gravedad, ancho,
  largo, tamaño de segmento); comprueba la pose ×factor. Escribir con `Math.fround` (save compara MDX) y no escalar
  extensiones vacías ±FLT_MAX (el MDL falla con Infinity). Después `usca` 1 y `Pj_Escala` 1.
- Congelar sin tocar el color (las élites tienen tinte): `Cop_Aturdir` + `SetUnitTimeScale` 0 + efecto del juego, en
  una lista propia que devuelve la escala 1. Jefes (`DevJefe`, `DevJefeB`) a la mitad.
- Las piezas Ink que frenan/aturden necesitan el reloj de Cop (`Cop_EstadosTick` sólo corre en `Cop_Tick`): v29e lo
  arranca desde `Ink_Tick` cuando hay estados (también arregla el frenado del Soldado).
- Marcas por disparo: lista propia (unidad, jugador, tipo, cuenta, hora), no `SetUnitUserData`.
- Texturas importadas con nombre ya usado en el mapa (`war3mapImported\dust3.blp`): renombrarlas con prefijo del
  personaje en su campo de 260 bytes. Efectos SD de Reforged (`_hd.w3mod:`) no sirven en 1.27b.
- Retrato sin Portrait (Lobo.mdx): su Stand renombrada; encuadre por `ZM/TX/TY` revisado con `DUMP` + pinta.py.
- v29f: animación por índice: medir antes qué secuencia hace el gesto (rotación del hueso Root por secuencia; el
  pingüino gira en Stand 3, índice 2). Las bajas que alimentan una técnica se enganchan en `Oro_Muerte` (killer < 8);
  no referenciar piezas de Ink por índice entre pasos (`Ink_Quitar` mueve la última): buscar por tipo, jugador y
  posición fija. Funciones llamadas desde la zona de Ink no pueden usar `Ink_Arrancar` (está después de `Ink_Tick`):
  arrancarlo en quien llama. Efectos sólo con Birth o sólo stand (BlizzardTarget, WarStompCaster) se ven enteros con
  `DestroyEffect` al crearlos; ThunderClapCaster no (secuencia "nothing").
- v29g: temblor de cámara de una técnica: no usar `CameraSetEQNoiseForPlayer` (mueve sólo la cámara y el HUD, que son
  piezas en el mundo, se descuadra). Poner `Sacude_Mag[p]` (lo aplica `FollowCamera` a la cámara lógica, de la que se
  proyecta la interfaz) con fin en `Ytx_SacFin[p]`; ver `Ytx_Temblor`. Voces importantes en 2D (`Racha_Sonar`): en 3D
  lejos de la cámara apenas se oyen.

- v29l (Shinigami, celda 8, técnicas 160-166): rangos que hay que ampliar al pasar de 110: `Tec_FacAb` (salto
  111→160 y `exitwhen` al final), `Tec_EsTec`, `Hab_Mostrar` (`exitwhen i > 166`), lista de pasivas de
  `Tec_Aplicar`, área por tier de Q W E R. Los arrays por jugador van con paso 200 (`p * 200 + x`), así que caben
  hasta 199. Voces: índice `Hero_Choice * 3 + momento` y `Hero_StopVoices` hasta 26.
- Daño extra de un personaje: sumarlo dentro de `Her_Dano` (vale para arma y técnicas); así hace la Cosecha.
- Sonidos estéreo (casi todos los de `Sound\Interface`) no suenan en 3D: tocarlos en 2D sólo si la cámara local está
  cerca (`Shi_Son2D`); tomar el sonido de `SonP_Toma` fuera de la rama local.
- Rayos con textura propia: fila nueva en `Splats\LightningData.slk` del mapa (subir `B;Y..`), ver relampago_v29l.py.
- Guardar en `Ink_D` un índice de bloque propio (`Shi_Slot`) cuando la pieza necesita varios enemigos o rayos: no
  guardar enemigos en `Ink_SU` (`Ink_Quitar` les hace `Fnx_Soltar`).
- No deformar terreno en técnicas: GetLocationZ lo usan Missile y GroundCollision.
- Nombre y descripción del mapa con la versión: `nombre_version.py ENTRADA.wts SALIDA.wts vNN[-variante]` en cada
  entrega (desde v29l).

## Pendiente de anotar

Lo que salga al jugar el Fénix y el Invoker (blanco de unidad, tamaños, daño, si `Abun` quita el ataque).
- v29m (Shinigami rehecho): para sustituir el bloque de un personaje ya entregado, cortar desde su marca `// ====… vNN:`
  hasta la función siguiente y rehacerlo; las funciones sin cambios se copian del j (cuidado: una función de cuerpo
  vacío en la normal, como `Shi_Anotar`, empieza ya en `endfunction`). Datos que no se mueven con `Ink_Quitar` no
  pueden guardarse por índice: usar Ink_G (unidad blanco), Ink_SE (efectos que lleva la pieza) o reservas propias
  (rayos `Shi_JL`). Un modelo con sólo Birth vuelve a empezar al terminar: soltarlo antes. Modelos con límite de
  secuencia 0 (Demon Hand): ponerle el de la pose animada.
- v29n (Shinigami): para ajustar un personaje ya rehecho, `pon(nombre, texto)` sustituye una función entera y
  `cambia_en` cambia trozos; una función nueva que otra anterior necesita (Shi_AzulCadena desde Shi_Muerte) se mueve
  delante con su comentario. Estado por unidad que debe sobrevivir a la muerte (maldición) en lista propia con tope,
  vaciada por tiempo o por GetUnitTypeId 0, no por estar muerta: el evento de muerte y la pieza que la lleva la
  consumen. Para no dar dos almas por la misma muerte, el evento cede a la pieza si la unidad está en su grupo.
- v29o: antes de cambiar el modelo de un efecto unido a una unidad que apenas se mueve (almas en órbita), comprobar
  que tiene geosets; un misil sólo de partículas o estela (AvengerMissile) no se ve quieto. PossessionMissile es verde.
- v29q (Lob): mecánica propia por marcas sobre enemigos (sangrado) y contador en el héroe (frenesí) que vuelve
  "desatada" la siguiente técnica. La muerte sólo gasta la marca (no reordena la lista); el barrido del reloj la quita,
  así la lista no cambia mientras se recorre aunque el daño mate. Un golpe que gasta marcas hace primero el daño para
  que la muerte aún las vea. Ink_Arrancar (lo llama la muerte) pone Cop_Fac a 1: guardar el factor en locales antes de
  golpear si luego se crean piezas. Una pieza con Stand sin bucle (LobGarra) se relanza con SetUnitAnimationByIndex
  antes de que acabe para que se vea seguida. Buscar en listas por unidad cuesta: retarget de piezas cada 8 pasos.
- v29r (Lob): `Ink_Nueva` deja `Ink_S = 1`; una pieza que lee Ink_S como estado ("vuelve") debe ponerlo a 0 al
  crearla. Un indicador que nunca baja (zarpazos del Frenesí) se lee como fallo: que decaiga o se vea distinto.
- v29s (Lob): efectos de un solo Birth (explosiones, misiles) como piezas con SetUnitAnimationByIndex 0 y
  Fnx_Soltar; escalarlos así, no con AddSpecialEffect. Caída de un misil: pieza voladora a z y
  SetUnitFlyHeight(u, 0, z / t). Teñir un modelo de partículas: cambiar los colores de PRE2/RIBB (orden RGB
  según el fuego del juego); SetUnitVertexColor sólo tiñe geosets. Piezas creadas dentro de Ink_Tick se añaden al
  final de la lista y no se procesan ese paso (recorrido descendente). Mover piezas sólo dentro del área jugable.
- v29w (Tauren y Cairne rehechos sobre Cop): una mecánica propia que actúa en todas las técnicas se engancha en
  `Cop_Area` con una opción nueva (`Cop_oAire`, se pone a 0 en `Cop_Opc`) o por tipo de héroe (Carga de Cairne,
  `GetUnitTypeId(Game_Hero[p]) == 'h006'`). Las ayudas que llama Cop_Area van delante de `Cop_EstadosTick`; sus listas
  (Kup, Fsv) se avanzan desde allí y entran en la condición de pausa de `Cop_Tick`. Piezas nuevas: tipo libre, rama en
  `Cop_Tick` y función delante de `Cop_T18`. Una pieza que guarda una unidad propia en `Cop_Ob` la quita en
  `Cop_Quitar`. El ruido de cámara (`CameraSetEQNoiseForPlayer`) se limpia cuando acaba el último terremoto (contador).
  Grietas sin deformar terreno: doodad BarrensFissure en pieza `dumi`.
- v29x: nunca usar el ruido nativo de cámara (`CameraSetEQNoiseForPlayer`/`CameraSetSourceNoise`): mueve la cámara real
  y descuadra la interfaz proyectada. Temblor siempre por script: `Sacude_Mag[p]` + `Ytx_SacFin[p]` (Ytx_Temblor o
  Cop_Temblor), que FollowCamera aplica a la cámara lógica junto con la interfaz.
- v29y (maná de la R): sólo la R cuesta maná (100, `amcs` en su puente; recarga 20 s). El controlador es del mismo tipo
  que el personaje (Hmgd, inteligencia 1): máximo = `umpm` + 15 y regeneración = `umpr` + 0,05, así que un personaje
  nuevo lleva `umpm` 85, `umpr` 0,45 y `umpi` 30, y su puente R se añade a la lista de `Man_Hechizo` (v29y.py) y de
  objetos_v29y.py. Las bajas dan maná desde `Man_Baja` (Oro_Muerte); las de las técnicas (`Cop_FU`) no cuentan
  durante la R y 15 s más. RapidPair borra el controlador al quedarse sin vidas o al cambiar de cuerpo: el maná pasa
  por `Man_Val`/`Man_Hay` a `Game_Cuerpo`. Nada llena el maná en el descanso.
- v29y (presentación de jefes): los PresRaza/PresJefe van sin recortar. El recorte de v27u (`mdx_secuencias.py`)
  los dejaba sin verse y no recorta las cajas por secuencia de GEOS. No recortar modelos de unidades visibles sin
  probarlos en el juego.
- v29z (texturas de la interfaz): antes de quitar una textura, comprobar que nada la nombra (j, objetos, modelos y
  skin) y que no la usa un destructible que se crea. Ojo con las familias de id que el j suma ('DT00' + i). Los
  paneles se ven a 300-800 px de pantalla: 512 es lo justo. Para bajar la resolución, medir antes los píxeles
  literales de `Title_Pic`/`Shop_Pic`/`Cua_Pic`. El BLP JPEG no ahorra en el MPQ frente a la paleta, sólo reduce el
  peso sin comprimir.
- v30a (maná y misiles): los personajes son unidades normales (id en minúscula), no héroes. La inteligencia no suma
  maná ni regeneración: poner el valor entero en `umpm`/`umpr` (100 y 0,5). El diagnóstico MissileStats (`-misiles`)
  ya no está en el j: no volver a llamarlo desde el reciclador ni desde Missile.

## v30b: tabla de choques de las balas (02/12/2026)

- `Bala_Clase` redondea el radio hacia arriba a 13 clases, de 6 a 128.
- `Bala_ClaseR(pot)` da el radio con el que se calcula la casilla.
- `Bala_SueloVaciar` vacía suelo, rejilla y tipos de árbol al montar cada escenario, y también al pasar de 150.000
  casillas.
- Una bala con un radio nuevo no necesita tocar la tabla.
- v30c (03/12): Rush a 3 waves con 6 jefes por mapa (`Jefe_Cod`/`Jefe_K`, `JefePres_NB`), 4 mejoras por wave
  (`Ola_Premiar`), pantalla de listos entre mapas (`Lst_*`) y héroes ocultos en el diálogo (`Pj_Ocultar`/`Pj_Aparecer`).
  El j de v30b-motor tiene 66 líneas en `\r\r\n`: normalizar a LF antes de buscar anclas.
- v30d (03/12): charla tras los jefes (`Chr_*`, cuadro 'DCH0'). Un personaje nuevo necesita su nombre y color en
  `NOM`/`COL` de `v30d.py`, su retrato en `Lst_RetId`, sus 3 voces `Hero_NewVoice(celda*3+0..2)` y, si su retrato tiene
  habla, añadirlo a `Chr_Anim`. El texto se escribe por bytes con una máscara de continuación UTF-8 (`Chr_M`).
- v30e (03/12): el cuadro de charla 'DCH0' se recorta de UI\Dialogue\FrameOpenBlue.blp (su alfa viene a 0; el script lo saca por relleno desde el borde).
- v30g (03/12): diálogos de llegada con todos los personajes. Un personaje nuevo necesita: su celda en `NOMBRE`/`VOZ`
  de `dialogo_v30g/guion_v30g.py` y en `COLOR` de `v30g.py`, su retrato en `Dlg_RetId` y, si tiene habla, su secuencia
  en `Dlg_Talk`/`Dlg_Idle`. Los guiones pasan por `story.mjs` (dialogue-system) y luego por `v30g.py`, que reutiliza
  plano/corrige/textos/funciones de `v26m.py`. Límite del juego 1: 8191 prefijos (v30g usa 5168).
- v30h (03/12): zombi «Peruano» (raza 6 k9) por `peruano_v30h.py` (copia retexturada de Zombie.mdx, no toca el del
  juego); rachas por grupos con `Racha_Fijar(i, nombre, sonido, duración)` y `Racha_Opc[t]` (racha i = t*2+o, multibaja
  40+t*2+o); sonidos nuevos en `sonidos/v30h` con `duraciones.tsv` (se registran todos al inicio: nada se crea en local).
  Chat propio (`Chat_Agregar`, `Chat_Aviso`, `Chat_AvisoTodos`): un aviso nuevo del mapa debe ir por `Chat_Aviso` para no
  ser borrado por `ClearTextMessages`. Luz del jefe B en `Luz_JefeUB`/`Luz_JefeFxB`. En `hacer-v30h.sh`, `read -r` para
  rutas con `\` y borrar cada copia intermedia de `mpq add` (83 MB × 60 llenaron /tmp).
- v30i (03/12): misiones del Rush (`Mis_*`, sólo Rush) y maldiciones por jugador (`Mal_Q[p*20+m]`). Un personaje nuevo
  necesita que sus técnicas tengan `Tec_Tecla[x]` ("Q"/"W"/"E"/"R") y `Tec_Puente[x]`: de ahí salen las maldiciones
  Q/W/E/R al 25 % (`Mal_TecF` en `Tec_FacAb`) y la técnica sellada. Un arma nueva entra sola en el sorteo MVP
  (`Arm_MvpD` en `Arm_Calibrar`; el cuchillo, categoría 5, nunca). Al jefe sólo le llega el 20 % de lo que no pase con
  `Arm_DeArma`: el daño de un arma nueva debe marcar `Arm_DeArma` o contará como técnica. Una curación nueva no
  necesita cambios: `Mis_Tic` impide que suba la vida con Sin aliento. Las funciones nuevas van en un bloque antes de
  `HealthBarsUpdate`; las que se llaman desde funciones anteriores a él van por `ExecuteFunc`.
- v30j (03/12): premio de la misión larga (`Lar_*`) y Evo de los enemigos (`Evo_*`), sólo Rush. Un arma nueva recibe
  sola Afilado (`Lar_Afil` en `Arm_Calibrar`), Filo y Golpe de suerte (`Her_Dano`); el robo y la curación del premio
  sólo cuentan con `Arm_DeArma` puesto. Un enemigo nuevo de raza recibe la Evo por su clase (`RazaJ_K` jefe, `RazaE_K`
  élite, el resto común) y su daño extra sale de `Mut_DanoBase`: un tipo sin base en `Sup_Base` no gana daño. Todo lo
  que se dé a una unidad de la wave debe quitarse en `Evo_Quitar` (antes de morir y al caer los 2 jefes). Las funciones
  que usan `Mut_Velocidad`/`Mut_DanoBase` van en un segundo bloque antes de `Mut_Aparece`; `DevJefe_Muere` (anterior)
  llama a `Evo_Fin` por `ExecuteFunc`.
- v30k (03/12): misiones por mapa (`Mis_Plan`/`Mis_Sabor`), objetivos (`Obj_*`), Caza (`Caz_*`), cristales y muestras
  (`Bolsa_K`), sólo Rush. Una unidad nueva que deban golpear las balas necesita su forma en `UnitHitShape__Init`
  (`s__UnitHitShape_register(id, ussc, alto)`): sin ella `UnitHitShape_radius` devuelve -1 y las balas la atraviesan.
  Un enemigo nuevo creado fuera de las oleadas (presa de la Caza, objetivos) no tiene grupo en `DevWave_HT` y no suelta
  cristales; las unidades que llama un jefe nuevo deben ir en el grupo 800 + k para no soltarlos. Una misión nueva
  necesita tipo en `Mis_Clase`/`Mis_Texto`/`Mis_IcoId`, preparación en `Mis_Empezar`, su tick en `Mis_Tic2`, limpieza en
  `Obj_Limpiar` y, si tiene sitio en el mapa, sus posiciones en `Obj_X/Y/On` para los localizadores (`Res_Poner`).
  Ya existía `Mue_Poner` (cola de sonidos de muerte): mirar nombres antes de crear funciones con prefijos cortos.
- v30l (04/12): `UserInterface_ApplySkin` cambia la textura con una orden `grabtree`; una pieza oculta no la cumple y
  se queda con la anterior. Con piezas que se ocultan usar `Ico_Skin` (la muestra en el mismo hilo). Los colores fijos
  de PRE2 y GEOA de un MDX van en rojo-verde-azul (comprobado con efectos del juego); para teñir un efecto con textura
  de color, copiar la textura en gris. Los texttags se parten solos a ~500 px: partir los renglones largos antes
  (`Chat_Partir(s, 62, 0)` a tamaño 0.015).
- v30m (04/12): Evo enemiga 2+2+2+2; conducta 18-40 con `Evo_Hay(c)` y marcas en `Evo_Tab` (10 Manada, 12 Escudo,
  15 Cazador, 16 Sanador, 17 Rabia, 18 Furia, 20 explosión; clave padre 1 = primera wave de cada tipo). `Evo_Muere`
  debe ir antes de `Evo_Quitar` (que vacía la tabla). Vida en % siempre sobre `Bono_Base`. HUD: `EvoH_Oculto` aparta
  cartas, misiones y armas; `EvoH_Esc` escala una pieza de `Arm_Foto`; `Arm_TextoX` pone texto en X propia
  (`Arm_Texto` sigue fija en 150 por el tutorial). Prefijo `ArmC_` ya existía: las tarjetas de armas usan `ArmK_`.
- v30n (04/12): `Ronda_Lanzar`/`Ola_Seguir` son envoltorios que llaman a `Mis_Empezar` y lanzan `…Ya` a los 17 s
  (`Mis_PreT`, `Mis_Previa()` definida antes de `Mis_Tic2`; desde `Lan_Reg` usar el global). `Mis_T0` se rehace al
  empezar la wave. Baraja 17 s (`Premio_T` 17/16,5, `Ola_PremioFin` a 17,1). Iconos de tarjetas a 380 e indicadores a
  330-331 (medidas ×prof/400). Un icono de indicador se cambia con `UserInterface_ApplySkin` sólo cuando ya se ve
  (`Obj_IcoK`). Daño por segundo igualado al final de `Arm_Datos` (cuchillo aparte). Nombres de arma: `Cat_Uno[c]`.
- v30o (04/12): maldiciones en tarjetas propias (`MalC_Hud`, llamada desde `Mis_Hud`). Cristales: `Cri_Tope()`
  7/14/20, `Cri_Sol`/`Cri_Base` por wave, `Cri_Cerrar` quita las bolsas k 0 al final de `Bolsa_Tick`; grupos 1100+ (élites
  del jefe) excluidos en `Bolsa_Muerte`. Resultados Rush: `PuntM_*` (4 cuadros, `Mis_ResTipo/Prog/Meta` guardados en
  `Mis_Fin`), estrellas = cumplidas − 1, `PuntG_Dar` tras `Punt_Preparar` reparte el premio con `PuntG_Jug` (copia de
  `RefP_Jug` con `Her_Cal` forzado = tier − 1) y el del MVP en los huecos 4-5; `PuntX_Hud` lo dibuja desde `Punt_Hud`.
  La calidad de carta `Her_Cal` va de 0 (T1) a 6 (T7).
- v30p (04/12): `Ola_Premiar` es un envoltorio de 5 s (`Ola_Gracia`, que también frena los resultados) sobre
  `Ola_PremiarYa`. En VP, `Ola_Seguir` cruza de tramo antes de `Mis_Empezar` (`Tramo_Antes`: `Tramo_Entrar` no arranca la
  wave y `Ola_SeguirYa` llama a `Fase_Siguiente`). Rachas: `Racha_Anunciar` reusa la tarjeta activa del mismo jugador; el
  tipo 4 entra delante en `Racha_Poner` y corta con `Racha_Callar(Racha_ActSon)`. Portales sustituidos por `Por_Llamar`
  (estado 3 = efecto en el jefe). Texttags de objetivos en `Obj_TxTodo` (desde `Mis_Tic2`). Lo protegido: `Pro_Golpe`
  con `Jefe_Resiste`. Al final de `Arm_Datos` se repite el bucle de v27s (daño de la T1).
- v30q (04/12): los retratos que van sobre la cámara de menús (selección, charla, pantalla de listos) se crean sin
  Langosta; los de la pantalla de listos la llevaban y no se veían. El resultado de la misión agranda la tarjeta de
  la wave (`Mis_FinT`, 4 s) en vez de avisar por el chat. `Chat_Limpiar` repite `ClearTextMessages` 1 s.
- v30r (04/12): en las R, nada de búsquedas ni efectos en cada paso de 0,03 s si no hace falta: golpes de lo que
  avanza cada 2 pasos (sin saltarse a nadie si avanza menos que el diámetro), atracciones y frenados cada 4-5 pasos con
  el paso doble o la duración que cubra el hueco, y como mucho 3 efectos por paso en estampidas. Efectos sobre cada
  unidad congelada sólo en congelaciones largas. Texttags: uno oculto también ocupa uno de los 100; los textos que sólo
  salen a ratos se crean al verse con `TT_Vivo(p, ui, on)` (recupera texto y color de JefeTx). Recuento por cliente en
  el plan (v30r: ~94 en el peor caso con 4 jugadores).
- v30s (04/12): un área que crece (anillos) puede buscar cada 2 pasos si la prueba es de disco; efectos de estado
  periódicos sobre muchas unidades (sangrado) se reparten entre segundos alternos. Pasivas por disparo: siempre con
  recarga propia antes de buscar o crear efectos.
- v30t (04/12): daño de una técnica nueva = presupuesto de su tecla en T6 (Q 2900, W/E 2000, R 5800) por enemigo en
  medio del grupo, ×1,3 a un blanco, ×0,7 área grande o recorrido largo, ×0,6 casi toda la pantalla. Se ajusta con
  `Tec_Base` (factor T6/Base) sin tocar los golpes; no usar `Tec_Base[x]` como daño dentro del código.
- v30u (04/12): guía del modo viaje antes de la selección: 7 páginas de 4 piezas 'DU<p><k>' (BLP 512x256, máximo
  del juego 512x512) a profundidad 390; botones dibujados sobre las celdas 37-39 (clic por Hero_OnHit). Selección 3 min,
  1 min cuando todos salen. En JASS una cadena de array sin asignar es null y `null != ""` es cierto: comprobar con
  StringLength.
- v30v: una pantalla a pantalla completa durante el título va en una escena propia (X 7200): visión propia (la del
  título sólo cubre X ±2400), fondo Fondo_Ver(p, 3, 7200.) y cámara por cliente desde Title_Camera. Las llamadas desde
  funciones anteriores a Cua_Pic van por ExecuteFunc.
- v30w: en la escena de los cuadros, una pieza Cua_Pic grande (780x390) se ve ~2,2 % más pequeña; para juntar piezas pedirlas a ×1,0225.
- v30x: imagen partida en piezas: la textura se repite en los bordes y la unión se mezcla con el borde opuesto (línea oscura); copiar la fila/columna de la unión en el borde opuesto de cada pieza.
- **v30y** (04/12/2026, sobre v30x): guía en 9 piezas por página (4 cuartos a profundidad 300, tiras de 64 px que tapan las uniones a 262/250 y cruce a 230), delante de las celdas de la selección; tamaño medido en la captura (alto pedido ×1,013, ancho ×0,978, y = 5,45 + 0,9633·py, x = px − 6): imagen en y 113-893, botones en (913/1092/1270, 802,7). El borde de cada cuarto en la unión se oscurece 8 px porque el motor repite ~1 % de la textura por cada lado. Sin jugar. v30y 2bc23b40…, v30y-lan b711f127…
- **v30z** (04/12/2026, mapa base v30x, script v30y + v30z): guía con un modelo por página (idea del HD Loading Screen de Softmints, uso libre): GuiaPagina.mdx con 28 superficies planas sin repetición de textura y 7 secuencias «Pagina N» (alfa por GeosetAnim, sin «Stand» para que no se sorteen en reposo), unidad 'uidq' opaca a profundidad 396; páginas con marco dorado y el contenido reducido dentro; pantalla 1500x750 en x 210-1710, y 62-812; botones (916/1085/1253; 743). Sin jugar. v30z 4df39a91…, v30z-lan 39d0eda5…
- **v31a** (04/12/2026, sobre v30z; jugada la v30z: marco y posición bien): «Siguiente» llevaba a la página 7 porque en el MDX una GeosetAnim sin marcas dentro del intervalo de una secuencia cuenta como visible (se apilaban todas); ahora cada página tiene una marca al inicio de las 7 secuencias. La guía crece al abrir y se encoge al terminar (0,3 s, suavizado; Guia_F con reloj de 0,02 s). Sin jugar. v31a 03610860…, v31a-lan 429af734…

### Entrada al mapa con muchos jugadores (v31b)

Todo lo que se hace por jugador al entrar (héroe, cámara y HUD) debe ir en su propio hilo (`ExecuteFunc`). Con 6
jugadores en un solo hilo se pasó el límite de operaciones de JASS en v31a: el sexto quedó sin héroe, el diálogo no se
montó y los clientes se desincronizaron. Al añadir piezas de HUD por jugador, contar con este límite.

## Muchos jugadores: un hilo por jugador (v31b-v31f)

Con 6 jugadores, los bucles por todos los jugadores en un solo hilo pasaban del límite de operaciones (entrada sin
diálogo, desync al empezar la wave). Entrada (`Ent_Jugador`), HUD (`HB_Jugador`, `HB_Comun`) y las funciones pesadas
por jugador (`Cua_Mostrar`, `Cua_Ver`, `Shop_Cerrar`, `Lst_Entrar`, cartas, `Game_Volver`, subidas de mapa) van en
hilos propios. Desde v31g también cada paso de técnica (`X_Paso`, `Cop_Tnn`), del controlador y cada carta o aviso. Al añadir algo que recorra a todos los jugadores o una técnica con paso propio, hacerlo igual. Detalle en la skill de vJASS
(multiplayer-and-handles.md).
