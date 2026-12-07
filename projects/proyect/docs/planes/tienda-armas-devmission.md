# Tienda y armas de Dev Mission

Estado: **plan, sin implementar**. Falta la respuesta del usuario a las preguntas de la sección 3.

- Base: `work/titulo-devmission-20261026/TerrainDev-Titulo-v13m.w3x`, SHA-256 `e9bdbe7b…adbb`. El usuario la lanzó; su resultado aún no se ha comentado.
- Prototipo aprobado: `work/tienda-prototipo-20261101/` (`tienda.html`, `generar.py`, `texturas/`). Es una maqueta de navegador: no se compiló ni se abrió en el juego.
- Objetivo: Classic 1.27b, solo JASS, sin Frame API ni Blz. Salidas nuevas; solo Integration escribe en el mapa.

## 1. Qué se pidió

**Armas**
- 6 tiers por categoría, con nombres de la historia real: T1 la primera versión, T6 la mejor actual.
- Información de cada arma con RPM o disparos por segundo.
- T6 reúne las habilidades de los tiers anteriores, sin ser un arma distinta.
- Para comprar un tier hay que tener el anterior.
- Inicio: pistola T1 y cuchillo.

**Disparo y botones**
- Disparar pasa de W a A. Dash va a la izquierda de A y Recarga a la izquierda de Dash.
- Habilidad nueva que activa y desactiva el rapid fire, en todas las armas, respetando el intervalo de cada una y con movimiento artificial.
- Las armas compradas salen como botones. Al pulsar una, A cambia de bala e intervalo, incluso a mitad de una ráfaga.

**Cuchillo**
- Al activarlo se ve siempre un cono en `origin`, delante del jugador, y el golpe usa esa área.

**Munición y HUD**
- Bajo el icono del personaje: arma seleccionada, con nombre, tier y munición al lado (formato 30/120).
- Barra de blindaje nueva, vacía por ahora.
- A 0 no salen misiles y suena error. Recargar sin reserva también suena error.

**Tienda**
- Se abre al seleccionar el golem de roca, en un punto fijo. La cámara va a una zona preparada con fondo negro y todo se compra con trackables. Esc cierra.
- El personaje no recibe órdenes con la tienda abierta.
- Cada categoría muestra siempre un botón de recargar balas, con coste por bala.
- Al entrar a una categoría queda marcado el tier actual, o el 1 si no se tiene. Se pueden ver los demás; los superados salen oscuros y con detalles.
- Retrato del golem de roca. Comentarios según el arma.
- Al comprar, una frase aleatoria de buena suerte.

**Economía**
- Recompensa por enemigo y por ronda, equilibrada por Integration.

## 2. Datos del mapa que condicionan el diseño

| Dato | Evidencia | Consecuencia |
|---|---|---|
| El disparo actual es `Arp1`: un clic da el punto y salen 6 balas cada 0,25 s (240 RPM), con 25 de daño fijo | `s__RapidPair_cast`, `s__RapidBolt_resolve` | Hay que convertir 6, 0,25 y 25 en datos por arma |
| `Arp1` está en la posición (3,0), arriba a la derecha, con tecla W. Dash en (1,1) con tecla D | `war3map.w3a` | Tecla y posición son independientes: A puede quedar arriba a la derecha |
| La rejilla tiene 12 botones | Motor | 8 categorías + A + Dash + Recarga + Rapid fire = 12 justos |
| 6 rondas; las cantidades son por dueño (6 dueños); personaje con 90 de vida y 3 vidas | `DevWave_Slots`, `objetos_v13d.py` | Unos 120 enemigos en toda la partida |
| El descanso dura 10 s | v13l | No alcanza para comprar con calma |
| Un trackable es un objeto compartido; la ruta local lo hace clicable solo para su jugador | `Title_Track` | Patrón ya probado, reutilizable |
| El clic y el hover de un trackable viajan por la red: 159 ms de clic con latencia 100 | Medido el 30/10/2026 | La tienda no responderá al instante en LAN |
| El mapa no tiene oro en uso | Sin `PLAYER_STATE_RESOURCE_GOLD` | La economía se crea desde cero |
| El efecto en `origin` hereda la escala de la unidad (1,1 Tauren, 1 Cairne) | Datos de objeto | El cono se verá un 10 % mayor en Tauren |
| 1200 RPM son 20 misiles por segundo por jugador y el reciclador está apagado | `Missile`, v13 | Riesgo de rendimiento: medir antes de fijar cifras |

