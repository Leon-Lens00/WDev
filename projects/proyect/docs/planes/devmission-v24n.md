# Dev Mission v24n: 3 escenarios seguidos, Ready y ajustes

Base: v24m (`TerrainDev-Titulo-v24m.w3x`, sha `56af2496…`; intro original `8fd01938…`). Classic 1.27b, JASS.
Fuente: mensajes de Leon del 25/11/2026 tras v24m. Estado: **Validated** (construido el 25/11/2026; sin jugar). Respuestas de Leon y lo construido al final.

Leyenda: **Visto** = lo que hay en el j de v24m; **Propuesta** = lo que haría en v24n.

## 1. Indicador de la bolsa de oro (no se ve)

- Visto: `Bolsa_Poner` se llama en `DevTienda_Hud` justo después de `DevTienda_Poner`, con el mismo `HealthBars__Place`
  y la misma proyección que tienda y jefe; dummies, objetos (`hbjb`, `ubjb`) e imports (`BolsaIcono.mdx`,
  `OroEsfera.mdx`) están en el mapa y `wc3ctl lint` no marca nada. La causa no se ve en el código.
- Propuesta: una variante `v24n-prueba` registra cada 2 s, con tope: número de bolsas vivas, distancia a la más
  cercana, px/py calculados, si se oculta (en pantalla / tienda abierta) y alfa del dummy. Con eso se arregla en la
  misma versión o en la siguiente. Leon juega la prueba unos minutos con una bolsa fuera de pantalla.

## 2. Nerf de regeneración y robo de vida (Vampirismo)

- Visto: la carta 123 por calidad v = 2..6 da robo v %, +4v de vida por baja y +2v vida/s (calidad máxima: 6 % de
  robo, +24 por baja y +12/s con 90-450 de vida). Con 2 cartas, 8-12/s cura la barra entera en segundos.
- Propuesta (calidad 1-5): robo 1 / 1,5 / 2 / 2,5 / 3 %, +1/2/3/4/5 de vida por baja y +0,5/0,75/1/1,5/2 vida/s.
  Con dos cartas máximas: 6 % de robo y 4 vida/s. Las demás curaciones de cartas (Curación de v18z, Segundo aliento)
  no cambian salvo que Leon diga.

## 3. Sólo elegir héroe

- Propuesta: tras la selección de héroe se salta la de escenario (el código queda, como v24b hizo con Start y Modos).
  Orden fijo: **Swamped Temple → Ciudadela → Gold Port**, cada uno con su raza (nagas, peruanos, humanos; v24j).

## 4. Tres oleadas por escenario

- Wave 1 = antiguas rondas 1-4: 4 jefes encadenados (la élite del tipo 0 como primer jefe, luego tipos 1-3).
- Wave 2 = rondas 5-7: 3 jefes (tipos 4-6). Wave 3 = rondas 8-10: 3 jefes (tipos 7-9).
  (Leon escribió "de 7 a 10"; tomo 8-10 para no repetir la 7. Pregunta P1.)
- Implementación: `Ronda_Paso` deja de ser fijo (4, 3, 3); `Ronda_Numero` llega a 4, 7, 10. Las fórmulas que dividen
  por `Ronda_Paso` pasan a un índice de oleada global 1-9 (tiers, armas nuevas, bolsas, vidas).
- Enemigos comunes y élites de la oleada: la suma de las rondas que cubre (P2).

## 5. Paso al escenario siguiente

- Al terminar la Wave 3: descanso normal (tienda, cartas); al cerrarlo, fundido a negro, se monta el escenario siguiente
  (raza, puntos, tienda, límites de cámara, héroes en su sitio, niebla), fundido de entrada, su diálogo de llegada, Ready
  y Wave 1. Se conservan armas, tiers, cartas, oro y vidas.
- Victoria al acabar la Wave 3 de Gold Port.

## 6. Munición de las élites hasta ×10

