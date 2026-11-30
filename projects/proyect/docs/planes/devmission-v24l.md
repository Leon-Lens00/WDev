# Dev Mission v24l: lo que vio Leon en v24k

Base: v24k (`TerrainDev-Titulo-v24k.w3x`, sha `e5da18e2…`; intro original `dedfcd61…`). Classic 1.27b, JASS.
Fuente de los pedidos: mensaje de Leon del 25/11/2026 tras jugar v24k. Estado: **Validated** (construido; sin jugar).

Leyenda: **Visto** = lo que hay en el j de v24k; **Propuesta** = lo que haría en v24l.

## 1. Mutaciones de élite y jefe demasiado fuertes en nivel 1

- Visto: la que da habilidades y bonificaciones a ambos es **Súper élite** (150). Su multiplicador de vida y daño es
  `Sup_MQ(q) = 1,25 + 0,3 q + 0–0,10`, con calidad q de 0 a 4: hasta ×2,55. En nivel 1 la calidad ya sale 3 un 15 %
  de las veces (×2,15) y 4 un 5 %. La **tirada** (cambio de mejoras) sortea la calidad 0-4 sin mirar el nivel. Las
  dos estadísticas extra (`Sup_StV`) también van por calidad.
- Propuesta: la calidad no pasa de nivel − 1 (nivel 1: sólo q0, ×1,25-1,35; nivel 2: hasta q1, ×1,65; … nivel 5-6:
  hasta q4, ×2,55). La tirada usa el mismo tope. Las cifras altas siguen existiendo, pero sólo en niveles altos.
- Además, el valor de nivel de todas las mutaciones es `Mut_Val`: nivel 1 vale 2, nivel 6 vale 8. Propuesta: nivel 1
  vale 1 (1, 2, 3, 4, 5, 7). Así nivel 1 queda a la mitad y el máximo baja poco.

## 2. Jefe de la oleada 1 pequeño

- Visto: en la oleada 1 sale la élite del tipo 0 (`ze r 0`) como jefe, con escala de élite (1,6 en humanos), mientras
  los jefes `zj` llevan escala de gigante (8,6 en el soldado raso).
- Propuesta: al salir como jefe, su escala × 2,5 (de 1,6 a 4,0 en humanos; igual proporción en nagas y peruanos).
  Barra y presentación no cambian.

## 3. Segundo jefe y refuerzos

- Visto: el segundo jefe sale al morir el primero, sin esperar a sus refuerzos. Se deja así (Leon lo describe; no lo
  pide cambiar).
- Visto: `DevJefe_Llamadas` vuelve a 0 con cada jefe. Propuesta: sólo vuelve a 0 al empezar la oleada; el segundo jefe
  sigue la cuenta (si el primero llamó 2 veces, el segundo hace la 3.ª: ×5).

## 4. Mutaciones elegidas: 1 votada y 1 al azar

- Propuesta: en cada grupo (jefe, élites, todos) se vota sólo 1; la otra del grupo sale al azar entre las que quedan
  y se anuncia al empezar la oleada ("Mutación sorpresa: …"), no en la votación.

## 5. Héroes con todas sus habilidades en nivel 1

- Visto: `Pj_Completas(p)` ya pone todas las técnicas a nivel 1 (lo usa `-pj`).
- Propuesta: llamarlo al crear el héroe. Las cartas de héroe ya no ofrecen "aprender" técnicas (nivel 0 → 1); sólo
  mejoras desde nivel 2.

## 6. Tiers y armas nuevas por ciclos de 2 oleadas

- Visto: las oleadas cuentan `Ronda_Numero` 2, 4, … 10 (Wave 1-5). `Arm_Req` de v24k abría el T2 en el descanso tras la
  Wave 1, que es lo que vio Leon ("en la wave 2").
