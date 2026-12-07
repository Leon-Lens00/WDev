# Dev Mission v27s: fuera BonusMod y mejoras; vida por actualizaciones

Estado: **plan** (29/11/2026). Base: v27r (`TerrainDev-Titulo-v27r.w3x`, SHA-256 4c4e0a5b…, commit WDev 97ea3c91 y
Release `devmission-v27r`). Nada implementado.

## Pedido de Leon (29/11/2026)

> retiraremos el bonus mod, junto con el ya no habra bonificaciones, ya no habra nada de mejoras, los danos adicionales
> en la tienda sera solo del 1-7% segun el tier, la habilidades escalaran de tier pero ya no en danio, ya que ciertas
> habilidad ganan mas area con los tier y no seria bueno dejarlas, al subir el tier en armas tambien ya no subira de
> dano, solo intervalos y demas parametro que tiene, ahora para subir la vida de los jefes y otra que aumentan segun los
> jugadores ahora sera con las actualizaciones [...] al inicio cuando se detecte los jugadores activos solo se lo va
> subir de nivel a la actualizacion y ya se quedaria ahi ya que no se puede bajar de actualizacion

## Objetivo

1. Quitar BonusMod (`BM_*`, habilidades `(A)a`/`(B)a`/`(E)a`/`(I)a`, sus negativas y `Zx01`) y su precarga `BM_Init`.
2. Quitar las mejoras y bonificaciones del héroe (cartas de héroe, Vitalidad, armadura, regeneración, evasión `SpE`,
   robo de vida `SpV`, Zancada, refuerzo +10 de vida, curaciones de vida máxima, mejoras al revivir).
3. Tienda: el daño adicional pasa a 1 %–7 % según el tier (T1 1 % … T7 7 %).
4. Técnicas: siguen subiendo de tier (área, alcance, número, duración…), pero el daño no sube con el tier.
5. Armas: el tier sube cadencia, cargador, recarga y demás parámetros, no el daño.
6. Vida de jefes y demás unidades que crecen por jugadores: con una actualización de Warcraft (efecto
   *Hit Point Bonus (%)*, `rhpx`), subida de nivel una vez al detectar los jugadores activos y fija después.

## Lo que hay ahora (v27r, comprobado en el j)

### BonusMod: dónde se usa

| Función | Qué hace con BonusMod | Qué pasa en v27s |
|---|---|---|
| `Mut_Aparece` | vida por tier de Rush (`Vida_TierF` × 9,22 jefe / 1,5 élite), por jugadores (`Jefe_JugF`), jefe base (`Jefe_VidaBase`), por mapa en normal (0,65), comunes `Vida_ComunR`, −30 %; armadura, daño y vel. ataque de mutaciones | **por decidir** (ver preguntas 1-3) |
| `Mut_Vida` | mutaciones de vida | por decidir (pregunta 3) |
| `Sup_Dar` / `Sup_Quitar` | súper élite: vida, daño, estadística | por decidir (pregunta 3) |
| `DevJefe_Mirar` | vel. ataque del jefe con cuadros activos | por decidir (pregunta 3) |
| `Her_Aplicar`, `Her_SubirCarta`, `Car_HerAplicar` | cartas del héroe: vida, armadura, regeneración; restas −25 %/−20 % | fuera |
| `Game_Cuerpo` | reaplica `Her_CVida`/`Her_CArm`/`Her_CReg` al revivir | fuera |
| `Ref_Dar` | +10 de vida al héroe con el refuerzo | fuera |
| `Cur_Coger` | +1 de vida máxima al coger curación | fuera |
| `Son_Init` | ajuste de vida de una unidad al iniciar (por revisar qué unidad es) | revisar |

Fuera de BonusMod también son mejoras: evasión `SpE0`-`SpE9`, robo de vida `SpV`, Zancada (`GroundMotion_speed`).

### Daño por tier

- Técnicas: `Tec_FacAb` y `Gk_TDano` multiplican por `Tec_Curva[t]` (o `Tec_T6/Tec_Base`), por `1 + 0,3 (nivel − 1)`
  y por `Rush_Fac` (`(1 + Rush_TDano) (1 + 0,3 (Rush_TNiv − 1))`). El área va aparte en `Cop_AFac`
  (`1 + Rush_TArea`): se conserva.
- Armas: `Arm_Dano[]` por índice de arma × 7 tiers (114, 182, 292, 467, 747, 1195… para la primera). Se dejaría el
  daño de T1 en los siete tiers de cada arma.
