# Dev Mission: Rush Mode (desde v25f)

Pedido de Leon del 26/11/2026, tras analizar el premio del jefe (v25e). Base: `v25e` (j 7107f416…). Objetivo
Warcraft III Classic 1.27b, JASS. Carpeta `Proyect/work/titulo-devmission-20261026/` (`$M`).

## Decisiones de Leon

- **Rush Mode** es un modo aparte, pero el predeterminado para probarlo. El modo actual se conserva detrás de un
  interruptor (`Rush_Modo`).
- **Un mapa = una oleada de 10 tandas seguidas**, sin la pausa de la mitad (antes 2 oleadas de 5 por mapa).
- **Jefes con −30 % de vida.**
- **Mutaciones sólo a su categoría:** las de comunes ya no dan el 35 % a élites y jefe, y las de élite ya no dan
  el 50 % al jefe. Hay que corregir los textos ("Comunes, élites y jefe…").
- **Mutaciones y mejoras del jugador automáticas:** al terminar el mapa 1 se aprenden todas a nivel 1, y al
  terminar el mapa 2 suben todas a nivel 2. No hay sorteo ni resultados de la Mutación Evo.
- **Las mejoras del jugador** (Vitalidad, Zancada, Defensa…) pasan a 7 niveles para seguir esa regla.
- **Armas:** empiezan en T1 y ya están en T2 al empezar el mapa 2. Este salto ya está hecho: `Etapa_Subir` llama a
  `Arm_AlDia`. Se quitan las cartas de mejora de armas.
- **Técnicas:** suben solas a T2 al empezar el mapa 2, como las armas. Hoy sólo se desbloquean y no suben (fallo
  que vio Leon). Las técnicas que no tienen tiers pasan a 7.
- **Tienda al acabar el mapa:**
  - Hay 3 selecciones de Armas y 3 de Habilidades.
  - Los botones de comprar pulls quedan desactivados. El MVP gana una selección más de cada.
  - En Armas sólo salen bonificaciones infinitas para un arma que ya tengas: daño, o cartucho y cargador.
  - En Habilidades sólo salen bonificaciones infinitas para una técnica: daño o área.
  - Cada selección es una mano de **5 cartas** (añadido por Leon el 26/11).
  - Cada bonificación tiene un tier de T1 a T7. Valores corregidos por Leon el 26/11, que sustituyen a la primera
    respuesta (+1 % a +7 %):
    - **Armas:** daño de +2 % en T1 a +14 % en T7 (corrección de Leon: con el ×2 el máximo es +14 %, no +12 %), o
      cartucho adicional en la misma escala.
    - **Habilidades:** área y daño sobre su base, hasta +14 % en el tier más raro.
    - Escala: 2, 4, 6, 8, 10, 12 y 14 % (T1..T7).
  - La suerte del tier depende también de la puntuación de la oleada (estrellas de los resultados).
  - Estas bonificaciones salen sin importar el mapa.
- **Arma nueva:** sale al azar, ya elegida al acabar el mapa y subida al tier de ese mapa.
- **Antes de la tienda**, cuatro pantallas, cada una con un botón **Entendido** abajo en el centro: las mejoras que
  ganó el jefe, después las de las élites, después las de los comunes y por último las del jugador. De ahí se pasa
  a la tienda. Cada pantalla lista todas las mejoras con su texto.
- **Resultados (MVP)** un 50 % más rápidos.
- **Al acabar el tiempo de tienda**, la pantalla se oscurece y se pasa al mapa siguiente.

## Fases

| Fase | Versión | Contenido |
|---|---|---|
| 1 | v25f | `Rush_Modo`; 10 tandas por mapa; jefes ×0,7; mutaciones sólo en su categoría y con textos corregidos; mutaciones automáticas al nivel del mapa (sin sorteo ni panel Evo); técnicas suben de tier al empezar el mapa; MVP un 50 % más rápido. |
| 2 | v25g | Pantallas informativas (jefe → élites → comunes → jugador) con Entendido sincronizado, antes de la tienda. |
| 3 | v25g | Tienda Rush: 3+3 selecciones con bonificaciones infinitas T1–T7, pulls comprados desactivados, +1+1 al MVP, arma nueva al azar al tier del mapa, oscurecer y pasar de mapa al acabar el tiempo. |
| 4 | v25g | Mejoras del jugador a 7 niveles y aprendidas al acabar cada mapa; técnicas sin tiers adaptadas a 7. |