- Propuesta (pregunta P1): T2 en el descanso tras la **Wave 3** y T3 tras la **Wave 5** (la "wave 6" de Leon); con 5
  oleadas, T3 no llega a usarse.
- Armas nuevas: sólo en los descansos de ciclo (tras las Waves 1, 3 y 5). En esos descansos, el pull de Armas empieza
  con una mano especial: todas las armas que aún no tiene (si quedan menos, menos cartas); elige 1. Después sigue el
  pull normal (mejoras de sus armas y subir tier si toca). En los demás descansos no sale ninguna carta de arma nueva.

## 7. Bolsas de oro y runas

- Visto: comunes `2 + jugadores` por oleada; 1 por cada élite que muere (también las extra de refuerzos y de cartas,
  `Mut_Elites`, Ascenso…) y 3 por jefe; duran 35 s. Runas de vida y munición: 30 s.
- Propuesta:
  - Bolsas fijas por oleada que crecen con ella: comunes `2 + jugadores + (Wave − 1)`; élites, sólo las previstas de
    la oleada (las extra de refuerzos o cartas no sueltan bolsa, pero sí runas).
  - Cada jefe suelta siempre 1 bolsa (antes 3): con dos jefes, 2 para el contador.
  - Duran 60 s. Mientras existan, señal dorada en el minimapa (`PingMinimapEx`, cada 3 s; pregunta P2).
  - Runas de vida y munición: 10 s.

## 8. Batería y Pacto de sombras

- Visto: la batería sólo se gasta con **Pacto de sombras** (carta 80: +20 % daño, +10 % velocidad; la batería se
  agota). Recargar batería es una habilidad del héroe; **Batería** (81) es su carta.
- Propuesta: se quitan la habilidad de recarga y la carta Batería; la barra de energía sigue visible, sin uso.
  Pacto de sombras pasa a: **+20 % de daño y +10 % de velocidad; los enemigos te hacen +25 % de daño** (beneficio y
  maldición nuevos; pregunta P3).

## 9. Vidas y revivir

- Visto: `Vidas_INICIO = 25`, +1 por oleada; la carta "+1 vida" existe. Sin vidas, el héroe queda muerto hasta la
  siguiente oleada.
- Propuesta:
  - 5 vidas al empezar, +3 en cada oleada; se borra la carta de vida extra.
  - Sin vidas: el héroe revive a los 30 s en su sitio de reaparición. Se pierde sólo si todos los héroes están caídos a
    la vez (esperando la cuenta).
  - Al revivir (con vida o con cuenta) se recargan sus armas al máximo.
  - Cuenta atrás en un texttag sobre el héroe, por encima de su barra: "Revive en 23".
  - Barra del héroe: muestra las vidas después del porcentaje ("♥ 5") y sube de 175 a 230 para no tapar la unidad.

## 10. Sonido y barras de las habilidades

- Sonidos de D.O.N al 65 % (en `Son_DONCerca`, el volumen final × 0,65).
- El daño de cualquier habilidad activa la barra de vida del enemigo: `Barras_Golpe` en el evento de daño de la oleada
  (`Mvp_Golpe`), así lo cubren D.O.N, Cairne y Tauren sin tocar cada técnica.
- Música de oleada +15 % (volumen 73 → 84).

## 11. Jefe resistente a las habilidades

- Propuesta: el jefe recibe el 25 % del daño de habilidades (resiste el 75 %); el de las armas, entero. En 1.27b no se
  puede cambiar el daño del evento: se marca el daño de armas y, si el golpe al jefe no es de arma, se le devuelve el
  75 % de la vida quitada en ese momento.

## 12. Voces en los diálogos de llegada

- Propuesta: cada 2-3 líneas suena una voz original de la unidad que habla (archivos del juego, sin importar nada),
  elegida según el tono de la línea: saludo o pregunta (What), acuerdo (Yes), enfado o amenaza (Pissed / Warcry).
  Requiere tocar el guion del diálogo (`dialogo_v24j`) en una copia.