## 3. Preguntas abiertas

Cada una trae recomendación. Si el usuario la acepta, pasa a decisión.

| # | Pregunta | Recomendación |
|---|---|---|
| 1 | ¿Se puede abrir la tienda con enemigos vivos? El personaje quedaría quieto en medio del combate | Solo en descanso, y el descanso se detiene mientras alguien la tenga abierta, con tope de 60 s |
| 2 | ¿Hay que estar cerca del golem o vale seleccionarlo desde lejos? | A 600 unidades o menos; más lejos no abre y suena error |
| 3 | Rapid fire encendido: ¿cuántas balas salen por cada A? Rapid fire apagado: ¿qué hace A? | Encendido: 6 balas como hoy, y otra A rellena. Apagado: 1 bala y sin movimiento artificial |
| 4 | Rejilla: ¿es correcto A arriba a la derecha, Dash a su izquierda y Recarga a la izquierda de Dash? | Fila superior: Rapid fire (F), Recarga (R), Dash (D), Disparo (A). Armas en las otras dos filas con Q W E S Z X C V |
| 5 | «Extras» tiene Blindaje y el prototipo trae Botiquín. Ninguno sigue una historia de 6 tiers | Ocultar ambos hasta configurar el blindaje. Quedan 7 categorías y un botón libre |
| 6 | T1 histórico de pistola: la de rueda o chispa tiene una sola bala, mala como arma inicial | Pistola T1 Colt Paterson (5 balas). El resto sí usa su primera versión de un tiro |
| 7 | «Dirá una frase, de momento ahora el Tauren»: ¿quién habla, el golem o el personaje? | Habla el personaje, solo Tauren por ahora, en el texto del cuadro derecho |
| 8 | ¿Cuánto tarda recargar y qué interrumpe la recarga? | Por arma, de 1 a 3 s. La cancelan el dash y cambiar de arma; el cargador no se pierde |
| 9 | Al subir de tier, ¿qué pasa con la munición? | El arma nueva llega con cargador y reserva llenos |
| 10 | ¿Las balas siguen siendo los misiles actuales? No hay modelos de bala real | Se usan los 3 modelos actuales por categoría. Modelos nuevos, encargo aparte |
| 11 | Iconos: 48 armas en botón y HUD. El prototipo solo tiene 8 siluetas | Primera entrega con 8 siluetas y el tier en texto; pedir luego 48 a UI Design |
| 12 | ¿6 rondas sigue siendo el total? Con ellas casi nadie llegará a un T6 caro | Mantener 6 y dejar precios para llegar a un T6 de pistola al final |

## 4. Armas propuestas

Nombres, años y cargadores vienen de memoria y se contrastarán antes de implementar. RPM es la cifra de juego, inspirada en la real; las armas de un tiro y las semiautomáticas no tienen RPM real.

| Tier | Pistolas | Subfusiles | Rifles de asalto | Francotiradores | Escopetas | Cuerpo a cuerpo | Explosivos |
|---|---|---|---|---|---|---|---|
| 1 | Colt Paterson (1836) · 5 · 120 | MP18 (1918) · 32 · 500 | Fedorov Avtomat (1916) · 25 · 600 | Whitworth (1857) · 1 · 10 | Trabuco (s. XVII) · 1 · 15 | Cuchillo de sílex | Granada de pólvora (s. XIII) · 1 · 20 |
| 2 | Borchardt C-93 (1893) · 8 · 150 | Thompson (1921) · 30 · 700 | StG 44 (1944) · 30 · 550 | Mosin-Nagant (1891) · 5 · 30 | Winchester 1887 · 5 · 40 | Pugio romano | Mills (1915) · 1 · 25 |
| 3 | M1911 (1911) · 7 · 180 | MP40 (1940) · 32 · 550 | AK-47 (1949) · 30 · 600 | Kar98k (1935) · 5 · 35 | Browning Auto-5 (1902) · 5 · 60 | Cuchillo de trinchera M1918 | Mk 2 (1918) · 1 · 30 |
| 4 | Hi-Power (1935) · 13 · 210 | Uzi (1950) · 32 · 600 | M16 (1964) · 30 · 750 | Dragunov (1963) · 10 · 60 | Remington 870 (1950) · 7 · 45 | Fairbairn-Sykes (1941) | Bazooka M1 (1942) · 1 · 20 |
| 5 | Beretta 92 (1975) · 15 · 240 | MP5 (1966) · 30 · 800 | G36 (1997) · 30 · 750 | Barrett M82 (1982) · 10 · 60 | Benelli M4 (1999) · 7 · 120 | KA-BAR (1942) | RPG-7 (1961) · 1 · 30 |
| 6 | SIG M17 (2017) · 17 · 300 | KRISS Vector (2009) · 33 · 1200 | HK416 (2004) · 30 · 850 | CheyTac M200 (2001) · 7 · 30 | AA-12 · 20 · 300 | Bayoneta M9 (1986) | M32 MGL · 6 · 60 |