Las fases 2 a 4 se entregaron juntas en v25g (Leon pidió implementar las fases del plan).

## Consumidores que hay que revisar

- **`Ronda_Paso` y `Ronda_Numero`:** tandas, refuerzos 2, 3, 5, 6 y 8, tope por fase, jefes por oleada,
  `DevWave_Entrada` y `k0`.
- **Flujo del final de mapa:** `Ronda_AlTerminar` → `Punt_Esperar`/`Punt_Tick` → `Ronda_DescansoEmpezar` →
  `Ronda_Cuenta` → `Cua_MuestraFin` → `Ronda_Siguiente`/`Etapa_Empezar`.
- **Mutaciones:**
  - `Mut_Aparece`, donde se aplica el 35 % / 50 % cruzado (v23g);
  - los efectos de muerte de Estallido (141) y Último aliento (7);
  - `Cua_Sortear`;
  - `Etapa_Subir`, que hoy sube las de nivel 1 a nivel 2;
  - `Mut_DesN`, con los textos.
- **Técnicas:** `Tec_Puede`, `Tec_Niv` y `Tec_Aplicar`.

## Decisiones cerradas (26/11)

- **Premio del jefe** (v25d): sigue apagado en Rush (Leon).
- **Oro y munición del golem:** se quitan en Rush (Leon), hecho en v25i. El golem sigue porque es la entrada a la
  tienda de cartas.

## Estado

- 26/11: plan escrito.
- 26/11: **fase 1 hecha, v25f** (`scripts/v25f.py`, `prueba_v25f.py`, `hacer-v25f.sh`). Validated: pJASS correcto,
  reextracción por hash y `mpq verify`; sólo cambia `war3map.j`. Sin jugar.
  - Con 10 tandas, `Ronda_Numero` vale 10 todo el mapa. Por eso la vida de las élites, Corona y las explosiones usan
    la tanda en curso (`Rush_Tanda`, 1..10).
  - Las técnicas suben al cerrar el mapa, en `Etapa_Subir`, como las armas.
  - El premio del jefe (v25d) sigue en 2+2. Con 10 jefes por mapa son 20+20, y las cartas de armas desaparecen en
    la fase 3: hay que decidir qué da.
  - SHA-256: v25f 05916a76…, intro 4c35d956…, prueba db8f391f… Registro `lat/v25f-1.txt` ("rush mut", "rush tec",
    "jefe vida").