- Tienda Rush (3+3 con bonos T1-T7): `Rush_TDano` / `Rush_TArea`; el bono de daño pasa a 0,01 × tier.

### Actualizaciones en 1.27b (UpgradeMetaData.slk del juego)

- Efecto `rhpx` = *Hit Point Bonus (%)*; `rhpo` = vida fija (memoria: suma fijo). Cada efecto tiene base y
  incremento por nivel (`gba1`/`gmo1`, 0-99999); hasta 4 efectos por actualización.
- Niveles máximos (`glvl`): 1-100.
- Se aplican **por jugador dueño** y sólo a los tipos de unidad que tienen la actualización en su lista de
  actualizaciones usadas. Desde JASS: `SetPlayerTechResearched(Player(o), 'R…', nivel)` en cada dueño enemigo (8-13).
- No se pueden bajar (lo dice Leon; coincide con el motor).

## Problemas que cambian el diseño

1. **La actualización es por tipo de unidad y dueño, no por unidad.** Los dueños 8-13 llevan a la vez comunes,
   élites y jefes. Y una élite puede salir como jefe (`IsWaveEventBoss()` con `RazaE_K`): mismo tipo, distinta vida.
   Para dar % distinto a jefe, élite y común hace falta: (a) una actualización por clase en los tipos de esa clase, y
   (b) un tipo aparte (copia) para la élite que sale de jefe, o un dueño propio para los jefes.
2. **Vida que varía por unidad** no cabe en una actualización: comunes con doble vida (mitad de ellos, v23h),
   comunes a media vida (v27b), mutaciones de vida, súper élite, Curtidos. O se fijan por tipo en los datos de objeto
   o se pierden.
3. **Crecimiento por mapa y wave** (Rush: tier del mapa hasta ×19,83, jefe +100 por wave; normal +65 % por mapa): con
   las armas sin subir de daño, la vida tampoco debería seguir el tier de las armas. Si se quiere algún crecimiento,
   la actualización puede **subir** de nivel al cambiar de mapa (nunca bajar).
4. **Rango:** con 100 niveles y un incremento fijo, el % máximo es 100 × incremento. Bastan pocos niveles si sólo se
   cubren jugadores (+35 % por jugador extra: 7 niveles de 35 %).
5. **Jugador que sale a mitad:** la vida ya subida se queda (no baja). Hoy tampoco se recalcula; queda igual.
6. **Qué queda de progresión del héroe** si no hay mejoras: sólo los tiers de armas (cadencia, cargador…) y de
   técnicas (área…), y el 1-7 % de la tienda. Paneles de cartas, Mutación Evo, premios de 4 mejoras al matar jefe,
   Refuerzo de mejoras (golem ESC 2+2 cartas), pulls de Victoria: hay que decidir qué hacen ahora.

## Fases propuestas

1. **Decisiones** (preguntas abajo). Sin ellas no se puede fijar la fase 3.
2. **Prueba aislada de la actualización** (`v27s-actualizacion-prueba`): una actualización `rhpx` en un tipo común y en
   un jefe, dueño 8, nivel subido al empezar y al pasar de mapa; registrar vida máxima y actual antes y después
   (¿sube también la vida actual?, ¿afecta a las ya vivas?, ¿se ve mensaje de investigación?).
3. **Objetos** (`objetos_v27s.py`): actualizaciones por clase (`rhpx`, niveles necesarios), lista de actualizaciones
   usadas en todos los tipos enemigos (comunes, élites, jefes, portales, refuerzos de todas las razas), copia de tipo
   para la élite-jefe si se elige esa vía. Quitar `(A)a`… y `Zx01` del w3a sólo cuando nada los use.
4. **Script** (`v27s.py`):
   - `Vidas_Detectar`/inicio de partida: contar jugadores activos y `SetPlayerTechResearched` en los dueños 8-13.
   - `Mut_Aparece`: fuera los `BM_*`; vida sólo por objeto + actualización.
   - Héroe: fuera `Her_*`/`Car_HerAplicar`/`Ref_Dar`/`Cur_Coger` (vida), `SpE`, `SpV`, Zancada; paneles según decisión.
   - Técnicas: `Tec_FacAb`, `Gk_TDano`, `Rush_Fac` sin `Tec_Curva`/`0,3 × nivel` en el daño; `Cop_AFac` igual.
   - Armas: `Arm_Dano` igual a T1 en sus siete tiers.
   - Tienda: `Rush_TDano` = 0,01 × tier.
   - Fuera `BM_Init` (menos precarga) cuando no quede consumidor.