- Visto: la caja de una élite (`Cur_Coger`, tipo 1) llena el cargador hasta `Arm_MagJ` y la reserva.
- Propuesta: cada caja de élite suma un cargador extra al tope del cargador (máximo ×10) y lo llena; luego los
  cartuchos normales rellenan hasta ese tope nuevo. Al terminar la oleada (entrar al descanso) el tope vuelve al
  normal y lo que sobre se pierde (P4).

## 7. Ready tras el diálogo

- Al cerrarse el diálogo: empieza ya la música de la oleada y sale `Ready_Nebula` (de `ready-nebula-v4.zip`, animación
  Birth de 2,76 s) como pieza del HUD delante de la cámara.
- Tiempos del modelo: letras visibles a 0,45 s, trazos hasta ~1,9 s, destello 2,28-2,45 s.
- `ready.mp3`: 0,75 s de silencio y sonido de 0,77 a 2,55 s. Se recorta el silencio y suena a 1,9 s de Birth (letras
  ya dibujadas); termina ~3,7 s. Entonces empiezan a salir los enemigos.
- Importa: el MDX y sus 11 BLP (`ReadyNebulaV4\*.blp`), un dummy en el w3u y el sonido convertido a WAV 22050 mono.

## Preguntas

- **P1.** Wave 3 = rondas 8-10 (3 jefes: tipos 7-9). ¿Correcto?
- **P2.** Dificultad: ¿Ciudadela y Gold Port más duros (p. ej. +25 % y +50 % de vida y daño) o igual que Swamped?
- **P3.** Mutaciones de élites/jefes: ¿siguen acumuladas al cambiar de escenario o vuelven a cero?
- **P4.** Tiers con 9 oleadas: T2 tras la oleada 3, T3 tras la 5, T4 tras la 7, armas nuevas tras 1, 3, 5, 7. ¿Sirve?
- **P5.** Vampirismo con los valores del punto 2: ¿sirve?

## Respuestas de Leon (25/11/2026)

"si, sera de 8 a 10 / para el siguiente stage, la unidades normales podrian subir un 50% mas de vida, las demas las
dejamos / las mutaciones se conservan a ese paso ya podrian salir las mutaciones de nivel 2 tambien / T2 sube cada 2
wave, ahora sera al inicio de cada escenario nuevo, comprar nueva arma como tiers mejora / esta bien esos valores de
vampirismo / implementa"

## Construido (v24n)

Scripts en `work/titulo-devmission-20261026/scripts/`: `v24n.py`, `prueba_v24n.py`, `objetos_v24n.py`,
`efectos_v24n.py`, `sonido_ready_v24n.py`, `hacer-v24n.sh`, lanzadores `entrar-v24n*.sh`.

- Oleadas: `Ronda_Numero` 4, 7, 10 con `Ronda_Paso` 4, 3, 3 (`Ronda_Siguiente`); número de Wave 1-3 por escenario.
- Escenarios: `Esc_Saltar` sustituye la votación; Swamped → Ciudadela → Gold Port (`Etapa_Empezar/Montar/Ver`):
  fundido, raza, puntos, tienda, límites de cámara, héroes al inicio, visión, diálogo del escenario
  (`ConversationUI___Montar`, sacado de `ConversationUI___Start`) y READY. Victoria y fin sin descanso sólo con
  `Esc_Final` (Gold Port).
- Interpretaciones propias: comunes +50 % lineal (×1,5 Ciudadela, ×2 Gold Port, sobre su vida doble); T2 se desbloquea
  en el descanso que cierra Swamped y T3 en el que cierra Ciudadela; mano de arma nueva en el primer descanso y en los
  que cierran escenario; mutaciones de nivel 2 desde el primer cambio (`Mut_Tope` ≥ 2); READY sólo al empezar cada
  escenario.
- Vampirismo calidad 1-5: robo 1-3 %, +1-5 por baja, 0,5/0,75/1/1,5/2 vida/s (`Vamp_Reg` en `Bat_Paso`).
- Caja de munición de élite: `Mag_Extra` +1 (hasta ×10 el cargador) y llena; vuelve a 0 al acabar la oleada.
- READY: `ubrd` (copia de `uidn`) con `ReadyNebula.mdx` (Origin girado 34° sobre X para la cámara de juego), escala
  0,29 a 395 de profundidad, alfa sólo del jugador local; música al cerrar el diálogo, voz a 1,9 s, oleada a 3,75 s.