Celda: nombre (año) · cargador · RPM.

Daño de referencia: el actual es 25 a 240 RPM, 100 de daño por segundo. Cada tier sube ese ritmo un 25 %. Un cargador lleno debe matar lo que corresponde a su ronda sin eliminar al jefe (`ntrd`, 600 de vida) en un solo cargador antes del T6.

Reserva: 3 cargadores en todas las armas; 2 en francotiradores y explosivos. Cuerpo a cuerpo no usa munición.

### Habilidades por tier

T1 no trae ninguna. T6 tiene las de T2 a T5 y una mejora de daño, sin efecto propio.

| Categoría | T2 | T3 | T4 | T5 |
|---|---|---|---|---|
| Pistolas | Recarga rápida | Atraviesa 1 | Crítico | Atraviesa 2 |
| Subfusiles | Menos dispersión | Ralentiza | Recarga rápida | Cargador ampliado |
| Rifles de asalto | Atraviesa 1 | Crítico | Ralentiza | Recarga rápida |
| Francotiradores | Atraviesa 2 | Crítico | Alcance mayor | Atraviesa todo |
| Escopetas | Más perdigones | Cono más cerrado | Empuje | Recarga rápida |
| Cuerpo a cuerpo | Cono más ancho | Golpe más rápido | Crítico | Sangrado |
| Explosivos | Área mayor | Ralentiza | Doble onda | Área mayor |

## 5. Economía propuesta

- Oro por muerte: vida del enemigo ÷ 5, para quien da el golpe final (10 a 62; jefe 120).
- Oro por ronda: 75 × número de ronda, para cada jugador vivo.
- Oro inicial: 150.
- Total estimado con un jugador: unos 3100 antes de la ronda 6.
- Precios: escala 150, 250, 400, 600, 900, 1200, multiplicada por categoría: pistola 0,6 · cuerpo a cuerpo 0,5 · subfusil 0,8 · escopeta 0,9 · rifle 1 · francotirador 1,1 · explosivos 1,1.
- Coste por bala: precio del tier ÷ (reserva total × 2), mínimo 1. Recargar compra lo que falta de reserva.

Resultado esperado: se termina una línea barata o se reparte en dos o tres. Se ajustará tras jugar.

## 6. Fases

Cada fase genera su versión con `scripts/vNN.py`, `hacer-vNN.sh` y `entrar-vNN.sh`. Comprobación común: pJASS, `mpq verify`, reextracción igual por hash y `bytes-diff` contra la base.