5. **Variantes y entrega** como siempre (base, intro-original, prueba, lan, jugadores, jugadores-registro); LAN de 4
   para comprobar la vida por jugadores.

## Comprobaciones previstas

- pJASS en las seis variantes; reextracción del j, w3u, w3a, w3q y `mpq verify`.
- Búsqueda en el j: ninguna llamada `BM_`, `'Zx01'`, `'SpE0'`, `'SpV`, `Her_CVida` fuera de comentarios.
- Prueba de la fase 2 con registro (vida máxima por clase con 1, 2 y 4 jugadores).
- LAN de 4 (jugadores-registro): vida del jefe = base × (1 + 0,35 × 3) y comunes/élites según decisión.

## Decisiones de Leon (29/11/2026, segunda respuesta)

> ya no habra mejoras de enemigos, retiraremos todas las mutaciones. como la vidad ahora se mantendra la misma en todos
> los mapas [...] las mejoras de nivel y otros se queda con el mismo danio, hasta en las armas, solo se podran subir con
> el pull que sube un ligero 1-7% adicional y con suerte / como tenemos actualmente la vida de los jefes crecera por
> jugador, y de elites sube creo tomando unas parte del boss

- **Mutaciones fuera** (Mutación Evo, súper élite, jefe con cuadros, mutaciones de vida/armadura/daño/vel. ataque).
  Con eso BonusMod no queda con ningún consumidor y sale entero (pregunta 3 resuelta).
- **Vida igual en todos los mapas**: fuera `Vida_TierF`, el +65 % por mapa y la subida por mapa en normal
  (pregunta 2 resuelta). Nada sube la actualización al cambiar de mapa.
- **Daño fijo** en armas y técnicas de todos los tiers; la única subida de daño es el pull de 1-7 % (con suerte).
- **Jefes: +35 % por jugador extra**, como ahora (`Jefe_JugF`), pasado a actualización `rhpx` de 35 % por nivel,
  nivel = jugadores activos − 1, una vez al empezar.

### Hecho comprobado en v27r sobre las élites (corrige la suposición)

La vida de élite **no** sale del jefe ni sube por jugadores: es `Vida_Elite(t)` = 6 × la vida del común más duro de
las tandas 0..t−1, y en Rush ×1,5 (`Mut_Aparece`, g == 1). Sólo los jefes (`g == 0 and RazaJ_K(id) >= 0`) tienen el
factor por jugadores.

### Cómo queda la vida sin BonusMod (propuesta)

Como la vida ya no cambia por mapa, la vida final de cada tipo se puede escribir directamente en su dato de objeto
(w3u `uhpm`), con los valores que hoy tiene en el mapa 1 de Rush:
- jefes: tipo por índice k ya distinto (`RazaJ_K`), vida = `Jefe_VidaBase()` de su tanda × 9,22 × 0,7 (−30 % Rush);
- élites: `Vida_Elite(t)` × 1,5 por tipo de élite;
- comunes: `Vida_ComunR` (1,25 × `Vida_Comun(k)`; los de llamada/portal con la de su wave).
La única actualización sería la de jugadores en los tipos de jefe. Hay que calcular la tabla exacta con el j y los w3u
de v27r antes de escribirla.

## Decisiones de Leon (29/11/2026, tercera respuesta)

- **Élites: ×10 la vida del común** (antes 6 × el común más duro × 1,5). Sin subida por jugadores (no la pidió).
- **Refuerzos (llamadas del jefe) y portales: las mismas unidades de la wave** (hoy los portales traen tipos de otros
  mapas con `Por_K`/`Por_Tipo`, y las llamadas toman la vida de su wave). Con eso su vida es la de su tipo, como los
  demás comunes.
- **Mejoras: sólo dos, para todas las habilidades a la vez** (armas y técnicas), acumulables, del mismo pull que la
  tienda:
  - **Daño a todas las habilidades**: +1 % … +7 % según el tier de la carta (T1-T7).
  - **Área a todas las habilidades**: +2 % … +14 % según el tier (el doble).
- **Tiers siguen**: subir tier de arma, arma nueva y tier de técnicas, con el mismo daño en todos los tiers; sólo
  cambian los demás parámetros de cada tier (cadencia, cargador, recarga, área…).
- **Fuera**: premio de mejoras al matar jefe y Refuerzo de mejoras del golem (ESC 2+2).
- **Pulls al terminar la wave: 5** (antes 3), para armas y habilidades.
- **Pantalla final de la wave**: sin cuadros de mejoras; sólo lo del jugador: nuevo tier de su arma, arma nueva,
  técnicas que subieron de tier.