- Indicador de la bolsa: sin cambio; `v24n-prueba` registra `Bolsa_Poner` en `lat/v24n-1.txt`.

Mapas (Validated: pJASS, dos pasadas iguales, reextracción por hash, bytes-diff j/w3u/imp + 13 nuevos, `mpq verify`;
copiados a WOE `Maps/Test`):

| Mapa | SHA-256 |
|---|---|
| `TerrainDev-Titulo-v24n.w3x` | `3c4bd5a3…` |
| `TerrainDev-Titulo-v24n-intro-original.w3x` | `9afa6acc…` |
| `TerrainDev-Titulo-v24n-prueba.w3x` | `443ff06c…` |

Sin comprobar: nada jugado. En particular el paso de escenario (héroes, cámara, tienda, niebla), que el diálogo se
monte bien la segunda vez, la orientación y tamaño del READY en pantalla, la sincronía voz/letras y la causa del
indicador de la bolsa. El READY es local (alfa por jugador): LAN de dos clientes si Leon lo pide.

## Comprobaciones previstas

pJASS, dos pasadas iguales, reextracción por hash de j, w3u, imp e imports nuevos, `mpq verify`. El paso de escenario
cambia estado de partida: probar con un jugador primero; el Ready y el indicador son locales (alfa por jugador), LAN
de dos clientes si Leon lo pide.

## v24o (25/11/2026), tras jugar v24n-prueba

Leon: "si, adicional que el logo de ready no esta con 0.01 de movimiento para que no se descuadre con el movimieto, en
el cuadro de resultados de votacion de mejoras boss, hay que subirlo mas arriba".

- Registro `lat/v24n-1.txt` (~3 min, Wave 1 de Swamped) y vídeo `recording_2026-11-25_16.43.00.mp4`: READY a tiempo
  (voz +1,9 s, oleada +3,75 s), cajas de élite ×2 y ×3; el indicador de la bolsa nunca sale. Causa: literal
  `1000000000000.` desbordado (informe `informes/errores/resueltos/2026-11-25-164357-devmission-indicador-bolsa-literal.md`).
- `v24o.py`: centinela `2000000000.`; READY colocado en el tick del HUD (0,01 s) y su reloj a 0,01; cuadro de
  Mutación Evo (`Mut_Hud`) 120 px más arriba. Sólo cambia `war3map.j`. `hacer-v24o.sh`; la prueba es
  `prueba_v24n.py` + `v24o.py`.
- Validated (pJASS, dos pasadas, reextracción, bytes-diff sólo j, `mpq verify`, copiados a WOE):
  `TerrainDev-Titulo-v24o.w3x` `4ee6de81…`, `-intro-original` `d5b51c6f…`, `-prueba` `e276948a…`. Sin jugar.
- Tested in map (v24o-prueba, 25/11 16:51, ~2,5 min de la Wave 1): indicador de la bolsa visible en el borde con la
  bolsa fuera de pantalla (registro). READY a tiempo. Sin datos de READY al moverse ni del cuadro de Mutación Evo (no
  se llegó al final de la oleada).

## v24p (25/11/2026)

Leon (tras el vídeo `recording_2026-11-25_16.50.33.mp4`): "probemos, adicional deben haber varios indicadores cuando
se tenga multiples monedas caidas y asi localizarlas mejor".

- `v24p.py`: hasta 6 indicadores de bolsa por jugador, uno por bolsa fuera de pantalla, por orden de caída
  (`Bolsa_Icono/Bolsa_Esfera[p * 6 + k]`). Margen izquierdo de los indicadores de jefe, tienda y bolsa de 58 a 100
  (en el vídeo la moneda en x=58 salía medio cortada; causa del desfase horizontal sin probar). Sólo cambia el j.
- Validated: `TerrainDev-Titulo-v24p.w3x` `63dd2e6f…`, `-intro-original` `f19387f3…`, `-prueba` `c464b55b…`
  (la prueba ya no muestrea el indicador). Sin jugar.