## Preguntas

- **P1. Tiers.** ¿T2 tras la Wave 3 y T3 tras la Wave 5 (en 5 oleadas sólo se usa el T2)? ¿Y las armas nuevas tras
  las Waves 1, 3 y 5?
- **P2. Bolsas en el minimapa.** 1.27b no deja poner iconos en el minimapa desde el script. Propuesta: señal dorada
  intermitente. ¿Sirve?
- **P3. Pacto de sombras.** ¿Sirve "+20 % daño, +10 % velocidad, recibes +25 % de daño"?

## Comprobaciones previstas

pJASS, dos pasadas iguales, reextracción por hash, `mpq verify`, como v24k. Revivir con cuenta toca el estado de
partida y los textos locales: probar con un jugador; LAN de dos clientes para la derrota con todos caídos.

## Respuestas de Leon y extras ("dicho esto adelante", 25/11/2026)

- P1: T2 tras la Wave 3 y T3 tras la Wave 5; los mapas siguientes continúan las oleadas. Armas nuevas tras las Waves 1,
  3 y 5. Las técnicas con tiers siguen la misma regla (`Tec_Puede`).
- P2: no en el minimapa: indicador en pantalla como el de la tienda y el jefe (icono de cofre `BTNChestOfGold` y esfera
  dorada, matiz 45°), hacia la bolsa más cercana a tu héroe; se oculta si la bolsa está en pantalla o la tienda abierta.
- P3: aprobado.
- Diálogos: palabras pegadas ("porellos", "quierenunirse"): los trozos siguientes del mismo renglón se corren 1,1
  espacios (0,0104) por cada hueco final (103 huecos). Sonido al abrir el panel y bucle de tecleo mientras se escribe
  (cortados de `/home/snz/Vídeos/recording_2026-11-25_14.46.37.mp4`, `scripts/sonidos_dialogo_v24l.py`). ESC sólo del
  jugador rojo. Voces nativas en 18 páginas (`Units\Orc\Tauren\…`, `Units\Orc\Cairne\…`).
- Barra del héroe: "Vidas N" en texto (la fuente FRIZQT de war3.mpq no tiene el glifo ♥).
- Batería: la barra sigue sin uso y ya no aparece (sólo la activaba el Pacto).

## Construido (v24l)

Fuentes: `scripts/v24l.py`, `objetos_v24l.py` (`hbjb`, `ubjb`, 5 imports), `efectos_v24l.py` (BolsaIcono.mdx,
OroEsfera.mdx, OroEsferaBrillo.blp), `sonidos_dialogo_v24l.py`, `hacer-v24l.sh`; lanzadores `entrar-v24l.sh` y
`entrar-v24l-intro-original.sh`.

| Mapa | SHA-256 |
|---|---|
| `TerrainDev-Titulo-v24l.w3x` | `7277d11ac92d0b956f377f90cdfe6247d123a30d509596d8362995112dcd9b08` |
| `TerrainDev-Titulo-v24l-intro-original.w3x` | `7b9cafcab34e0554bccd56809d91a4e49b189885e3bf1732497a682cca56691f` |

Comprobado: pJASS en los dos; j, objetos y efectos iguales en dos pasadas; reextracción por hash del j, w3u, imp y los
5 imports; bytes-diff: sólo cambian j, w3u e imp (más attributes/listfile) y entran exactamente los 5 nuevos; `mpq
verify`; cabecera de 512 bytes igual a la base. Copiados a WOE `Maps/Test` y comparados.

No comprobado (nada jugado): el hueco real de los diálogos (1,1 espacios es una estimación), el volumen de sonidos y
voces, el aspecto del indicador dorado, la cuenta de 30 s y la derrota con todos caídos (LAN de dos clientes), la
resistencia del jefe en golpes que superan su vida máxima, y que la mano especial de armas salga en los descansos 1, 3
y 5.