## Decisiones de Leon (29/11/2026, cuarta respuesta; corrige la tercera donde choca)

- **Portales: siguen trayendo unidades de otros mapas** (se queda `Por_K`/`Por_Tipo`). Las llamadas del jefe, las de
  su wave.
- **Élites**: son la versión de su propio común (tipo aparte, más grande, más vida y daño): **vida = 10 × la de su
  común**. Sin subida por jugadores.
- **Élite que sale como jefe en la wave 1 → pasa a ser un jefe** (tipo de jefe, con su vida y la actualización por
  jugadores).
- **Pulls al terminar la wave: 5, y sólo salen las dos mejoras de cada tipo**, acumulables, % por tier de la carta:
  - Armas (a todas): **daño +1…7 %** y **sobrecarga +1…7 %** (tiempo hasta la sobrecarga).
  - Técnicas (a todas): **daño +1…7 %** y **área +2…14 %**.
- **Sobrecarga base: 7 s** (hoy 13 s: `Sob_Calor` en v27r suma `1 / (13 (1 + Sob_Mej))` por disparo-segundo).
- **Vida del héroe: 150** (hoy 90, también el controlador, que copia la vida máxima del héroe).
- **Ataque de todas las unidades enemigas por revisar**: hay jefes que pegan como un común y comunes con muy poco daño.

## Daño enemigo con 150 de vida del héroe (propuesta, 30/11/2026)

Datos de v27r (w3u reextraído; las nueve razas repiten las mismas cifras por índice k). El héroe (h005, h006, hIvb)
tiene 90 de vida y 0 de armadura; ataque normal contra armadura normal al 100 % (war3mapMisc). Hoy los comunes hacen
2,0-12,2 por segundo, las élites 1,6-18,5 y los jefes 4,4-29,6: el jefe 2 (Warlock, 4,4/s) pega como un común.

Regla propuesta (golpe medio = base + (caras + 1) / 2, cadencias sin cambios):
- comunes: 6-16 por golpe según su papel (un común solo mata al héroe en 15-40 s);
- élites: el doble del golpe de su común;
- jefes: 18 + 2k por golpe (20-36), siempre por encima del común más fuerte (un jefe solo: 6-10 s).

| k | vida común | daño/s hoy | golpe común | daño/s común | golpe élite | daño/s élite | común solo mata en |
|---|---|---|---|---|---|---|---|
| 0 | 120 | 4.1 | 6 | 4.4 | 12 | 8.9 | 34 s |
| 1 | 100 | 4.1 | 6 | 4.4 | 12 | 8.9 | 34 s |
| 2 | 100 | 2.2 | 6 | 3.8 | 12 | 7.5 | 40 s |
| 3 | 210 | 5.6 | 8 | 5.9 | 16 | 11.9 | 25 s |
| 4 | 160 | 2.5 | 8 | 4.4 | 16 | 8.9 | 34 s |
| 5 | 200 | 2.5 | 8 | 4.4 | 16 | 8.9 | 34 s |
| 6 | 380 | 5.9 | 10 | 7.4 | 20 | 14.8 | 20 s |
| 7 | 150 | 2.0 | 8 | 4.6 | 16 | 9.1 | 33 s |
| 8 | 620 | 7.4 | 12 | 8.9 | 24 | 17.8 | 17 s |
| 9 | 1200 | 12.2 | 16 | 11.9 | 32 | 23.7 | 13 s |

| jefe k | daño/s hoy | golpe | daño/s | solo mata en |
|---|---|---|---|---|
| 1 | 9.6 | 20 | 14.8 | 10 s |
| 2 | 4.4 | 22 | 13.8 | 11 s |
| 3 | 12.6 | 24 | 17.8 | 8 s |
| 4 | 6.1 | 26 | 14.4 | 10 s |
| 5 | 6.1 | 28 | 15.6 | 10 s |
| 6 | 13.7 | 30 | 22.2 | 7 s |
| 7 | 5.1 | 32 | 18.3 | 8 s |
| 8 | 17.4 | 34 | 25.2 | 6 s |
| 9 | 29.6 | 36 | 26.7 | 6 s |

- Las élites ya **no sueltan la runa** de +1 de vida máxima (`Cur_Coger`).

## Decisiones de Leon (30/11/2026)