- 26/11: **fases 2, 3 y 4 hechas, v25g** (`scripts/v25g.py`, `prueba_v25g.py`, `hacer-v25g.sh`). Validated: pJASS
  correcto en las tres variantes, dos pasadas iguales, reextracción por hash y `mpq verify`; sólo cambia `war3map.j`.
  Sin jugar.
  - **Pantallas** (`Cua_Modo` 5): al abrir la tienda, Jefe → Élites → Comunes → Tus mejoras, con Entendido en el
    botón de compra del medio (trackable 51). Hasta 8 bloques de texto en 4 columnas, tamaño 0,019, 11 renglones
    por bloque. Esc cierra la tienda; al volver sigue en la pantalla donde se quedó.
  - **Cartas** 151 Potencia, 152 Cargador extra (no cuerpo a cuerpo; también reserva y +1 bala mínimo), 153 Poder y
    154 Amplitud. Tier por `Her_TiraCalBruto` (suerte, Trébol y estrellas). Manos en `Rush_ArmCartas` y
    `Rush_TecCartas`; efecto en `Rush_Efecto`. No van al panel de mejoras: se ven en la pantalla del jugador.
  - **Selecciones:** 3 de Armas y 3 de Habilidades (+1 de cada al MVP), sin pulls guardados, first blood, victoria ni
    rachas. Las que no se eligen antes de que acabe el descanso se pierden.
  - **Pulls comprados:** botones en gris y sin efecto.
  - **Premio del jefe** (v25d): no se da en Rush (decisión mía, a confirmar con Leon).
  - **Al cerrar el mapa N:**
    - arma nueva al azar entre las que no tienes, al tier del mapa;
    - Vitalidad, Zancada, Regeneración, Defensa, Vampirismo, Segundo aliento y Trébol al nivel N (Ahorro e Impulso
      quedan fuera porque el oro ya no se usa y la carga de dash no tiene niveles);
    - técnicas con tiers hasta T7 (`Tec_Curva[7]` = 1,25; topes de 6 subidos a 7);
    - las técnicas sin tiers suben un nivel Rush (+30 % de daño por nivel) hasta 7.
  - **Cobertura de las técnicas:**
    - el daño extra pasa por `Gk_TDano` y `Tec_FacAb`;
    - el área pasa por `Fz_Area` y `Cop_Area` (`Cop_AFac` se guarda por copia junto a `Cop_Fac`);
    - las técnicas GUI de D.O.N que enumeran por su cuenta no cambian de área, ni de daño si no pasan por esas dos
      funciones.
  - SHA-256: v25g 0a33027a…, intro 902c50b6…, prueba 4937460a… Registro `lat/v25g-1.txt` (líneas "rush ...").
- 26/11: **v25h**, revisión estática de v25g (`scripts/v25h.py`, `prueba_v25h.py`, `hacer-v25h.sh`).
  - Flujos revisados sin fallos:
    - las pantallas (ocultar y volver al modo 0, Entendido);
    - Refrescar en las dos barajas;
    - las manos guardadas, que se descartan;
    - `Ronda_Pasadas` y `Arm_Req`;
    - `Cua_Sortear` (paso 3).
  - Único cambio: los textos de la pantalla de inicio en Rush. Antes decían "mejoras de tu héroe" y "Tienda · ahora,
    tu héroe"; ahora dicen "bonificaciones de tus técnicas/armas" y "Tienda · tus bonificaciones".
  - Validated: igual que v25g. Sin jugar.
  - No revisado en estático: que `Rush_HerSubir` aplique bien las mejoras con el héroe muerto o en espera de
    Reencarnación.
  - SHA-256: v25h 0de792fa…, intro a0b36bb3…, prueba 8aa8d499… Registro `lat/v25h-1.txt`.
- 26/11: **v25i**, sin oro en Rush (`scripts/v25i.py`, `prueba_v25i.py`, `hacer-v25i.sh`).
  - `Oro_Dar` no hace nada en Rush: ni los 300 por oleada, ni Codicia, Ahorro o reembolsos.
  - El oro empieza en 0 y se queda así, de modo que en la pantalla vieja del golem tampoco se pueden comprar balas,
    vida ni "Abastecer todo".
  - Validated como v25h. Sin jugar.
  - SHA-256: v25i e5bfe0dd…, intro 22bda6ca…, prueba 2121db53… Registro `lat/v25i-1.txt`.
- 26/11: **v25j**, cierre de la revisión estática (`scripts/v25j.py`, `prueba_v25j.py`, `hacer-v25j.sh`).
  - Revisado: `Rush_HerSubir` con el héroe muerto.
    - Si está en espera de Reencarnación, es la misma unidad y las mejoras llegan bien.
    - Si no le quedan vidas, revive como unidad nueva (`Game_Volver` → `Game_Cuerpo`). Esa unidad perdía la vida
      máxima, la Defensa, la Regeneración y la Evasión. Es un fallo de v24l que también afecta al modo normal; está
      en el informe `informes/errores/2026-11-26-115759-devmission-revivir-pierde-mejoras.md`.
  - Corregido: cuentas por jugador (`Her_CVida`, `Her_CArm`, `Her_CReg`) que `Game_Cuerpo` vuelve a poner en el
    cuerpo nuevo.
  - Validated como las anteriores. Sin jugar.
  - **Plan completo en código y revisión estática terminada.** Falta la prueba en juego, que hace Leon.
  - SHA-256: v25j b821637f…, intro 6ca08427…, prueba 98d3b0da… Registro `lat/v25j-1.txt`.