| Fase | Entregable | Archivos u objetos | Comprobación prevista |
|---|---|---|---|
| 0. Decisiones | Preguntas respondidas, datos reales contrastados, rawcode y retrato del golem verificados en `war3.mpq` | Este plan | Revisión del usuario |
| 1. Núcleo de armas | Tabla de datos por arma; cadencia, daño, munición y arma activa en `RapidPair`; cambio en mitad de ráfaga | `war3map.j` | Un jugador: cambio de arma y cadencia |
| 2. Botones | Disparo A, Dash, Recarga, Rapid fire, botones de arma | `war3map.w3a`, `Game_Cuerpo` | Teclas nuevas sin choques con Mover o Detener ocultos |
| 3. Munición y HUD | Recarga, error, icono y texto del arma, barra de blindaje vacía | HUD, texturas, `war3map.j` | Un jugador |
| 4. Cuchillo | Modelo de cono, activar y desactivar, golpe por cono | Modelo nuevo, `war3map.j` | Visor 3D y juego |
| 5. Economía | Oro, recompensas, cotas de precio | `war3map.j` | Registro de oro por ronda |
| 6. Tienda | Golem, zona negra, cámara, trackables, Esc, bloqueo de órdenes, recarga | `generar.py`, texturas, `war3map.j` | Un jugador y **LAN de dos clientes**, porque usa `GetLocalPlayer` |
| 7. Contenido | Retrato del golem, comentarios, frases, habilidades por tier | Modelos, textos | Un jugador |
| 8. Ajuste | Equilibrio y rendimiento con 1200 RPM | Datos | Partida completa |

Dependencias: 1 antes que 2, 3 y 5; 3 y 5 antes que 6; 4 solo necesita 1. La fase 1 se prueba con armas fijadas por comando temporal, retirado antes de entregar.

Consumidores afectados: `RapidPair` (disparo, dash, `s__RapidPair_finish`), HUD (`HealthBars`, `Ronda_Hud`), cámara (`Game_Cam`, seguimiento de `ConversationUI`), selección (`s__RapidPair_selected`), `Bot_HUMANOS` (apagado, debe adaptarse si se retoma) y la entrega de Misiles, que queda más lejos de esta copia.

## 7. Riesgos

- **Selección del golem:** abrir la tienda quita la unidad seleccionada; al cerrar hay que devolverla localmente. El clic izquierdo sobre él en combate podría abrirla sin querer.
- **Cámara y HUD:** la barra, las oleadas y el seguimiento dependen de `Game_Cam`; hay que pausarlos solo para ese jugador y sin alterar el estado de juego.
- **Texttags:** el mapa ya los usa en el HUD y el límite descrito es de unos 100; la tienda necesita unos 40 por jugador. Se compartirán para no duplicarlos.
- **Tecla A:** es la tecla nativa de Atacar. El controlador no ataca, pero hay que probarlo.
- **Fuentes externas:** bibliotecas de `TerrainDev/src` no se modifican; cualquier arreglo vive en la copia.

## 8. Próximo paso

Recibir las respuestas de la sección 3 y las correcciones a las tablas 4 y 5. Después, ejecutar la fase 0.

## 9. Estado y decisiones finales (1 de noviembre de 2026)

Implementado en v14a (ver `work/titulo-devmission-20261026/RESULTADO.md`). Estado: Validated; sin probar en partida ni en LAN.

Cambios sobre lo propuesto arriba, por decisión del usuario o por recomendación aceptada:

- Tres tiers por ahora, no seis: un modelo de misil por tier, igual en todas las categorías. T4-T6 quedan para cuando haya más modelos.
- Diez rondas en dificultad 1, acumulativas: cada una repite los tipos anteriores con menos unidades.
- Disparo rápido usa el intervalo de cada arma. Apagado, una bala sin movimiento artificial.
- Precios recalculados para diez rondas, tabla en `scripts/armas_v14a.py`.
- Sin rasgo de ralentizar: se sustituyó por crítico y área.
- Melee con el mismo cono de 120 grados en los tres tiers, para usar un solo modelo.
- Con la tienda abierta el personaje no recibe órdenes. Hasta v14b quedaba seleccionado el golem; desde v14c se deselecciona todo.

Pendiente: prueba en partida, LAN de dos clientes (la tienda toca `GetLocalPlayer`), 48 iconos de UI Design, adaptar el bot.

Actualización v14b: descanso de 30 s y pausa de la tienda de hasta 120 s por descanso, a petición del usuario.

Actualización v14c: tienda visible y alineada, munición y oro aumentados, disparo rápido sólo en subfusiles y rifles, giro antes de disparar en modo manual, recarga con decimales, cono que desaparece de golpe y selección en azul. Sustituye a "queda seleccionado el golem": ahora se deselecciona todo al abrir. Ver `work/titulo-devmission-20261026/RESULTADO.md`.

Actualización v14d: disparo rápido nativo en todas las armas, sin botón F; vida a 500 de oro en la tienda. Sustituye al modo manual de v14c.