- Rush no tiene tienda de compras: sólo los 5 pulls (como está ahora la pantalla de pulls).
- Subir tier de armas y demás mediante tienda: para otro modo, no para Rush.

## Decisiones de Leon (30/11/2026, segunda)

- **Tiers entre mapas como ahora** (armas y técnicas), pero sin subir daño: las técnicas mejoran en área u otros
  parámetros. **Las técnicas que hoy sólo suben daño por tier necesitan una mejora nueva por tier** (área, número,
  duración, alcance…): hay que inventariarlas (fase nueva 1b).
- **Tabla de daño enemigo +50 %** sobre la propuesta (sustituida abajo por la de +35 % más):

| k | golpe común | daño/s | común solo mata en | golpe élite | daño/s élite | golpe jefe | daño/s jefe | jefe solo mata en |
|---|---|---|---|---|---|---|---|---|
| 0 | 9 | 6.7 | 23 s | 18 | 13.3 | – | – | – |
| 1 | 9 | 6.7 | 23 s | 18 | 13.3 | 30 | 22.2 | 7 s |
| 2 | 9 | 5.6 | 27 s | 18 | 11.2 | 33 | 20.6 | 7 s |
| 3 | 12 | 8.9 | 17 s | 24 | 17.8 | 36 | 26.7 | 6 s |
| 4 | 12 | 6.7 | 23 s | 24 | 13.3 | 39 | 21.7 | 7 s |
| 5 | 12 | 6.7 | 23 s | 24 | 13.3 | 42 | 23.3 | 6 s |
| 6 | 15 | 11.1 | 14 s | 30 | 22.2 | 45 | 33.3 | 5 s |
| 7 | 12 | 6.9 | 22 s | 24 | 13.7 | 48 | 27.4 | 5 s |
| 8 | 18 | 13.3 | 11 s | 36 | 26.7 | 51 | 37.8 | 4 s |
| 9 | 24 | 17.8 | 8 s | 48 | 35.6 | 54 | 40.0 | 4 s |

Se escribe en el w3u (`ua1b` base y `ua1s` caras, `ua1d` 1) de los tipos zc/ze/zj y nc/ne/nj de todas las razas,
con el golpe medio = base + (caras + 1) / 2 y las caras actuales.

## Decisiones de Leon (30/11/2026, tercera): daño enemigo +35 % sobre la tabla anterior (regla final)

| k | golpe común | daño/s | común solo mata en | golpe élite | daño/s élite | golpe jefe | daño/s jefe | jefe solo mata en |
|---|---|---|---|---|---|---|---|---|
| 0 | 12 | 8.9 | 17 s | 24 | 17.8 | – | – | – |
| 1 | 12 | 8.9 | 17 s | 24 | 17.8 | 40 | 29.6 | 5.1 s |
| 2 | 12 | 7.5 | 20 s | 24 | 15.0 | 45 | 28.1 | 5.3 s |
| 3 | 16 | 11.9 | 13 s | 32 | 23.7 | 49 | 36.3 | 4.1 s |
| 4 | 16 | 8.9 | 17 s | 32 | 17.8 | 53 | 29.4 | 5.1 s |
| 5 | 16 | 8.9 | 17 s | 32 | 17.8 | 57 | 31.7 | 4.7 s |
| 6 | 20 | 14.8 | 10 s | 40 | 29.6 | 61 | 45.2 | 3.3 s |
| 7 | 16 | 9.1 | 16 s | 32 | 18.3 | 65 | 37.1 | 4.0 s |
| 8 | 24 | 17.8 | 8 s | 48 | 35.6 | 69 | 51.1 | 2.9 s |
| 9 | 32 | 23.7 | 6 s | 64 | 47.4 | 73 | 54.1 | 2.8 s |

## Fase 1b: inventario de tiers de técnicas

Para cada técnica (Tauren, Cairne, Ivan y las de las cartas del héroe en Rush): qué cambia de T1 a T7 además del daño
(`Tec_Curva`, `Tec_T6/Tec_Base`, `Rush_TArea`, código propio como `Ivn_Tier`). Las que sólo cambian daño reciben una
propuesta de mejora por tier para que Leon la apruebe antes de implementarla.

## Preguntas que quedan

Ninguna de diseño general. Fase 1b hecha en v27s (ver abajo): Leon pidió añadirlas sin esperar aprobación.

## Implementado en v27s (30/11/2026)

Leon: "adelante con la implementacion completa". Fuentes: `scripts/v27s.py`, `scripts/objetos_v27s.py`,
`scripts/hacer-v27s.sh` (base v27r, sumas comprobadas). Cambian j, w3u y w3q en las seis variantes.