- 26/11: **prueba de Leon con v25j-prueba** (un jugador, mapa 1 completo y comienzo del mapa 2; registro
  `proton-ydwe-modern/.../CustomMapData/lat/v25j-1.txt` y capturas).
  - **Tested in map:**
    - 10 jefes con −30 % de vida (800→560 … 12400→8680);
    - al cerrar el mapa:
      - técnicas con tiers a T2; las que no tienen tiers (75, 77) a Nivel 2;
      - mutaciones a nivel 1 en su categoría;
      - las 7 mejoras del héroe a nivel 1 (vida 115, velocidad 370, Trébol 3);
      - arma nueva StG 44 (cat. 2) en T2;
    - manos de 3+3 sin MVP;
    - las 4 pantallas con Entendido, en orden y con el texto completo;
    - 3 cartas de Habilidades elegidas: Poder T3 y Amplitud T6/T5;
    - oro en 0;
    - paso al mapa 2.
  - **Sin cubrir en esta partida:**
    - cartas de Armas (151/152): no se eligió ninguna;
    - revivir sin vidas: el héroe no murió;
    - MVP.
  - Observado: las pantallas consumen tiempo del descanso (de 52 a 32 s leyéndolas).

## Propuesta guardada: vida por tanda y mapa (26/11, sin aplicar)

Evaluación con el arma del mapa (T1, T2, T3) y daño sostenido medio de 129/s, 215/s y 353/s. Hora de matar a una
unidad, en segundos (común nuevo / élite / jefe):

| Mapa | Tanda 1 | Tanda 4 | Tanda 7 | Tanda 10 |
|---|---|---|---|---|
| 1 | 2,8 / 2 / 4 | 4,9 / 8 / 28 | 8,9 / 14 / 48 | 28 / 19 / 67 |
| 2 | 5,0 / 2 / 4 | 7,9 / 8 / 26 | 14 / 14 / 45 | 45 / 19 / 63 |
| 3 | 6,1 / 2 / 4 | 9,1 / 7 / 23 | 16 / 12 / 39 | 52 / 17 / 55 |

Problemas:

- **Comunes dentro del mapa:** el tipo nuevo crece ×10 (tipos 7-10 con 380/620/1200 de base ×3).
- **Comunes entre mapas:** crecen más que el arma (+100 % por mapa y mutaciones, frente a unos ×1,65 por tier del arma).
- **Jefes:** crecen ×15,5 dentro del mapa y se vuelven más fáciles de un mapa a otro (+35 %).
- **Élites:** desde el mapa 2 tienen menos vida que un común en las primeras tandas.

Propuesta:

- **Comunes:**
  - el nuevo de la tanda 10, como mucho ×4 el de la tanda 1, unos 10-12 s con el arma del mapa;
  - +65 % por mapa.
- **Élites:**
  - al menos ×3 el común más duro de su tanda;
  - +65 % por mapa.
- **Jefes:**
  - de ×15,5 a unos ×6 entre la tanda 1 y la 10 (unos 15 s → 40 s con el arma del mapa);
  - +65 % por mapa.

## v25k (26/11): jefe 65 %, recargas y munición al matar al jefe

Sobre v25j. Pedido de Leon tras evaluar la vida (la propuesta de vida sigue guardada y sin aplicar).
- El jefe recibe el 65 % del daño que no es de armas (antes 25 %): `Jefe_Resiste` devuelve el 35 %.
- Recargas de personaje (Q W E R X T A S) × 0,75 y la R × 0,6, sobre las de v25d: 50 puentes (`acdn` y texto) en
  `objetos_v25k.py` y los 50 textos del libro V en `v25k.py`, con el mismo redondeo (comprobado: los dos dicen lo
  mismo). Ejemplos: R 45 → 27 s, Q 19,5 → 14,62 s, 13 → 9,75 s. La pasiva Afterimage (4 s) no cambia.