- Enemigos: `Cua_Activa` siempre 0 (Mut_Subir/Mut_Purgar), `Mut_Aparece` vacía (sin BonusMod, vida por mapa/tanda,
  -30 % Rush ni Jefe_JugF), súper élite apagada (Sup_Tick), élites sin las 'ALh*'. Sin llamada a Rush_Mutaciones.
- Vida en el w3u, igual en todos los mapas (la del mapa 1 de Rush en v27r):
  comunes k0-9 450/413/450/675/638/788/1125/750/1425/1800; élites ×10 (4500 … 18000);
  jefes 17271 (k0-1), 17916 (2-3), 18562 (4-5), 19207 (6-7), 19853 (8-9).
- Jefes por jugadores: 'Rdjv' rhpo 0,35 base y mod, 7 niveles; DevJefe_Mejora la investiga en los dueños 8-13 con
  jugadores - 1 niveles (sólo sube).
- Jefe de la wave 1: tipo nuevo 'zj' r 0 por raza (copia de su élite, escala 4, armadura 4, 'Rdjv'); RazaJ_K acepta
  k 0; salto, barra y precarga también para él.
- Daño medio por golpe (1d3): tabla final de arriba; jefe k0 36. Héroes 'Hmgd' de 90 → 150 (12 tipos).
- Héroe sin mejoras: fuera Rush_HerSubir, Premio_Dar (todos los modos), Ref_Empezar y la runa de +1 vida (las élites
  sueltan sólo 2 runas de curación).
- Pulls 5 + 5 (MVP +1). Cartas a todas: armas daño 1-7 % y refrigeración 1-7 %; técnicas daño 1-7 % y área 2-14 %
  (casillas 40-199, valen también para técnicas que lleguen después). Textos nuevos en Rush_CarDes.
- Sobrecarga 7 s (Sob_Calor). Armas: Arm_Dano de cada tier = el de la T1 de su categoría. Técnicas: Tec_Curva toda
  a 0,25 (T1), Rush_Fac sin +30 % por nivel, Disparo encantado sin +15 % por tier.
- Pantalla al cambiar de mapa: directo a "Tus mejoras" (sin páginas de jefe, élites y comunes).
- Registro (prueba, lan, jugadores-registro): `jefe sale tipo= vida= rdjv= jug=` al salir cada jefe.

### Fase 1b: lo añadido

Con tier ya subían algo distinto del daño: Bombardeo (radios), Tótem arrojado (frecuencia), Lanzar roca (aturdir,
velocidad), Estampida y Tótem del trueno (rayos), Espíritu ancestral (velocidad), Ivan Chispa/Lightning Avenger
(saltos), Boreas (radio), Energy Shield (recarga), Fénix (fénix), Disparo encantado y Réplica (radio, aturdir).
Sólo daño, ahora con mejora nueva: Embestida espiritual, Marca ancestral, Grieta ancestral y Twilight's Eve
(+10 % de área por tier, por Cop_AFac); Espíritus guardianes (3 espíritus en T1, uno más cada 2 tiers: 6 en T7).
No comprobado que Marca ancestral use el área de la copia (si no, su mejora no se nota).

### Estado

Validated (pJASS en las seis, reextracción por hash de j/w3u/w3q, `mpq verify`). Sin jugar. Pendiente: partida
propia o LAN y evaluar `jefe sale` (vida 17271 × (1 + 0,35 (J - 1)) en la wave 1).
Quedan sin tocar: BonusMod (sigue en el mapa para el modo normal y Ctrl_Vida), textos de técnicas que citan daño por
tier (mostrarán el mismo número) y la vida del modo normal (usa la misma del w3u).

## v27t (30/11/2026), sobre v27s

Leon: "restauracion de sobrecarga al llegar a tope sera de 5 segundos, y la sobrecarga a fuego continuo subir a 10,
elites su vida respecto al comun bajar de x10 a x6, vidas de jefe reducir un 35%".
- Sobrecarga: tope a los 10 s de fuego continuo; bloqueada en el tope, se vacía en 5 s (sin tope, 12 s como antes).
- Élites ×6 de su común (2700 … 10800); jefes -35 % (11226 k0-1 … 12904 k8-9), +35 % por jugador con 'Rdjv' igual.
Fuentes `scripts/v27t.py`, `objetos_v27t.py`, `hacer-v27t.sh`. Validated (pJASS, reextracción, verify); sin jugar.