- Al morir cada jefe, munición llena en todas las armas de todos (`ArmC_Municion` en `DevJefe_Muere`).
- Estado: **Validated** (pJASS, dos pasadas, reextracción j y w3a, `mpq verify`; sólo difieren j y w3a). Sin jugar.
- SHA-256: v25k d14bfebf…, intro e7772219…, prueba f3508e6b…

## v25l (26/11): vida suavizada (propuesta aplicada) y técnicas al jefe 50 %

Sobre v25k. Leon aceptó la propuesta de vida, con élites ×2 en lugar de ×3.
- Comunes: base por tipo 120, 110, 120, 180, 170, 210, 300, 200, 380, 480 (el último ×4; antes ×10), aplicada como
  razón sobre la vida ya ajustada (`Vida_Comun`, `Bono_Base`), así las mutaciones siguen en proporción.
- Élites: 6 × la base mayor de su tanda (2 × el común más duro sin mutaciones): 720 … 2880 (`Vida_Elite`).
- Jefes desde la tanda 2: 2000 + 400 (t − 2) antes del −30 % (antes hasta 12400); la élite-jefe de la tanda 1, 800.
- Por mapa pasado: +65 % en todos.
- Técnicas al jefe: 50 %. Cálculo con la partida de v25k: armas ~21/s y técnicas ~135/s en bruto contra los jefes del
  mapa 1; al 50 %, jefes de ~16 s (tanda 2) a ~41 s (tanda 10).
- Estado: **Validated** (pJASS, dos pasadas, reextracción, `mpq verify`; sólo difiere el j). Sin jugar.
- SHA-256: v25l ce3e490d…, intro c6ce00a2…, prueba 2da329c5…

## v25m (26/11): armas de inicio, munición y cajas con el jefe, Refuerzo de mejoras

Sobre v25l.
- Subfusil y rifle (Fedorov, categoría 2) T1 desde el principio, más el cuerpo a cuerpo. El arma nueva de fin de mapa
  sale entre las que faltan.
- Munición llena sólo al morir cada jefe (fuera al salir el jefe y al acabar la oleada); al revivir sigue llenándose.
- Cajas verdes: todas encendidas desde el comienzo y verdes otra vez al morir cada jefe (`Recarga_Ronda`).
- Refuerzo de mejoras: al coger el cofre del jefe, 75 s con el golem abajo y el aviso azul eléctrico parpadeando
  ("REFUERZO DE MEJORAS" / "Acércate a la tienda · N s", encima del aviso de luz). ESC junto al golem no abre la
  tienda: el panel del premio ("Refuerzo de mejoras") da 2 cartas de Armas y 2 de técnicas al azar, con tier por
  suerte (`RefP_Jug` con `Rush_ArmCartas`/`Rush_TecCartas`). Una vez por jugador y cofre. Al acabar el tiempo el
  golem sube; si la oleada acaba antes, se queda para la tienda. 2 texttags más por jugador.
- Estado: **Validated** (pJASS, dos pasadas, reextracción, `mpq verify`; sólo difiere el j). Sin jugar.
- SHA-256: v25m 8bff5d9c…, intro 501b9bd5…, prueba a550f344…

## v25n (26/11/2026) — cadencias, caja ×3, dos temas, castigo sin luz, pantallas de mejoras

Fuente: `scripts/v25n.py` (+ `prueba_v25n.py`, `hacer-v25n.sh`, `entrar-v25n*.sh`). Sólo cambia `war3map.j`.

- Cadencia: subfusil 0,125 s (8/s) y rifle 0,1 s (10/s) en todos los tiers; escopeta 0,444 s (2,25/s), franco
  0,667 s (1,5/s) y cohete 0,267 s (3,75/s; antes 2,5/s, no 1,25 como se dijo). Las cartas de cadencia siguen encima.
- Caja de élite: cargador hasta ×3 (antes ×10).
- Música Rush: oleada n con el tema 2n − 1 en las tandas 1-5 y el 2n desde la 6 (Fase_Siguiente, `Rush_TemaB`).
- Luz: aviso a más de 2500 del jefe (antes 1750). Más allá con batería 0 (`Luz_Castigo`): sin disparo (Arm_Puede),
  técnicas paradas al canalizar (libres disparo, dash, F/G, botones de arma, recarga Aw0A) y −5 de vida cada 0,5 s.
- Pantallas de mejoras: el negro era ShopPlano (placa a z 1000 entre las piezas ~1430 y la nebulosa ~100); se quita
  de Cua_Mostrar. Cuadros 'DS04' con icono enmarcado 'DS03' y texto al lado: 3 columnas hasta 9, 4 hasta 20, por
  jugador (p*20+i) en código común (Info_Piezas); textos en Cua_TN/TD y Pan_TT 0-9. El "icono suelto" de la captura
  era el puntero del ratón.
- SHA-256: v25n `af927432b9f9…`, intro `6e8bf16ad618…`, prueba `bb68d88308aa…`.
- Estado: **Validated** (pJASS, reextracción, mpq verify). Sin jugar: fondo de rayos y cuadros, castigo, temas.

## v25o (26/11/2026) — Refuerzo de mejoras

Leon: la tienda cambia de sitio con cada Refuerzo, 45 s, aviso abajo parpadeando, y el golem se va si todos cogieron
ESC; textos del panel de mejoras más grandes.
- `scripts/v25o.py`: si el golem sigue abajo al empezar el Refuerzo, sube, se muda (DevTienda_Mudar) y baja en otro
  punto; Ref_Resta 45; aviso en y 715/765; Ref_Todos (Game_On y jugando) corta el Refuerzo y sube el golem; panel del
  premio con nombre 0,021 y descripción 0,016 centrados (Premio_W, renglón visible más largo).
- `prueba_v25o.py`: `lat\v25o-1.txt`, registro de cada ESC del Refuerzo (todos / segundos restantes).
- Validated (pJASS, reextracción, sólo war3map.j, mpq verify, copia WOE). Sin jugar.
- SHA-256: v25o `4501330b…`, intro `1735a90f…`, prueba `31d7c265…`.

## v25p (26/11/2026) — iconos de las pantallas de mejoras y daño por tier

Capturas de v25o-prueba: primera columna sin icono ni marco y algunos iconos vacíos (el cuadro, por distancia real al
ojo, quedaba delante del icono); textos de 4 columnas fuera del cuadro. Leon preguntó qué sube el T2 de técnicas.
- `scripts/v25p.py`: cuadro a 440, marco 379, icono 380; rejilla de 1800; texto a 16 del icono; renglón
  "Daño TN: X por enemigo" (Tec_T6 × Tec_Curva[tier] × Rush_Fac, sin formas).
- Curva de tier de técnicas: 25/35/45/60/80/100/125 % del daño T6.
- Validated. Sin jugar. SHA-256: v25p `413ee437…`, intro `89308ef4…`, prueba `40745431…`.

## v25q (26/11/2026) — selección Tauren/Cairne y tótems

- Selección: celdas de D.O.N (2-8) sin icono, sólo Tauren y Cairne, repetibles; entrada directa par Tauren, impar
  Cairne.
- Tótem del trueno (Cairne, técnica 73): rayo 450 × factor (antes 150); rayos por descarga 3/3/4/4/5/5/6 por tier.
- Tótem arrojado (Tauren, técnica 67): pisotón mientras está clavado, 120 × factor a 300, aturde 0,5 s; intervalo
  1,5 s − 0,15 s por tier (0,6 s en T7). Efecto WarStompCaster.
- Registro de prueba `lat\v25q-1.txt`: "rayos j…" y "pisoton j…" con tier, factor y total.
- Validated. Sin jugar. SHA-256: v25q `5321c28f…`, intro `d9665821…`, prueba `cc43234f…`.
