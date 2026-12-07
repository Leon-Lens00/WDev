# Dev Mission: misiones por wave y misión principal por mapa (propuesta para v30h)

Base prevista: v30g (`f1dd519e…`). Estado: **diseño cerrado** (sexta respuesta de Leon, 03/12). Nada construido.

## Pedido de Leon (03/12/2026)

- Al terminar el diálogo de llegada, baja desde arriba un cuadro largo:
  - arriba, «Misión a completar»;
  - debajo, el icono de la misión y lo que hay que hacer.
- Ejemplo de misión: rescatar supervivientes repartidos en los puntos de la tienda (`nPtA`), con el fuego de la tienda
  encima e indicadores en la interfaz.
- Si la wave acaba (mapa sin enemigos) sin completar la misión:
  - la misión fracasa y cuenta en el cuadro de resultados;
  - salen 4 cartas contrarias a las mejoras (valores negativos).
- Además, una misión principal de 3 waves por mapa:
  - su resultado también sale en el cuadro de resultados;
  - en la tienda, antes de «Tus mejoras», se muestra lo ganado gracias a ella.

## Piezas existentes que se reutilizan

- Indicadores en el borde del HUD: los de la bolsa (`Bolsa_Poner`, hasta 6 desde v24p).
- Fuego de la tienda sobre la unidad: la marca del golem (v26i/v26j).
- Puntos por mapa:
  - `nPtA` (10 de tienda), `nPtB` (zonas de munición) y `nPto` (oleada), de `DevTienda_DatosN` y `DevWave_MarcadoresN`.
- Fin de wave sin enemigos: `Ola_Tic` → `Ola_Premiar` (v30c). Ahí se decide «cumplida o fracasada».
- Cartas: `RefP_Jug` / `Her_Aplicar`. Las negativas serían las mismas mejoras con el valor cambiado de signo.
- Cuadro de resultados: `Punt_*`; ya existe `Punt_SonarMision`.
- Panel de 4 cuadros que baja: `Premio_Hud` (v30c). La misión usaría un cuadro largo propio con la misma animación.

## Misiones de wave recomendadas (cortas, una por wave)

Todas las cumple el equipo entero. Fracasan si la wave termina sin cumplirlas.

| Clave | Misión | Cómo se cumple | Coste de hacerla |
|---|---|---|---|
| RESCATE | Rescatar supervivientes | 4-6 unidades en `nPtA`, con fuego encima e indicador; un héroe se acerca 2 s y el superviviente se teletransporta fuera | bajo |
| BARRILES | Destruir barriles de natilla | 5 barriles en `nPto` que sueltan un común cada 15 s mientras sigan en pie; indicador en cada uno | bajo |
| MUESTRAS | Recoger muestras de Evo | los élites sueltan una muestra (como la bolsa); recoger N antes de que acabe la wave | bajo (usa la bolsa) |
| ZONAS | Tomar zonas | 3 zonas (`nPtB`) que se llenan estando dentro sin enemigos cerca; 20 s cada una | medio |
| PROTEGER | Proteger un objetivo | una unidad aliada (superviviente, carro, cristal) en el centro; los comunes la atacan; no debe morir | medio |
| CAZA | Cazar al élite marcado | un élite con marca huye hacia un borde; matarlo antes de 60 s | medio |
| CONTRARRELOJ | Jefes rápidos | matar a los dos jefes en menos de N s desde que salen | bajo |
| SIN CAÍDAS | Nadie cae | acabar la wave sin que ningún jugador pierda una vida | muy bajo |

## Sabor por mapa (cada mapa usa 3 de las de arriba con su nombre)

| Mapa | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| Swamped Temple | BARRILES: barriles de natilla | RESCATE: pescadores atrapados | SIN CAÍDAS |
| Ciudadela | RESCATE: peruanos sanos | MUESTRAS | CONTRARRELOJ |
| Gold Port | MUESTRAS: cajas de oro del capitán | PROTEGER: el barco mercante | CAZA: el contramaestre de EVO |
| Village Protectors | ZONAS: cristales del pozo, una por tramo | RESCATE: aldeanos | PROTEGER: el Pozo del Sol |
| Costa del Caribe | RESCATE: Militares del transporte | MUESTRAS: cajas del transporte | ZONAS: radiobalizas |
| Base militar | ZONAS: antenas de radio | BARRILES: raciones del comedor | SIN CAÍDAS |
| Campo de Yetix | RESCATE: pingüinos sanos | CAZA: el pingüino espía | CONTRARRELOJ |
| Selva Zandalari | BARRILES: tambores de guerra | ZONAS: tótems | CAZA: el chamán |
| Templo Zandalari | BARRILES: obeliscos del ritual | PROTEGER: Ivan herido / el cristal | CONTRARRELOJ: Kael'thas |

## Misión principal de 3 waves (una por mapa)

Va en el mismo cuadro, debajo de la de la wave, con su progreso.

Opciones:
1. **Todas las muestras**: recoger 30 muestras de Evo en todo el mapa (los élites y los jefes sueltan más).
2. **Sin dejar a nadie atrás**: completar las 3 misiones de wave.
3. **Equipo intacto**: acabar el mapa con al menos X vidas o sin que nadie se quede sin vidas.
4. **Por mapa** (más sabor): Gold Port, «el tesoro del capitán» (3 cofres escondidos, uno por wave); VP, «el pozo
   intacto»; templo, «Kael'thas sin aliados» (matarlo con el otro jefe ya caído), etc.

Recomendada: la 1 como base en todos los mapas (sencilla y unida a la historia de las muestras), y la 4 donde Leon quiera
más sabor.

Premio mostrado en la tienda antes de «Tus mejoras», p. ej.:
- 1 tier más en un arma;
- +1 pull de Armas y +1 de técnicas;
- una carta del tier siguiente.

## Cartas negativas (misión de wave fracasada)

- 4 cartas como las de «Ganaste 4 mejoras» con borde rojo y título «Misión fracasada»: 2 de Armas y 2 técnicas, con el
  valor en negativo (−3 % de daño, −4 % de área…).
- Se aplican con el mismo `Her_Aplicar` y un valor negativo. Hay que comprobar que ningún bono baje de 0: en
  `vida-mejora-y-restas` la vida negativa mataba.

## Decisiones de Leon (03/12/2026, segunda respuesta)

- Las misiones de wave propuestas le parecen bien (tabla de arriba).
- **Cartas malditas**, temporales:
  - wave 1 fallida → maldición durante la wave 2; wave 2 → wave 3;
  - wave 3 fallida → wave 1 del mapa siguiente;
  - misión larga fallida → todo un mapa completo.
- Maldiciones **fijas** (no los mismos valores de las mejoras en negativo). Ejemplos suyos:
  - la R hace sólo el 25 % de su daño; lo mismo para Q, W o E;
  - una técnica (Q, W, E o R) desactivada;
  - un par de armas con menos daño, o con la sobrecarga que se refresca más despacio.
- Las **monedas que sueltan los enemigos** (bolsas `nbg0+tipo` de `Bolsa_Soltar`: comunes en sus muertes previstas,
  élites previstas; tope 60, 60 s en el suelo) pasan a ser de la misión: muestras de Evo que cuentan para MUESTRAS y
  para la misión larga.
- **Tomar zonas**: un efecto circular en el suelo marca el borde del área.
- Algunas misiones usan los **puntos de aparición de enemigos** (`nPto`), p. ej. la misión larga (objetos repartidos por
  el mapa) y los barriles.

## Catálogo de maldiciones (fijas; salen 4 por fracaso, sin repetir las activas)

| Maldición | Efecto | Cómo se hace |
|---|---|---|
| Golpe débil (R) | la R hace el 25 % de su daño | factor por jugador en el daño de técnicas |
| Golpe débil (Q/W/E) | una técnica al 25 % | ídem |
| Técnica sellada | Q, W, E o R desactivada | ocultar o bloquear el botón (método SilenceEx de la memoria) |
| Armas oxidadas | 2 armas al −40 % de daño | factor en el daño por arma |
| Sobrecarga lenta | la sobrecarga tarda el doble en refrescarse | factor en el tiempo de sobrecarga |
| Recargas lentas | técnicas con recarga ×2 | ídem que las recargas de cartas |
| Piernas pesadas | −25 % de velocidad de movimiento | SetUnitMoveSpeed |
| Dash torpe | dash con el doble de recarga | ídem |
| Sin aliento | el héroe no se cura con nada: ni al acabar la wave, ni cajas, ni habilidades; las cajas de curación se ven rojas para él y no las puede usar | curación bloqueada por jugador; color local de las cajas |
| Maná seco | la R no gana maná por bajas | saltar la suma |
| Revivir lento | revivir 45 s (antes 30) | tiempo de revivir |
| Noche cerrada | menos luz alrededor del héroe | radio de la luz del héroe |
| Horda | +25 % de enemigos en la wave (para todos) | tandas |
| Élites furiosos | élites con +30 % de vida (para todos) | vida al aparecer |
| Sin munición | no salen cajas de munición | saltar las cajas |
| Codicia castigada | la próxima recompensa da 2 cartas en lugar de 4 | premio de la wave |

Las de equipo («para todos») afectan al grupo, no al jugador. Todas se quitan al acabar su duración.

## Decisiones de Leon (03/12/2026, tercera respuesta)

- Sin aliento: sin ninguna curación (fin de wave, cajas, habilidades). Recargas lentas ×2.
- Misión larga fallida: **2** cartas malditas (no 4) durante todo el mapa siguiente.
- Último mapa: los fracasos sólo bajan la puntuación.
- **Maldición distinta para cada jugador** (como las cartas). Lo que se ve distinto (cajas rojas) es local: hace falta
  LAN de 2 clientes para probarlo.
- **Sólo en Rush.**
- Consecuencia mía: Horda y Élites furiosos afectan a todo el equipo y no caben en maldiciones por jugador; quedan
  fuera del sorteo (podrían volver como castigo de equipo si Leon quiere).

## Cambios y agregados de Leon (03/12/2026, cuarta respuesta)

### 1. Cartas de recompensa en décimas
Comprobado en v30g (`Rush_Efecto`, `Rush_CarDes`): texto y efecto coinciden en **enteros**:
- daño de armas, sobrecarga y daño de técnicas: +1..+7 % por carta (`f = 0.01 * (q+1)`);
- área de técnicas: +2..+14 %.
Leon pide décimas: +0,1..+0,7 % (área +0,2..+1,4 %). Cambio previsto: `f = 0.001 * (q+1)` y textos con `Mut_Pc`. Es 10
veces menos. No hay registro previo de esa decisión en planes ni memoria: confirmar antes de aplicarlo.

### 2. Premio de la misión larga: 2 mejoras «de antes» que escalan
Gana 2 de la lista que elija Leon. Suben de tier como las armas en cada mapa, y las ya ganadas se ponen al tier actual.
Valores por tier T1..T7 (`Her_Tabla`, v30g):

| Nº | Nombre | Efecto | T1..T7 |
|---|---|---|---|
| 21/105 | Vitalidad / Fortaleza | vida máxima | 80..130 / 25..180 |
| 121 | Regeneración | vida por segundo | 2..20 |
| 122 | Armadura | armadura (+evasión) | 1..11 |
| 123 | Robo de vida | % del daño, vida por baja y por segundo | 1..7 |
| 124 | Curación al matar | vida por baja | 3..24 |
| 125 | Segundo aliento | 2 %/s de vida al salir el jefe, durante N s | 5..32 s |
| 27 | Evasión | % de esquivar | 5..25 |
| 23 | Golpe de suerte | % de crítico (×2) | 4..28 |
| 120 | Puntería letal | crítico | 3..28 |
| 20/108 | Filo / Afilado | % de daño de armas | 6..65 / 2..10 |
| 22/106 | Zancada / Paso ligero | velocidad | 10..100 / 3..21 |
| 24 | Impulso extra | +1 carga de dash (máx. 4) | 1 |
| 25 | Enfriamiento | −% recarga y +% distancia del dash | 10..42 |
| 78 | Dash largo | +% distancia del dash | 6..21 |
| 79 | Dash veloz | −% duración del dash | 5..17 |
| 81 | Pilas reforzadas | batería +25 % y +50 % al matar | fijo |
| 82 | Recarga rápida | +50 % de batería al matar | fijo |
| 19 | Radio | radio para coger bolsas, cajas y runas | 40..220 |
| 126 | Trébol | suerte en la calidad de las cartas | 2..18 |

Con Sin aliento activo, las de curación (121, 123, 124, 125) no curan.

### 3. Vuelven las mejoras de los enemigos (Mutación Evo)
- 8 por wave: 4 cartas de daño multiplicado, 2 habilidades nuevas y 2 parámetros (armadura, vida, velocidad…), como las
  `Mut_DesRush` de antes (6-9, 13, 17, 133-141, 148-149).
- Al terminar la wave, debajo de las recompensas (o maldiciones) del héroe, salen en fila como baraja que baja de
  arriba. Luego se mueven a su sitio de siempre, abajo a la izquierda.
- Duran hasta que caen los 2 jefes de la wave siguiente.
- Se aplican con BonusMod (objeto o habilidad de parámetro). Antes de que la unidad muera se le quita el objeto o el
  parámetro. Cuidado: un BonusMod negativo restaba de la base y mataba (memoria `vida-mejora-y-restas`), y v27s quitó
  BonusMod a propósito: medir coste con muchos enemigos.
- Valores distintos por clase: jefe, élite y común (antes un solo factor, p. ej. élites y jefe ×1,5).
- Se anuncian al empezar la wave en el texto grande («Mapa N - Wave T»): «Jefe: …, Élites: …, Comunes: …».
- Escalan por mapa con tiers, como lo dejamos: poco al principio y más con los tiers altos.

## Decisiones de Leon (03/12/2026, quinta respuesta)

- Décimas sólo en **daño de armas** (151) y **daño de técnicas** (153): +0,1..+0,7 %. Área de técnicas (154) sigue en
  +2..+14 %. La sobrecarga (152) no se nombró: sigue en +1..+7 % salvo que Leon diga otra cosa.
- Lista del premio de la misión larga (escala T1..T7, se pone al tier actual cada mapa):

| Mejora | Valor T1..T7 | Nota |
|---|---|---|
| Vitalidad | 80..130 (escala por revisar) | vida máxima |
| Fortaleza | 25..180 | vida máxima |
| Regeneración | 1..7 vida/s | +1 por tier (antes 2..20) |
| Armadura | 1..11 | |
| Robo de vida | 0,2..1,4 % | sólo daño de armas; +0,2 por tier |
| Curación al matar | 0,5..3,5 vida | sólo bajas con armas; +0,5 por tier |
| Evasión | 5..25 % | |
| Golpe de suerte | 4..28 % | sólo armas |
| Puntería letal | 3..28 % | |
| Afilado | 2..10 % daño de armas | no nombrado; Filo sí sale |
| Zancada | 10..100 velocidad | |
| Paso ligero | 3..21 velocidad | |
| Impulso extra | +1 carga de dash (máx. 4) | |
| Enfriamiento | 10..42 % | dash |
| Dash largo | 6..21 % | |
| Dash veloz | 5..17 % | |

- Fuera: Segundo aliento, Filo, Pilas reforzadas y Recarga rápida (linterna), Radio, Trébol.
- Total: **16** (15 si Afilado sale con Filo). Se reparte en 8 mapas (el templo no tiene mapa siguiente ni tienda) ×
  2 = 16: alcanza justo sin repetir. Si se quiere margen, una repetida sube +1 tier.

## Decisiones de Leon (03/12/2026, sexta respuesta)

- Filo entra: 17 mejoras para 8 premios × 2 = 16. Se sortean sin repetir; no hace falta regla de repetidas.
- Sobrecarga (152) y área de técnicas (154) se quedan en enteros; décimas sólo en 151 y 153.
- Vitalidad con escala pareja: 80, 120, 170, 230, 300, 380, 470 (antes 80, 120, 200, 320, 400, 110, 130).
  Filo tiene un salto parecido (6, 9, 15, 24, 30, 55, 65): avisado a Leon.

## Jefe final de la Ciudadela: el zombi «Peruano» de pattack (pedido 03/12)

- Hoy: raza 6 (peruanos), k 9 = «Peruano de la Montaña» (`ntrd` común, `ne09` élite, `nj0A` jefe), modelo
  MountainGiant. El jefe `nj0A` va a escala 3,71 (tamaño de jefe 858, `enemigos_v23e.JEFE_TAM`).
- pattack130 (original en `TerrainDev/maps/work/pattack-pruebas-20261123/src/`, sólo lectura): comunes «Peruano
  (Wave N)» `n001…n00D`, base `nzom` (Zombie), textura importada con la ruta del juego `Units\Creeps\Zombie\ZombieA.blp`
  = `block_39.blp` (256×256, comprobado a la vista). Icono BTNperuca (ya importado en v23e).
- Método (como v23e): copia del modelo del juego `modelos/razas-v25r/Zombie.mdx` → `war3mapImported\PeruanoZombi.mdx`
  con la ruta de textura cambiada a `war3mapImported\PeruanoZombi.blp` (block_39), y su `_Portrait` con la misma
  textura. El Zombie del juego no cambia.
- Tamaño: Stand del Zombie 98,9 de alto frente a 231,6 del MountainGiant. Para el mismo tamaño: jefe 858 / 98,9 = escala
  **8,68** (Montaña 3,71); común 2,34 y élite 3,74 (× 1,6). Selección en la misma proporción.
- Propuesta: cambiar todo el tipo k 9 (común, élite y jefe), no sólo el jefe, para que no convivan dos aspectos. Nombre
  «Peruano». También: modelo de la presentación del jefe, icono de la barra y nombre (como `jefe_pres_v23e`).

## Chat propio al centro abajo, estilo Dota 2 (idea de Leon, 03/12)

- Cada mensaje de jugador se captura (`TriggerRegisterPlayerChatEvent(t, p, "", false)`), se borra de la pantalla con
  `ClearTextMessages()` y se dibuja en texttags del HUD, al centro abajo: «Nombre: texto», nombre con el color del
  jugador. Hasta 5 mensajes; el nuevo entra abajo y empuja a los demás hacia arriba; con 5, el más viejo se va al
  momento. Cada mensaje hasta 3 renglones (`Mut_Envolver`/`Punt_Ancho`), más largo se corta con «…». Desaparecen solos
  a los ~10 s.
- Texttags: 1 por mensaje (los renglones van dentro con |n) = 5 en total. Cabe en el presupuesto de 100; medir el pico
  con el censo de v26y antes de entregar.
- Límites de 1.27b:
  - no hay forma de quitar un mensaje concreto: `ClearTextMessages` borra todos los textos del juego de la pantalla.
    Los avisos del mapa (`DisplayTimedText…`, 26 llamadas: «Has revivido», «Purga…», «Elimina a todos…») se pasarían al
    mismo panel para que no se pierdan;
  - el mensaje nativo puede verse un instante antes de borrarse (comprobar en juego);
  - el registro de mensajes (F12) y el sonido del chat siguen siendo los nativos;
  - no se sabe si se escribió «a todos» o «a aliados»; aquí todos son aliados;
  - los comandos que empiezan por «-» se borran y no se muestran.
- Dónde: comprobar que no pise la barra de abajo, la fila de «Ganaste 4 mejoras» ni el cuadro de charla.

## Más escalas de rachas con los sonidos de Dev Us Dimensional v0.76a (propuesta 03/12)

Origen: `/home/snz/Descargas/Dev Us Dimensional v0.76a.w3x` (sólo lectura; extraído a la carpeta temporal del trabajo).
Su sistema RDK tiene 13 sonidos; `RDK_RompeRacha.mp3` ya está en nuestro mapa (idéntico byte a byte). Los otros 12
son nuevos (MP3 44,1 kHz estéreo 192 kbps, 0,67 MB en total):

| Archivo | Dur. | Uso en Dev Us | Texto en Dev Us |
|---|---|---|---|
| RDK_Domina1 | 1,20 s | racha 25 | Killer Status |
| RDK_Domina2 | 1,33 s | racha 50 | Awesome! |
| RDK_Domina3 | 1,70 s | racha 100 | What a Monster! |
| RDK_Domina4 | 1,41 s | racha 150 | EXTREME! |
| RDK_Domina5 | 1,54 s | racha 200 | INSANE! |
| RDK_Domina6 | 1,36 s | racha 250 | GODLIKE |
| RDK_DotaA2 | 2,19 s | combo 20 (5 s entre bajas) | BRUTAL COMBO! |
| RDK_DotaA3 | 2,50 s | combo 30 | EXTREME COMBO! |
| RDK_DotaA4 | 5,03 s | combo 40 | ULTRA COMBO! |
| RDK_DotaA5 | 4,90 s | combo 50 | ¡Ha dominado a todos los enemigos! |
| RDK_RompeCombo1 | 2,48 s | muere con combo inicial | Combo inicial interrumpido |
| RDK_RompeCombo2 | 2,30 s | muere con combo alto | Blaze combo interrumpido |

Nuestro mapa hoy (v30g): racha 8 escalas de Dota (20, 45, 75, 110, 150, 195, 245, 300 y luego Beyond Godlike cada
50); multibaja 4 escalas (8, 14, 23, 35 bajas con menos de 3 s entre una y otra, luego Rampage cada 8); al morir con
racha ≥ 20, RompeRacha.

Propuesta (no se quita nada; se alarga por arriba):
- Racha: 6 escalas más tras Beyond Godlike (300): 360 Killer Status, 430 Awesome!, 510 What a Monster!, 600 EXTREME!,
  700 INSANE!, 800 GODLIKE (repite cada 100). Con 8 + 6 = 14 escalas.
- Multibaja: 4 escalas más tras Rampage (35): 50 BRUTAL COMBO!, 70 EXTREME COMBO!, 95 ULTRA COMBO!, 125 DOMINADO
  (repite cada 15). 8 escalas.
- Al morir con multibaja en curso: ≥ 8 RompeCombo1, ≥ 50 RompeCombo2 (además de RompeRacha si toca).
- Puntos de racha y `Racha_Max` siguen la misma regla con las nuevas escalas (las tablas de resultados las muestran).
- Pendiente de Leon: escuchar los audios (no los puedo oír) y confirmar que el texto de cada uno coincide; umbrales.

## Sonidos de KillZone Ver5.7c (propuesta 03/12)

Origen: `/home/snz/Documentos/KillZone Ver5.7c.w3x` (sólo lectura). El script está compactado; los nombres de los
imports se recuperaron con `wc3ctl mpq name-recover` a partir de los `CreateSound` (59 de 59). Ninguno es igual byte a
byte a los nuestros ni a los de Dev Us. Formatos mezclados (22–44,1 kHz, 32–320 kbps): se nivelan por RMS al integrarlos.

Cómo los usa KillZone (triggers `Sound_List`, `System`, `Next_Kill`, `Die`):
- Racha (`SPREE_SOUND[2..12]`, bajas de héroes sin morir): 2 Sed de Sangre (Bloodlust_SFX), 3 Matanza (Killing Spree),
  4 Asesino en Serie (Serial_killer), 5 Imparable (Unstoppable), 6 Dominación (Domination), 7 Enfermo Malvado (Wicked
  Sick), 8 Masacre, 9 Baño de Sangre (BloodBath), 10 Aniquilación (Annihilation), 11 Genocidio (Genocide), ≥12
  Legendario (Legendary).
- Multibaja (`SPREE_NEXT_KILL_SOUND[2..7]`, ventana 30 s): Double, Triple, Quad, Penta, Monster Kill, Rampage.
- **No hay sonido de racha perdida**: al morir sólo pone la racha a 0. Al morir un héroe suena una risa al azar
  (`LAUGH[1..5]`: HAHA, Risa pelotuda, Uhaha, Putazo, GarchandoAll) y un insulto al azar (`PUTEADA[1..10]`: Imbecil,
  Sabandija, LCL, LP, Sape, Vela, Yea!, AymiDios, Besame, LaputaQuetePario).
- Otros: Lets_get_it_on_SFX al empezar cada fase; Doom y SATAN en la habilidad Devil Link; Bell, HeartBeat, MIKAN y Devil
  Tinker Bell en habilidades; Zero (27,6 s) es música. Declarados pero nunca sonados: Fresh Meat, Kill Sound,
  RageQuit, Alarma Off, ALAM, Tip1/2.

Nuevos con sentido distinto de los que ya tenemos (Dota + Dev Us): Bloodlust, Serial killer, Masacre, BloodBath,
Annihilation, Genocide, Legendary (racha) y Quad Kill, Pentakill, Monster Kill (multibaja): ≈ 0,59 MB. Killing Spree,
Unstoppable, Domination, Wicked Sick, Double, Triple y Rampage repiten nombre con otra voz: no entran salvo que Leon
prefiera esa voz.

Propuesta de escalera combinada (intercalando, para que no queden escalas inalcanzables):
- Racha (21): 10 Sed de sangre (KZ), 20 Killing Spree, 45 Dominating, 60 Asesino en serie (KZ), 75 Mega Kill, 110
  Unstoppable, 130 Masacre (KZ), 150 Wicked Sick, 195 Monster Kill, 220 Baño de sangre (KZ), 245 Godlike, 300 Beyond
  Godlike, 360–800 las 6 de Dev Us, 900 Aniquilación, 1000 Genocidio (KZ), 1150 Legendario (KZ, repite cada 150).
- Multibaja (11, 3 s entre bajas): 8 Double, 11 Triple, 14 Quad (KZ), 18 Penta (KZ), 23 Ultra, 29 Monster (KZ), 35
  Rampage, 50/70/95/125 las 4 de Dev Us.
- Racha perdida: RompeRacha y RompeCombo1/2 como en la propuesta de Dev Us; opcional, una risa de KillZone al azar al
  romperse una racha ≥ 20 (los insultos quedan fuera salvo que Leon los quiera: son groseros).
- Pendiente de Leon: escuchar Fresh Meat, Kill Sound y RageQuit (sin uso en KillZone; no los puedo oír) por si sirven,
  p. ej. Fresh Meat para la primera baja de la wave.

### Decisión de Leon (03/12): KillZone entero, con grupos al azar

Leon: importar todo lo de KillZone tal cual, risas e insultos incluidos; los sonidos parecidos se agrupan y cada vez
sale uno al azar del grupo con su propio texto. Propuesta (pendiente de su sí):
- Racha, 13 escalas (D = Dota, K = KillZone, U = Dev Us): 10 Sed de sangre (K); 20 Killing Spree (D) | Matanza (K); 45
  Dominating (D) | Dominación (K); 60 Asesino en serie (K) | Killer Status (U); 75 Mega Kill (D) | Awesome! (U); 110
  Unstoppable (D) | Imparable (K); 150 Wicked Sick (D) | Enfermo malvado (K); 195 Monster Kill (D) | What a Monster!
  (U); 245 Godlike (D) | GODLIKE (U); 300 Beyond Godlike (D) | Legendario (K); 360 Masacre | Baño de sangre (K); 450
  EXTREME! | INSANE! (U); 550 Aniquilación | Genocidio (K), y luego este grupo cada 100.
- Multibaja, 10 escalas (3 s): 8 Double (D | K); 11 Triple (D | K); 14 Quad (K); 18 Penta (K); 23 Ultra Kill (D) |
  Monster Kill (K); 35 Rampage (D | K); 50 BRUTAL, 70 EXTREME, 95 ULTRA COMBO, 125 dominado (U).
- Muerte del héroe (como KillZone): una risa al azar (5) y un insulto al azar (10), separados ~1 s; si rompe racha ≥ 20
  o combo ≥ 8, antes RompeRacha / RompeCombo1-2.
- Ajuste final de Leon (03/12): First Blood se queda como está (primera baja de la wave). Fresh Meat es un anuncio
  aparte del mismo tipo para la primera élite muerta de cada wave (sin premio extra salvo que Leon lo pida). Risa e
  insulto al azar en todas las muertes, como KillZone. RageQuit sólo para quien muere, con el contador de revivir (sin
  vidas no suena). Orden: RompeRacha/RompeCombo si toca → risa + insulto → RageQuit, ~1 s entre cada uno.
- Calibre propuesto: si mueren varios héroes en menos de 2 s, sólo suena una risa e insulto (los demás muestran texto).
- Otros: Let's get it on al empezar cada wave (READY); HeartBeat local con vida < 25 %; Tip1/Tip2 al avisar de la misión. Kill Sound por escuchar.
- El azar se tira en el evento sincronizado (muerte/baja), nunca dentro de GetLocalPlayer.
- Peso: rachas K 0,97 MB, risas e insultos 0,90 MB, otros 0,37 MB, Dev Us 0,67 MB: ≈ 2,9 MB.

## Fases (actualizadas)

1. Cuadro de misión: textura larga que baja desde arriba con «Misión a completar», icono y texto, y debajo la misión
   larga con su progreso; seguimiento en el HUD.
2. Motor común: estado por wave, cumplida o fracasada en `Ola_Tic`, cartas malditas con duración (wave siguiente o mapa
   siguiente), filas nuevas en el cuadro de resultados y premio de la misión larga en la tienda antes de «Tus mejoras».
3. Primeras misiones: RESCATE, SIN CAÍDAS y MUESTRAS (con las bolsas convertidas en muestras), más la misión larga de
   muestras, para probar el ciclo completo.
4. Décimas de las cartas, premio de la misión larga (2 mejoras con tier) y mejoras de enemigos por clase con su baraja.
5. El resto: BARRILES y misión larga en `nPto`, ZONAS con círculo, PROTEGER, CAZA, CONTRARRELOJ.

## Indicador de CAZA (pedido de Leon, 03/12)

Al empezar la misión CAZA, el indicador del élite marcado sale **grande en el centro** de la pantalla, se encoge hasta su
tamaño normal y se va a su sitio en el **borde de la pantalla**, en la dirección donde está el élite (como los
indicadores del jefe, v24p, que ya se colocan en el borde según la posición). Después sigue en el borde mientras el élite
viva y no esté en pantalla. Se hace con la misma pieza de HUD del indicador (escala y posición interpoladas en ~0,6 s en
el paso del HUD, sólo visual en cada cliente). Fase 5, con la misión CAZA.

## Construido en v30h (03/12/2026). Estado: Validated (pJASS + reextracción), sin jugar

- Mapas: `TerrainDev-Titulo-v30h.w3x` (dd953899…, 83 029 003 bytes) y `TerrainDev-Titulo-v30h-lan.w3x` (c68c9001…).
  Base v30g f1dd519e…; `scripts/hacer-v30h.sh` (dos pasadas iguales, bytes-diff: cambian j, wts, w3u, w3b, imp y entran
  54 archivos: 6 del zombi y 48 sonidos; verify 1718 legibles). Lanzadores `entrar-v30h.sh` y `lan-v30h.sh`.
- Zombi «Peruano» en común, élite y jefe de la raza 6 k9 (Ciudadela), con la textura del pattack y escala del Peruano de
  la Montaña; presentación, icono de barra y nombre propios.
- Cartas 151 (daño de armas) y 153 (daño de técnicas) en décimas: +0,1 % … +0,7 %. Sobrecarga (152) y área (154) igual.
- **Vitalidad sin cambio:** la tabla efectiva (V24k_Cartas, tras Cua_Construir) ya es 25, 35, 50, 70, 90, 110, 130, pareja.
  Los 80/120/200/320/400 que se dijeron a Leon eran de la tabla vieja que se sobrescribe. La escala 80..470 queda como
  propuesta si Leon la quiere. Filo efectivo también es parejo (12, 18, 25, 35, 45, 55, 65).
- Valores reales del premio de la misión larga (para v30j): Fortaleza 25-180, Regeneración 2-20, Armadura 2-11, Robo 1-7,
  Curación 3-24, Evasión 5-25, Golpe 6-28, Puntería 6-28, Afilado 4-10, Zancada 20-100, Paso ligero 3-21,
  Enfriamiento 10-42, Dash largo 18/21 y Dash veloz 15/17 en T6/T7, Impulso 1. Las escalas pedidas por Leon (Regeneración
  1..7, Robo 0,2..1,4, Curación 0,5..3,5) se aplican en v30j.
- Rachas: 13 escalas de racha y 10 de multibaja con grupos al azar (texto del sonido elegido), sonidos de KillZone y
  Dev Us nivelados (mono 22050, 64k, ~-17 dB). Risa + insulto en cada muerte (una sola vez si caen varios en 2 s),
  RompeRacha/RompeCombo, RageQuit local con el contador, Fresh Meat en la primera élite de cada wave, Let's get it on al
  empezar la wave, latido local bajo 25 % de vida. Tip1/Tip2 y Kill Sound no entran todavía.
- **First Blood en Rush:** va por `Ronda_Numero`, que no cambia entre las waves 2 y 3 del mismo mapa, así que en Rush sale
  una vez por mapa (no por wave como se dijo). Sin cambio en v30h.
- Chat al centro abajo: 5 filas por jugador, hasta 3 renglones, borra el nativo con ClearTextMessages; los avisos del mapa
  pasan al mismo panel cuando el HUD está visible. Variante -lan con `-registro` (lat/v30h-lan-j<id>.txt).
- Luz del jefe en los dos jefes: desde v27e sólo la llevaba el A (o el B al morir el A); ahora el B lleva una segunda luz
  igual mientras viven los dos. Con dos jefes y hasta 4 héroes con luz se usan 6 de las 8 luces.
- Por comprobar jugando: parpadeo del chat nativo, ancho de renglón (46) y alto (20 px), choque con el aviso de refuerzo,
  escala del zombi, encaje de los sonidos y que la segunda luz no supere las 8 luces con 5+ jugadores.

## Construido en v30i (03/12/2026). Estado: Validated (pJASS + reextracción + verify), sin jugar

Pedido de Leon: First Blood en cada wave; marco del retrato de la charla; jefes al 20 % de las técnicas y +75 % de vida
por jugador; armas MVP (una +135 %, otra 100 %, resto 50 %, cuchillo siempre 100 %) bajo las misiones con más tiempo de
lectura; la risa tras la racha perdida y el insulto 1 s después de empezar la risa; y la v30i de misiones.

- Scripts: `scripts/v30i.py` (j), `objetos_v30i.py` (marco 'DCH1' = CharlaCaja sin panel de texto y con el hueco
  transparente; 20 iconos del juego 'DMB0'-'DMB3' y 'DMA0'-'DMAF'; 'Rdjv' 0,35 → 0,75), `lan_v30i.py` (sobre
  `lan_v30h.py`), `hacer-v30i.sh`, `entrar-v30i.sh`, `lan-v30i.sh`.
- Misiones fijas por wave (Rush): 1 Rescate (hasta 4 supervivientes 'nvil'/'nvlw'/'nvlk' en puntos de la tienda, con
  FountainOfSouls y localizador en el borde; 2 s junto a uno lo rescata), 2 Muestras de Evo (6 bolsas), 3 Sin caídas.
  Larga: 20 muestras en el mapa (las bolsas son muestras en el Rush). Valores provisionales.
- Cuadro «Misión a completar» ('DS1V' 600 × 222) baja en 0,5 s, dura 14 s; debajo, la fila de armas de la wave con
  «MVP +135 %», «100 %» y «50 %». Después, resumen a la izquierda (x 30, y 332-376) con la misión, la larga y las
  maldiciones activas. Fila «Misiones: Wave 1 … Larga …» bajo el cuadro de resultados (y 640).
- Fin de wave (Ola_Premiar → Mis_Fin): cumplida = 4 mejoras con título «Misión cumplida»; fracasada = 4 cartas
  malditas rojas (Mal_Cartas) para la wave siguiente (la 3 pasa a la wave 1 del mapa siguiente). Larga fracasada:
  2 maldiciones de 3 waves (todo el mapa siguiente), anunciadas en rojo en el cuadro de su wave 1. Último mapa (Esc_Final):
  sin maldiciones; cada misión fallida quita una estrella en Punt_Calcular.
- Maldiciones (Mal_Q[p*20+m] waves restantes, Mal_Pend pendientes): 0-3 R/Q/W/E al 25 % (Tec_FacAb × Mal_TecF),
  4 técnica sellada (SetPlayerAbilityAvailable de Tec_Puente con esa tecla), 5 dos armas −40 % (Arm_Calibrar),
  6 sobrecarga se enfría a la mitad, 8 −25 % velocidad, 9 dash ×2, 10 Sin aliento (Mis_Tic no deja subir la vida;
  cajas de vida rojas sólo en su cliente y no las coge), 11 sin maná por bajas, 12 revivir 45 s, 13 linterna 2 pasos
  menos, 14 cajas de munición rojas y sin uso, 15 Codicia (próxima recompensa con 2 cartas vacías).
  **La 7 (Recargas ×2) no sale**: 1.27b no permite alargar la recarga de una habilidad nativa.
- Jefes: Mvp_Golpe devuelve el 80 % del daño que no es de armas (Jefe_Resiste) y el MVP cuenta sólo el 20 %.
- Charla: marco a profundidad 396 delante del retrato (405/418), retrato al 92 %, nombre en y 717, renglones 742 + 21k.
- Sonidos de muerte: Mue_Paso no suena mientras haya un tipo 4 (racha perdida/combo roto) en la cola de rachas, y la
  risa cuenta 0,8 s de duración: el insulto entra 1 s después.

Mapas: `TerrainDev-Titulo-v30i.w3x` c5042f68…, `TerrainDev-Titulo-v30i-lan.w3x` be2674c0… (LAN de 2 clientes: lo
local son cajas rojas, cuadro, resumen y cartas malditas; `-registro` escribe `lat/v30i-lan-j<id>.txt`).

Sin comprobar: nada jugado. Mirar que el cuadro no choque con los avisos de racha (x 705/1125, y 76+), el tamaño de
los iconos de armas, que los supervivientes no queden dentro de paredes, el marco de la charla y el ritmo de
risa/insulto. Pendientes: Caza (indicador grande que se encoge al borde), barriles, zonas, proteger, contrarreloj,
premio de la misión larga (v30j) y mejoras de los enemigos (v30j).

## Construido en v30j (03/12/2026). Estado: Validated (pJASS + reextracción + verify), sin jugar

Pedido de Leon («sigue con esa version»): premio de la misión larga y mejoras de los enemigos (fase 4).

- Scripts: `scripts/v30j.py` (j), `objetos_v30j.py` (18 iconos del juego 'DME0'-'DMEH', copia de 'DC00'),
  `lan_v30j.py` (sobre `lan_v30h.py` + `lan_v30i.py`), `hacer-v30j.sh`, `entrar-v30j.sh`, `lan-v30j.sh`.
- **Premio de la misión larga (Lar_*)**: al acabar la wave 3 (Mis_Fin → Lar_Mapa, con Etapa_Hechas ya subido), si se
  cumplió la larga y no es el último mapa, cada jugador gana 2 de las 17 al azar sin repetir, al tier del mapa
  siguiente; en cada mapa suben todas las que ya tiene. Aviso en el chat y lo primero en «Tus mejoras» («Misión larga ·
  Nombre · Tn»). Valores T1..T7: Vitalidad 80-120-170-230-300-380-470, Fortaleza 25-45-70-95-125-150-180, Regeneración
  1..7 vida/s, Armadura 2-3-5-6-8-9-11, Robo de vida 0,2..1,4 % (sólo armas, en Mvp_Golpe), Curación al matar
  0,5..3,5 (sólo bajas con armas, en Racha_Muerte), Evasión 5-5-10-15-15-20-25, Golpe de suerte 4..28 (Her_Crit, que
  sólo usan las armas), Puntería letal 3-7-11-15-20-24-28 (Arm_BPrec, menos dispersión), Filo 12-18-25-35-45-55-65
  (Her_Filo), Afilado 2-3-4-6-7-8-10 (× en Arm_Calibrar), Zancada 10..100, Paso ligero 3..21, Impulso extra +1 carga,
  Enfriamiento 10..42 % (recarga), Dash largo 6..21 %, Dash veloz 5..17 %. Sin aliento corta robo y curación.
- **Evo de los enemigos (Evo_*)**: al acabar cada wave (Ola_Premiar → Evo_Sortear) salen 8 cartas: 4 de daño de 6
  (Garras afiladas, Sed de sangre, Furia del jefe, Aullido de la manada, Mordida, Calavera de élite; se multiplican),
  2 parámetros de 5 (Armadura, Vitalidad, Frenesí = vel. de ataque, Carrera = movimiento, Regeneración) y 2 habilidades
  de 7 (las pasivas del súper élite; sólo jefe y élites). Valores T1 por clase jefe/élites/comunes en v30j.py (p. ej.
  Garras 6/8/10 %, Furia del jefe 15/4/0 %), × 1 · 1,3 · 1,7 · 2,2 · 2,8 · 3,5 · 4,3 según el tier del mapa. Valen la
  wave siguiente (Evo_Empezar en Mis_Empezar). Cada unidad al salir (Mut_Aparece → Evo_Aparece) recibe daño con
  BonusMod sobre Mut_DanoBase, armadura, vel. de ataque y regeneración con BM_Add, vida con BM_VidaMax, movimiento con
  Mut_Velocidad y habilidades con UnitAddAbility; todo queda en Evo_Tab. Antes de morir (Mut_Muere → Evo_Quitar) se le
  quita lo de BonusMod y las habilidades; al caer los 2 jefes (DevJefe_Muere → Evo_Fin) se quita a todas las vivas,
  la vida conservando su proporción y nunca por debajo de 1. En el último mapa no hay sorteo tras la wave 3.
- HUD Evo: baraja de 8 cartas (200 × 104, x 225 + 210k, y 545) con título «Evo de los enemigos · próxima wave» bajo
  las 4 del héroe, entra con ellas; a los 7,5 s los iconos van en 0,6 s abajo a la izquierda (2 filas de 4, x 52 + 46k,
  y 450/496, con «Evo enemiga · próxima wave» o «activa» en y 420) y se quedan hasta que caen los jefes. Al empezar la
  wave, apartado bajo el cuadro de misión (600 × 120, y cuadro + 268) con «Jefe: …», «Élites: …», «Comunes: …».

Mapas: `TerrainDev-Titulo-v30j.w3x` c3687c85…, `TerrainDev-Titulo-v30j-lan.w3x` 3aed6237… (LAN de 2 clientes: lo local
es la baraja y el apartado del cuadro; `-registro` escribe `lat/v30j-lan-j<id>.txt` con Evo y premio de cada jugador).

Sin comprobar: nada jugado. Mirar que las cartas Evo quepan en la baraja (4 renglones a 0,0135), que la fila de la
izquierda no pise el resumen (y 332-376) ni el súper élite (y 561+), cuánto cuesta el BonusMod al salir muchas unidades,
que los jefes no pierdan vida de golpe al quitarse la Evo y que el daño de T6-T7 no sea excesivo (4 cartas de daño
multiplicadas llegan a ~×2,5 en T7). Valores provisionales. Pendientes: Caza (indicador grande que se encoge al borde),
barriles, zonas, proteger y contrarreloj.

## Construido en v30k (03/12/2026). Estado: Validated (pJASS + reextracción + verify), sin jugar

Pedido de Leon tras ver la v30j (ajustes) más la fase 5. Fuentes: `scripts/v30k.py`, `objetos_v30k.py`,
`puntos_v30k.py`, `lan_v30k.py`, `hacer-v30k.sh`; textura en `texturas/v30k/`.

Ajustes:
- **Armas MVP** bajo la barra de sobrecarga (x 150/250/350, filas y 268 y 356), con el porcentaje y el nombre del arma
  en el mismo texttag debajo de cada icono; sólo mientras se ve el cuadro. Ya no van dentro del cuadro.
- **Sin caídas** tolera 3 caídas del equipo (Mis_Caida); la 4.ª la hace fracasar.
- **Supervivientes** a escala 3 con el fuego azul (FountainOfSouls) en su origin; se rescatan a 260. Pingüinos en el
  Campo de Yetix, fusileros ('hrif') en la Base militar y la Costa del Caribe, aldeanos en el resto.
- **Sin la marca del golem** (FountainOfSouls del punto de la tienda) en el Rush.
- **Baraja Evo como la del súper élite**: tarjetas 'DSC0' de 309 × 57,68 tintadas de rojo con icono a la izquierda;
  bajan en 2 filas de 4 (x 960 + (k − 1,5)·320, y 545/611) bajo las cartas del héroe; se barajan 12 veces (una cada
  0,2 s, SupTic.wav, rotación de cartas sin azar); al irse las del héroe se encogen a ×0,72 en 0,6 s y quedan abajo a
  la izquierda en 2 columnas (x 135/367, y 640 + 46·fila; +340 si están las del súper élite). Textos en cada tick (en
  v30j no se veían por eso). Texto corto «J +N % · É +N % · C +N %» (Evo_CCorta).
- **Resultados**: esperan a que acabe la charla de los jefes (Chr_Fase, máx. 30 s); un 25 % más rápidos (Punt_T
  0,01875 Rush / 0,0125 normal); la muerte de quien menos puntos hizo sigue 0,35 s más (congela en Mvp_Fija + 4,156
  Rush / + 3,9375 normal).
- **Cristales y muestras**: en el Rush los enemigos sueltan «cristales de Evo» ('nDS0', CrystalShard azul, misión
  larga, mientras no esté cumplida) y, con la misión Muestras, además «muestras de Evo» ('nDS1', Glyph verde) y un 8 %
  extra de los comunes. No caducan; se van al acabar la wave (Bolsa_Vaciar, cuentan como perdidas). Indicadores de
  borde propios: icono 'DMB9' (cristal) o 'DMBA' (muestra) con esfera azul o verde (Mst_Poner); el cofre de las bolsas
  ya no sale en el Rush. No sueltan las unidades que llama el jefe (grupos 800) ni las de portales (grupo 0), vía
  Bolsa_Grupo en el manejador de muertes. Tabla de resultados del Rush 'DSP6' PuntTablaRush.blp con MUESTRAS y cristales.
- **Cuadro aparte para la misión larga** (600 × 104, centrado en cuadro + 180, tinte azul): «Misión larga del mapa»,
  progreso, premio y la maldición del mapa. El apartado Evo baja a cuadro + 302.

Fase 5:
- **Misión fija por mapa** (Mis_Plan[esc·3 + wave − 1]) con nombre de su historia (Mis_Sabor; vacío = genérico).
  El cuadro muestra «Nombre (Clase · Wave N)».

| Esc | Wave 1 | Wave 2 | Wave 3 |
|---|---|---|---|
| 0 Swamped | Destruir: Barriles de natilla | Rescate: Pescadores atrapados | Sin caídas |
| 1 Ciudadela | Rescate: Peruanos sanos | Muestras | Contrarreloj: Jefes de la Ciudadela |
| 2 Gold Port | Muestras | Proteger: Barco mercante | Caza: Contramaestre de EVO |
| 3 VP | Zonas: Cristales del pozo | Rescate: Aldeanos | Proteger: Pozo del Sol |
| 4 Base militar | Zonas: Antenas de radio | Destruir: Cajas de natilla del comedor | Sin caídas |
| 5 Campo de Yetix | Rescate: Pingüinos sanos | Caza: Pingüino espía | Contrarreloj: Yetix de natilla |
| 6 Caribe | Rescate: Militares del transporte | Muestras | Zonas: Radiobalizas |
| 7 Selva | Destruir: Tambores de guerra | Zonas: Tótems | Caza: Chamán |
| 8 Templo | Destruir: Obeliscos del ritual | Proteger: Fuente del ritual | Contrarreloj: Kael'thas |

- **Destruir (4)**: 5 objetivos en puntos nPto separados ≥ 600 ('nDB0' barriles; 'nDB1' tótem en selva y templo),
  1500 de vida, del jugador 8, sin moverse ni atacar; forma registrada en UnitHitShape (si no, las balas no chocan).
- **Tomar zonas (5)**: 3 zonas de munición separadas ≥ 1200, círculo SpellAreaOfEffect de 600 en el suelo (imagen) y
  fuego azul; 15 s con un héroe dentro y ningún enemigo vivo (dueños 8-13). Azul libre, amarillo tomando, rojo con
  enemigos, verde tomada.
- **Proteger (6)**: 'nDP0' fuente de vida (VP), 'nDP2' fuente de maná (templo), 'nDP1' cofre (resto), 4000 de vida, en
  un punto de tienda, del primer jugador activo, objetivo de la IA de oleadas (WaveAIRegisterTarget). Si muere, fracasa.
- **Caza (7)**: a los 8 s sale una élite de la raza en la zona de munición más lejana de los héroes, marcada
  (TalkToMe), velocidad 300, huye cada 2 s al punto más lejano. 60 s o se escapa y fracasa. Indicador 'DMB7' (Headhunter):
  0,6 s grande (×4) en el centro, en 1 s se encoge hacia su sitio y luego va al borde si no se ve (Caz_Poner).
- **Contrarreloj (8)**: 90 s desde que sale el primer jefe hasta que caen los dos (Mis_JefesFin junto a Evo_Fin).
- Si un mapa no tiene sitios para la misión, pasa a Sin caídas.
- Iconos 'DMB4'-'DMBA' (Barrel, HumanCaptureFlag, Defend, Headhunter, ScrollOfHaste, EnchantedGemstone, ShimmerWeed),
  todos del juego. Los localizadores de objetivos usan el icono de la misión.

Mapas: `TerrainDev-Titulo-v30k.w3x` 20a688d6…, `TerrainDev-Titulo-v30k-lan.w3x` 0659d68c… (LAN de 2 clientes:
`-registro` escribe `lat/v30k-lan-j<id>.txt` con misión, objetivos, cristales/muestras y la tirada Evo de cada cliente).

Sin comprobar: nada jugado. Mirar que las armas MVP no pisen otra cosa bajo la barra, el tamaño y la altura de los
objetivos y fuentes (escalas a ojo), que el círculo de zona se vea con la imagen tipo 2, que la élite de la Caza huya
bien por el terreno, que la IA vaya a por lo protegido, el ritmo de la baraja y la posición de las tarjetas a la
izquierda, y que la espera de los resultados no se quede colgada. Duraciones (Caza 60 s, Zonas 15 s, Contrarreloj
90 s), vidas (1500 / 4000) y el 8 % de muestras son provisionales. El tótem se llama «Tambor de guerra» también en el
templo (obeliscos).

## Construido en v30l (04/12/2026)

Sobre v30k (`20a688d6…`). Fuentes: `scripts/v30l.py`, `fuego_colores_v30l.cjs`, `efectos_v30l.py`, `lan_v30l.py`,
`hacer-v30l.sh`; efectos en `efectos/v30l/`. Estado: **Validated** (pJASS, dos pasadas iguales, reextracción por hash,
bytes-diff: cambian j, wts e imp y entran 5 archivos; verify 1725 legibles). Sin jugar.

- Fuego de la tienda teñido por misión: morado (infección) en el origin de los objetivos de Destruir y de la presa
  de la Caza; azul en los supervivientes; verde en lo protegido; dorado en el centro de las zonas. Textura de brillo
  `LavaLump2Gris.blp` (copia en gris de la naranja del juego). Los colores fijos del MDX van en rojo-verde-azul
  (comprobado con RedDragonMissile, FrostWyrmMissile y DivineShieldTarget): el original es naranja; el «fuego azul»
  que decía el texto del rescate en v30k no era cierto hasta ahora. Cada texto de misión dice su color.
- Indicadores: `UserInterface_ApplySkin` usa una orden y una unidad oculta no la cumple; el icono se cambiaba con la
  pieza oculta (salía el barril en el rescate). `Ico_Skin` la muestra un instante. Esfera del color de su misión.
- Cuadros: el de la wave de y 51 a 205 (860 de ancho, icono dentro) y el de la larga de 208 a 316, para no pisar la
  barra de vida del héroe (~330). El apartado Evo va bajo el héroe (483-653) con renglones partidos a ~60
  caracteres (`Chat_Partir`): el texttag se parte solo a ~500 px y se montaba.
- Armas MVP toda la wave bajo la sobrecarga y, debajo, el resumen: misión de la wave con progreso, la larga y las
  maldiciones. Texttags de las MVP sólo de las armas que hay (son locales).
- Tarjetas Evo: «+3 / +2 / +1 armadura» (jefe / élite / común) en la baraja y a la izquierda (×0,8, antes ×0,72);
  la leyenda en el título. Sin Caparazón espinoso (`Evo_Elegir` salta la 14).
- Por mirar al jugar: el tono de cada fuego, que el apartado Evo no choque con el chat de abajo (empieza en y 690 y
  sube), y que el cuadro alto no tape los avisos de racha.

## Propuesta de reparto Evo (04/12, pendiente de elección de Leon)

Leon ve redundantes 4 cartas de daño. Propuesta: 8 cartas en 4 grupos de 2 (daño, parámetros,
habilidades, conducta). Leon elegirá qué entra de las listas siguientes.

### Ideas nuevas de conducta
- Explosivos: al morir estallan y dañan a héroes cercanos.
- Manada: al morir uno, los cercanos ganan velocidad unos segundos.
- Sanadores: las élites curan a los enemigos de alrededor.
- Refuerzos: cada élite llega con 2 comunes más.
- Rabia: bajo 30 % de vida pegan más fuerte.
- Escudo: los primeros golpes que reciben no les hacen daño.
- Cazadores: persiguen al héroe con menos vida.
- Ladrones: sus golpes bajan la sobrecarga del arma.

### Mutaciones antiguas (Cua_Nom/Cua_Des 0-19 y 130-150 en v30l; v18x-v24y)
Oleada/conducta: Coloso (0), Escolta (1, jefe con 6 élites), Furia (2, jefe a media vida +150 % ataque
+90 % carrera), Corona (3), Ascenso (4, +3 élites por tipo), Promoción (5, 30 % comunes → élite),
Élite feroz (6), Último aliento (7, élites/jefe explotan), Piel gruesa (8), Marea rápida (9),
Veteranos (10, 3 tipos más viejos +90 % vida +75 % daño), Horda (11, +60 % unidades),
Curtidos (12; antes «Pocos pero fuertes»: un cuarto de unidades con ×2,5 vida y daño),
Espinas (13), Lluvia de flechas (14, distancia +38 % ataque), Red de pesca (15, raza +45 % ataque y
carrera), Asalto inicial (16, oleada antes y primeros +45 % carrera), Regeneración (17),
Estallido (141, 30 % explota al morir), Marea creciente (140, pasados 30 s +45 % vida +30 % daño),
Vanguardia (139, cuerpo a cuerpo +52,5 % vida +15 % carrera), Súper élite (150).
Stats jefe/élite/todos: 130-138 y 142-149 (Caparazón, Sangre eterna, Embestida, Élite robusta/furiosa/
ágil, Coraza, Colmillos, Frenesí, Amplificación, Coraza ancestral, Ira, Paso firme, Gigante, Tirano,
Élite blindada, Élite regenerante).

### Elección de Leon (04/12)
Conducta = las 8 ideas nuevas + antiguas 9 Pocos pero fuertes, 10 Curtidos, 11 Furia, 12 Escolta,
14 Ascenso, 15 Promoción, 17 Último aliento, 18 Estallido, 19 Veteranos (vida extra sobre la vida base,
sin aumentos), 20 Horda, 21 Marea creciente, 22 Asalto inicial, 23 Lluvia de flechas, 24 Red de pesca
(sólo los tipos que aparecen por primera vez en esa wave), 25 Vanguardia. 22 cartas en total.
- Ladrones: cada golpe baja unos segundos el tope de la sobrecarga del arma, así la barra se llena antes.
- Asalto inicial en v30l sólo duplica el goteo de aparición (Cua_Activa[9] en DevWave_Start); el +45 % de
  carrera de los primeros se perdió. Propuesta: primeros 20 s goteo ×2 y esos enemigos corren +45 %.
- Incompatibles en la misma wave: 9 con 20; Explosivos, 17 y 18 se reparten por clase (comunes / élites y
  jefe / 30 % al azar) y no salen juntos.
- Confirmado por Leon (04/12): Asalto inicial dura 10 s (goteo ×2 y +45 % carrera de esos enemigos).
  Toda mejora de vida en % (Veteranos, Vitalidad Evo, Pocos pero fuertes, Marea creciente, Vanguardia,
  Curtidos…) se calcula sobre la vida base (Bono_Base), sin sumar otras mejoras de vida.
  Red de pesca, exclusión Pocos pero fuertes/Horda y reparto de explosivos aceptados.
  Reparto por wave: 2 daño + 2 parámetros + 2 habilidades + 2 conducta. Siguiente versión: v30m.

## v30m: HUD de barajas, misiones y armas (pedido de Leon, 04/12)

Además de la Evo 2+2+2+2 y las 23 cartas de conducta (18-40; antes dije 22 por error):

### Cartas Evo (columna izquierda)
- Una sola columna (antes 2×4). Cuadro algo más alto: un texttag con 3 partes: nombre, frase breve
  (2 renglones como mucho) y valores.
- Orden de los valores invertido: común / élite / jefe. Cada clase con color propio, el mismo en la
  leyenda y en los valores.
- Color del cuadro por grupo (daño, parámetros, habilidades, conducta).
- Se esconden deslizándose a la izquierda durante la presentación de jefe y vuelven al acabar.

### Cartas de armas de la wave (3)
- Mismo formato de baraja: «MVP +135 %», «100 %» y «resto 50 %» (cuchillo siempre 100 %).
- Bajan al inicio de la wave junto a las misiones y luego van bajo el cuadro de vida del jugador.
- Se esconden con la presentación de jefe, al entrar a un mapa nuevo, y vuelven al empezar la wave.
- Recolocar el HUD izquierdo: panel de vida más pequeño; arma y sobrecarga bajo el indicador de
  tiempo/estado de wave; debajo la recarga del dash; luego las 3 cartas de armas.

### Cuadros de misión
- Una sola textura con los 3 tramos del cuadro (no 3 piezas), con el diseño de las cartas de baraja.
- Arriba: mitad izquierda misión del mapa (icono, detalles, muestras x/y); mitad derecha misión de la
  wave. Desaparece el cuadro grande de Evo (ya está la columna).
- Después se encogen al formato de carta pequeña y se apilan a la derecha (sólo progreso), sin pisar
  las barras de los 2 jefes.
- Fin de wave: barajas y misiones vuelven grandes al centro (la de wave cambia icono y texto, la del
  mapa actualiza el contador) y luego regresan a su sitio pequeñas.

### Pantalla de listos entre mapas
- Marcos rectangulares del retrato de la selección (no los cuadrados de icono); recolocar; arreglar
  que no se veían los retratos.
- Tiempo mínimo de 3 a 5 s.

### Las 4 mejoras del héroe
- Detalle en un texttag con renglones (ya es así).
- Tier junto al nombre: «Potencia (T3)».
- Icono grande: nativos de mejora: BTNStatUp (amarillo) para armas, BTNSkillz (cruz roja, aprender
  habilidad) para técnicas. Ambos existen en el MPQ.
- Fuera el icono pequeño de la derecha (arma o técnica concreta).

### Rescate
- Texttag sobre el superviviente con el tiempo que lleva el rescate (x,x / 2 s).

### Construida (04/12, Validated, sin jugar)
- `scripts/v30m.py`, `objetos_v30m.py` (iconos DMF0-DMF9), `lan_v30m.py`, `hacer-v30m.sh`, lanzadores
  `entrar-v30m.sh` / `lan-v30m.sh`. Mapas `TerrainDev-Titulo-v30m.w3x` (18af6d3c…) y `-lan` (1eee4c5c…).
- Conducta con valores fijos (no escalan por mapa). Explosiones: Explosivos 8+4T a 220, Último aliento 30+15T a 260
  (jefe la mitad), Estallido 12+6T a 200. Escudo 2/4/8 golpes (común/élite/jefe); no evita un golpe que mate de una vez.
  Promoción sin cambio visual. Asalto: intervalo /2 los primeros 10 s (`Evo_Tic` lo restaura).
- Las misiones y armas también se ocultan durante charla, diálogos y resultados (`EvoH_Oculto`).
- Retratos de la pantalla de listos: causa de que no se vieran sin confirmar; se recolocan al mostrarse.
- Texttags nuevos por cliente: Evo 9, misiones 3, armas 3 (antes Evo 12 + misiones 15 + MVP 3 → menos que antes);
  rescate 1 global por superviviente mientras avanza.

## v30n: ajustes tras ver la v30m (pedido de Leon, 04/12) — construido, sin jugar

- Misión de la wave y armas MVP en grande **17 s antes** de cada wave; la wave (y el sonido de inicio) arranca al
  acabar. La presa de la Caza no sale durante esos 17 s. Con 2 armas las tarjetas van centradas. El texto sobre el
  héroe se oculta mientras.
- Palabras clave de las misiones en color (verbo, fuego de su color, tiempos) y el progreso en amarillo.
- Baraja (mejoras del héroe y Evo) 17 s. Pausa total entre waves ≈ 34 s.
- MVP +150 %. Daño por segundo igual en cada tier para misil, subfusil, rifle, francotirador, escopeta y granada:
  690 · 990 · 1680 · 2580 · 4130 · 6680 · 10690. El cuchillo no cambia. Misil y granada siguen ganando contra grupos
  por su área.
- Nombre del tipo de arma (Subfusil, Rifle…) en las tarjetas y en el HUD.
- Panel de vida ×0,65; icono del arma, nombre, sobrecarga y dash pequeños a su derecha; tarjetas de armas debajo.
  Rachas 60 más a la derecha. Título de la wave en la esquina derecha, a la izquierda de las barras de los jefes
  cuando salen.
- Iconos de las tarjetas delante de su cuadro; indicadores del borde delante de todo; textos de tarjetas más arriba
  y los de las misiones pequeñas más a la derecha. El icono del indicador del rescate se pone ya visible.
- Listos: sin cuadros «?»; icono del personaje detrás del retrato, para que se vea algo aunque el retrato no salga.

## v30o: maldiciones en tarjetas, cristales y resultados con misiones (pedido de Leon, 04/12) — construido, sin jugar
- **Maldiciones:** una tarjeta roja por maldición (icono `Mal_Tex`, nombre, efecto y waves si dura más de 1), hasta 6,
  bajo las misiones pequeñas de la derecha (`MalC_Hud`, x 1740, y 460 + 62k). La tarjeta «Maldito: …» de `Mis_Hud` (k 2)
  queda apagada.
- **Cristales:** las élites que llama el jefe (grupos 1100+) no sueltan. Tope recogible por wave `Cri_Tope` = 7, 14 y 20;
  sueltan como mucho 3 más que lo que falta (10 en la wave 1). Al llegar al tope el resto se va con sus indicadores
  (`Cri_Cerrar` → `Bolsa_Tick`). En los resultados del Rush: recogidos sobre 20, perdidos = 20 − recogidos.
- **Resultados:** 4 cuadros bajo la tabla (waves 1-3 y mapa) con icono, logro y Cumplida/Fallida, uno cada 0,45 s tras las
  caídas. La fila de texto de misiones ya no sale en Rush.
- **Estrellas (Rush):** 4 misiones cumplidas 3, 3 dos, 2 una, menos 0. Las caídas sólo informan. Sin la resta del último mapa.
- **Premio por estrellas (todos):** 1 estrella 1+1 mejoras T1-T3, 2 estrellas 2+2 T1-T5, 3 estrellas 2+2 T7; tarjetas desde
  la izquierda con título. El MVP se retrasa 2 s si hay premio.
- **MVP (2+ jugadores):** 1 mejora de Armas y 1 de técnicas T7 sólo para él, desde la derecha; ya no da la carta extra T3+.
- **Menos puntos:** risa e insulto a la vez al caer (en vez de QuestFailed). Fuera del Rush sigue QuestFailed.
- **(Tn)** de las 4 mejoras del héroe: salía un tier menos; ahora T = calidad + 1.
- Variante LAN: `-registro` → `lat/v30o-lan-j<id>.txt` con cristales, estrellas, premio, MVP y maldiciones.

## v30p: ajustes tras jugar la v30o (pedido de Leon, 04/12) — construido, sin jugar
- Supervivientes y lo protegido sin Deambular ('Awan'): quietos.
- Armas: todas las tiers otra vez con el daño de la T1 (v27s); la tabla de v30n lo había pisado. Sólo suben con cartas.
- Maldiciones: fallar la wave 3 ya no maldice (salían justo antes de los resultados). La misión del mapa da sus 2 mejoras
  siempre y fallarla ya no maldice el mapa siguiente. Fallar las waves 1 y 2 sigue dando 4 maldiciones para la siguiente.
- Cristales: hasta 10 por wave, sin tope de recogida (con 10 en 2 waves, la 3 aún puede dar los 10 que faltan).
- Resultados: 10 s más al acabar el recuento y el MVP.
- 5 s tras limpiar la wave (`Ola_Gracia`) antes de cerrar la misión y sacar el premio.
- Proteger: cada golpe enemigo quita el 1 % de su vida máxima (100 golpes); otros daños se anulan. Zonas: cuentan con
  enemigos dentro.
- Texttags encima: zonas «Zona 7/15 s», objetivos y lo protegido «Vida N %», presa «Escapa en N s», contrarreloj
  «Quedan N s» sobre cada jefe.
- Caza: la presa con el doble de vida de una élite (ya era élite en w3u: vida ×6 y escala 1,6) y 90 s.
- Village Protectors: el cruce de zona va antes de la misión (`Tramo_Antes`), así se crea en la zona nueva; todas las
  cajas de munición activas desde el principio de cada tramo.
- Rachas: una tarjeta por jugador (lo nuevo del mismo jugador entra en la suya); la racha perdida corta su audio, entra
  delante y quita sus rachas pendientes; sus multikill pendientes salen después.
- Jefes: llamadas fijas (como con 1 jugador); sin portales: cada 15 s, 4 unidades de un mapa jugado salen del jefe con
  el efecto de llamada y el nombre del mapa 2 s, sin animación.
- Tus mejoras: también lo que está al máximo (las 2 mejoras de la misión del mapa siguen saliendo).

## v30q: ajustes tras jugar la v30p (04/12) — construido, sin jugar
- Pantalla de listos: retratos sin Langosta (la selección y la charla los crean sin ella y sí se ven); filas en Y 290 y
  625 (la segunda quedaba bajo la consola), nombre a -165 y estado a +155.
- Misión cumplida o fracasada: sin aviso en el chat; la tarjeta de la wave crece 4 s (`Mis_FinT`) con su icono, verde
  o roja.
- Chat: `ClearTextMessages` cada 0,05 s durante 1 s tras cada mensaje (el mensaje propio llegaba tras el borrado).
- Música de las waves 84 -> 91 (+8 %).
- Refuerzos (respuesta a Leon): jefe A 2 élites cada 45-52,5 s; jefe B 8 comunes cada 45-52,5 s; cada jefe además 4
  comunes de un mapa ya jugado cada 15 s (los antiguos portales).

## v30r: auditoría de rendimiento de las R y de texttags (04/12) — construido, sin jugar
- Yetix, Era de hielo (la R que bajaba fps): los pingüinos deslizantes golpean cada 2 pasos (antes cada paso; avanzan
  40 entre golpes con 110 de radio) y dejan camino de hielo cada 8 pasos (antes 4); impacto final con 4 caminos (antes
  8); el efecto de congelado sólo en congelaciones de 1 s o más (la lluvia congela 0,5 s a decenas a la vez y creaba y
  borraba un efecto por unidad en cada golpe).
- Lob, estampidas: como mucho 3 explosiones de sangre por paso (antes una por cada mordido).
- Shinigami (Infierno) y Tótem del trueno: la atracción mueve el doble cada 4 pasos (antes cada 2): misma velocidad, la
  mitad de búsquedas y de comprobaciones de suelo. Ivan (Ocaso): el frenado en 1300 cada 5 pasos (antes cada paso).
- Revisadas sin cambio: Fénix, Invoker, Soldado, Tauren/Cairne (efectos puntuales, sin búsquedas en cada paso).
- Texttags por cliente con 4 jugadores, peor momento de una wave (límite 100; al pasarlo se pisa el id 0 sin error):
  - v30q: ~116 en el peor caso. Comunes a todos: barras de enemigos 24, de héroes 4, objetivos 8, textos de la
    selección 10 (nunca se borraban), llamadas, revivir y Peruano ~9. Propios: 24 fijos (vida, ronda, arma, dash, avisos
    de luz y Refuerzo, Mutación Evo antigua y súper élite, aunque estén ocultos) más Evo 9, misiones 7, maldiciones 6,
    rachas 10 y chat 5.
  - v30r: ~94 en el peor caso y ~70 normal. Barras de enemigos 16; los textos de la selección se borran al salir del
    título; avisos de luz, Refuerzo, Mutación Evo antigua y súper élite crean su texttag sólo mientras se ven
    (`TT_Vivo`, que recupera texto y color de JefeTx). Diálogos, charla, tienda y resultados ya los creaban al abrirse.
- -lan: `-registro` anota qué avisos tienen texttag y el primer id libre (`Lan_TTLibre`; por encima de ~90 va justo).

## v30s: auditoría de Q, W, E y pasivas (04/12) — construido, sin jugar
- Invoker, anillo de Deafening Blast (E, el círculo de la 102 y los anillos de la R): buscaba en todo su círculo, hasta
  1000, en cada paso; ahora cada 2 pasos y en el último (es un disco: no se salta a nadie).
- Lob, sangrado (hasta 160 enemigos): la salpicadura de cada segundo sale en la mitad cada vez; daño y efecto fijo igual.
- Revisadas sin cambio: proyectiles de Tauren/Cairne, Fénix, Soldado, Yetix y Shinigami (radio 100-200 con grupo de ya
  golpeados), pasivas con recarga (0,25-3 s) de los 9. Empuje del Invoker y otros: comprobación de suelo por unidad y
  paso (necesaria para no atravesar paredes); se deja.
- Sin -lan: no cambia nada local.

## v30t: balance de técnicas por alcance (04/12) — construido, sin jugar
- Presupuesto por enemigo en T6 (Q 2900, W/E 2000, R 5800) por alcance: ×1,3 un blanco, ×1 área media, ×0,7 área
  grande o recorrido largo, ×0,6 casi toda la pantalla (Leon: las de área rinden más que las que recorren mucho).
- Se cambia Tec_Base (escala T6/Base). Suben: Invoker Q ×1,67, W ×2,8, E ×2,33; Fénix Q ×3,33; Yetix Q ×3; Lob Q ×1,67;
  Shinigami Q ×3,2. Bajan: R de Invoker ×0,3, Fénix ×0,36, Yetix ×0,47, Lob ×0,32, Shinigami ×0,35; Shinigami E ×0,4;
  Ivan Q ×0,45. Torreta 40 por ráfaga (~3300 en 20 s). Sun Strike y EMP pasivos a media área (400/350).
- Estimaciones por lectura del código (enemigo en medio del grupo), no medidas; Tauren/Cairne ya cuadraban.

## Guía del modo viaje (Rush) — hecha en v30u, 04/12 (sin jugar)
- Leon graba un vídeo jugando y lo envía; de sus fotogramas (con zonas recortadas) se arma una guía por páginas.
- Sale al inicio: imagen grande y botón Siguiente; tras la última página pasa a la selección. Tiempo de selección a 3 min.
- Cada página en 4 texturas (BLP pierde calidad en una sola grande).
- Botones Anterior y Saltar; cada jugador a su ritmo (LAN de 2). Cuando todos terminaron o saltaron la guía, el
  tiempo restante de selección baja a 1 min (si quedaba más).
- Por decidir al recibir el vídeo: número de páginas y texto en la imagen o en texttags.

### v30u construida (04/12, Validated, sin jugar)
- 7 páginas compuestas con recortes de los vídeos recording_2026-12-04_18.41.10 y 18.57.51 (guia-v30u/flujo.py):
  llegada, misiones y armas de la wave, ejemplo de misión (barriles), cumplir o fallar, combate (Evo con colores
  comunes/élites/jefes y R con maná), jefes al final de cada wave (usar el arma MVP) y resultados.
- Cada página 1196x598 en pantalla, 4 piezas 'DU<p><k>' (war3mapImported\Guia<p>_<k>.blp, 512x256, 2,3 MB) a
  profundidad 390. Título y botones dibujados en la imagen; los botones caen sobre las celdas 37-39 de la selección
  (Hero_OnHit los atiende con la guía abierta). Por jugador (escala local); «Lock in» oculto para quien lee.
- Selección 180 s; con todos fuera de la guía baja a 60 s. A 0 se cierra para todos.
- Arreglos: «Maldición del mapa:» vacía (null != "" en JASS) y «Armas · acumulable» en dorado.

### v30v (04/12, Validated, sin jugar)
- Leon (captura de v30u): la guía pequeña y con la selección detrás chocando con sus textos. Ahora va en una escena
  propia (X 7200, Y 8700, visión y fondo propios), con la cámara de la tienda para quien la lee; al salir, la cámara
  vuelve a la selección. Imagen de 1560x780 (4 piezas 'uids' de 780x390), botones con zonas de clic CuaHitBtn propias
  en (905, 696), (1091, 696) y (1275, 696). En X 7200 sus zonas de clic (no se pueden borrar) no pisan las de 4800.
- Mientras se lee no se ve el reloj de selección (está en la otra escena).

### v30w (04/12, Validated, sin jugar)
- Captura de v30v: borde de arriba bajo la barra superior y franja con terreno entre las columnas. Las piezas 'uids'
  de 780x390 se veían ~2,2 % más pequeñas (763 px): ahora se piden a 797,5x398,8 en las mismas posiciones. La imagen
  baja a y 46-826; zonas de clic a y 712.

### v30x (04/12, Validated, sin jugar)
- Leon: la guía mejor junto a la selección, con sus textos ocultos hasta terminar la guía. Vuelve a la escena del
  título a pantalla completa (y 46-826, 'uidb' a 390); mientras p la lee no ve ningún Tx_T ni el reloj; al salir le
  aparecen. Botones con zonas GuiaHitBtn.mdx (Z 1258, más cerca que las celdas) en (905/1091/1275, 712).
- Línea en las uniones: la textura se repite en el borde; guia_v30x.py copia la fila/columna de la unión en el borde
  opuesto de cada pieza.
- **v30y** (04/12/2026, sobre v30x): guía en 9 piezas por página (4 cuartos a profundidad 300, tiras de 64 px que tapan las uniones a 262/250 y cruce a 230), delante de las celdas de la selección; tamaño medido en la captura (alto pedido ×1,013, ancho ×0,978, y = 5,45 + 0,9633·py, x = px − 6): imagen en y 113-893, botones en (913/1092/1270, 802,7). El borde de cada cuarto en la unión se oscurece 8 px porque el motor repite ~1 % de la textura por cada lado. Sin jugar. v30y 2bc23b40…, v30y-lan b711f127…
- **v30z** (04/12/2026, mapa base v30x, script v30y + v30z): guía con un modelo por página (idea del HD Loading Screen de Softmints, uso libre): GuiaPagina.mdx con 28 superficies planas sin repetición de textura y 7 secuencias «Pagina N» (alfa por GeosetAnim, sin «Stand» para que no se sorteen en reposo), unidad 'uidq' opaca a profundidad 396; páginas con marco dorado y el contenido reducido dentro; pantalla 1500x750 en x 210-1710, y 62-812; botones (916/1085/1253; 743). Sin jugar. v30z 4df39a91…, v30z-lan 39d0eda5…
- **v31a** (04/12/2026, sobre v30z; jugada la v30z: marco y posición bien): «Siguiente» llevaba a la página 7 porque en el MDX una GeosetAnim sin marcas dentro del intervalo de una secuencia cuenta como visible (se apilaban todas); ahora cada página tiene una marca al inicio de las 7 secuencias. La guía crece al abrir y se encoge al terminar (0,3 s, suavizado; Guia_F con reloj de 0,02 s). Sin jugar. v31a 03610860…, v31a-lan 429af734…

## v31b (04/12/2026): entrada con 6 jugadores

- Con 6 jugadores (LAN v31a) la partida no arrancaba: `ConversationUI___Start` preparaba a todos en un hilo y el sexto
  pasaba el límite de operaciones (registro: `Game_On[5]` falso en los 6 clientes, sin diálogo ni wave, desync).
- Ahora `Ent_Jugador` (un `ExecuteFunc` por jugador) y `Ent_Montar` (bot, tormenta, diálogo) van en hilos propios.
- Quien no elige recibe un personaje libre al azar (`Ent_Libre`), no el de su color.
- v31b-lan: línea «entrada» en el registro (`j<id>+` = dentro; «montar ok» = diálogo montado). Prueba de 6:
  `scripts/lan6-v31b.sh`. Sin jugar.
- v31c: el personaje al azar tampoco repite una celda señalada (sin fijar) por otro jugador de la partida, que se la
  queda al entrar. Prueba de 6: `scripts/lan6-v31c.sh`. Sin jugar.
- v31c en LAN de 6: entrada correcta (`j0+ … j5+ montar ok`); nuevo desync al empezar la wave 1 (22:10:41), con las
  líneas comunes del registro iguales en los 6. Panel de diálogo descolocado en un cliente.
- v31d: retratos de la pantalla de listos colocados en todos los clientes (Lst_Ver los movía sólo en uno: desync al
  pasar de mapa); calibración del diálogo también a 1, 2 y 3,5 s. v31d-lan: traza «sync» cada segundo (jugadores,
  piezas, resto, asa y azar) para ver qué se separa primero. Prueba: `scripts/lan6-v31d.sh`. Sin jugar.
- v31d en LAN de 6: desync otra vez al mostrarse la misión de la wave 1; la traza sólo difiere en el asa (j4 y j5) en ese
  segundo. Causa probable: HealthBarsUpdate (cada 0,01 s) hacía el HUD de todos los jugadores en un hilo y con 6 pasa del
  límite de operaciones; las ramas locales cuestan distinto por cliente y el corte cae en sitios distintos.
- v31e: HUD de cada jugador en su propio hilo (TriggerEvaluate) y la parte común en otro. v31e-lan: línea «hilos» con
  empezados/acabados por jugador. Prueba: `scripts/lan6-v31e.sh`. Sin jugar.
- v31e jugada en LAN de 6 (22:42): sin desync; hilos del HUD completos en todos; trazas iguales. Error resuelto.
- v31f: lo pesado por jugador en fin de wave, resultados, tienda y listos va en un hilo por llamada (Cua_Mostrar,
  Cua_Ver, Shop_Cerrar, Lst_Entrar, ArmC_Cartas, Her_Cartas, Her_CartasExtra, Game_Volver, Rush_TecSubir,
  Rush_ArmNuevaDar); Punt_Tick y JefePres_Tick en hilos propios. v31f-lan: línea «hilos2» por función. Sin jugar.
- v31g: auditoría de hilos. Cada paso de cada técnica activa (Ink/Cop/Fnx/Ivn), del controlador (RapidPair) y cada
  carta/aviso/muestra/lanzamiento de wave en su propio hilo (69 funciones envueltas, ExecuteFunc). Las balas ya iban
  de 4 en 4 por hilo. v31g-lan: una línea «hilo Nombre ini/fin» por función usada. Sin jugar.
- v31h: texto de los cuadros de maldición 20 px a la derecha (se montaba sobre el icono). Sin jugar.
- v31i: diálogos en armonía. Llegada de la Ciudadela con el zombi Peruano (dialogo_v31i, story.mjs) y charlas tras los
  jefes al día: Peruano zombi, «probar» natilla, Shinigami sin repetir, Caribe→base, base→campo del oeste, Yetix ya
  sabe de su copia, templo sin repetir el final del epílogo. Sin jugar.
- v31j: barras de vida como modelo (diseño C elegido por Leon: fina, número encima, riesgo biológico rojo, ÉLITE/JEFE,
  paleta nebula). BarraC.mdx (404 secuencias: clase × 101 + vida) y BarraC.blp en barras-v31j/ (barras_v31j.py),
  unidad 'ubrc' sin billboard (plano a la cámara de 56°). 40 barras de enemigos (antes 16 texttags) y barra del héroe;
  el texttag del héroe lleva sólo el nombre (ya no las vidas). Sin jugar: falta ver tamaño, altura y orientación.
- v31k: barras BarraC más grandes (170 × 20, números de 34; barras-v31k) y la del héroe sin símbolo (secuencia en cada paso). Sin jugar.
- v31l: barras encima de todo (NoDepthTest/NoDepthSet) y cifras juntas. Sin jugar.
- v31m: SetUnitAnimationByIndex parece no pasar de 255 (jefe y héroe con número viejo en v31j-v31l): dos modelos de 202 secuencias, BarraC común/élite ('ubrc') y BarraJ jefe/héroe ('ubrj'); voladores +120. Sin jugar.

## v31n (05/12/2026): escala sólo al cambiar
- Diagnóstico de las caídas de la wave 2 (diag5-diag11, automáticos): no son hilos, barras, tabla de balas ni misiones.
  diag11 contó ~3.150 SetUnitScale/s con 1 jugador (2.900 de EvoH_Esc, cada 0,01 s aunque no cambie el tamaño);
  la interfaz de todos los jugadores se recalcula en cada cliente, así que se multiplica por jugadores.
- Regla: a 0,01 s sólo colocación; escala, color y texto sólo al cambiar.
- v31n.py: Esc_Si (recuerda la última escala por pieza) en EvoH_Esc, barra/icono del héroe y esferas de indicadores;
  las otras 234 llamadas pasan por Esc_Pon, que mantiene el registro al día. Medición: v31n-diag11. Sin jugar.

## v31o (05/12/2026): interfaz ligera para el intérprete

- Medición previa (v31n-diag13, 1 jugador, wave 2): ~87.000 entradas a funciones/s y ~33.000 vueltas de bucle/s;
  la cadena de colocación (win2World + 2 VECTOR3 + GetTerrainZ por pieza) y los textos colocados dos veces por
  pasada eran lo más caro. Coincide con perf (intérprete JASS 17-22 % del hilo principal). La escala de v31n no
  cambió los fps.
- v31o.py: HealthBars__Place y s__UIText_update proyectan en línea (1 función por pieza en lugar de 6);
  s__UIText_setPosition sólo guarda la posición con el reloj de la interfaz en marcha (UIT_EnReloj, desde
  ConversationUI___Montar); EvoH_Esc sin RMinBJ; Guia_Tic se detiene sin fundidos (Guia_Despierta lo reanuda).
- Pendiente: bucles de paneles (*_Hud) recalculando a 100/s; coste × jugadores; auditoría de GPT
  (work/titulo-devmission-20261026/auditoria-v31n/).

## v32 — rework de la interfaz (plan, 05/12/2026; sin construir)

Medido: con la interfaz apagada (v31o-diag14b) la wave 2 va a 62-66 fps estables; con ella, caídas a 27-43 (v31n-diag11).
Causa: el reloj de 0,01 s ejecuta ~20 paneles por jugador que deciden y colocan en cada pasada.
Modelo: InventorySys 1.4.1 (`Inventory_onDisplay`): un solo reloj, sólo coloca la lista de piezas visibles, la lógica va por eventos, el reloj se pausa sin paneles abiertos.
No copiar: su cálculo sólo para el jugador local (desync) ni sus fallos de lista y destrucción (skill, library-inventorysys-141.md).

1. Núcleo: registro de piezas (unidad o texto, cámara, x/y de pantalla, distancia, escala, visible, animación origen→destino y duración).
   `UI_Tick` a 0,01 s sólo coloca las visibles (colocación rápida de v31o) e interpola animaciones. Las ocultas salen de la lista y llevan `ShowUnit(false)`.
2. Interruptor único con tres modos:
   - `UI_Modo 2`: interfaz completa.
   - `UI_Modo 1`: sin interfaz, pero con la cámara del sistema a la misma altura y ángulo, siguiendo al héroe. No se calculan paneles y todas las piezas quedan ocultas.
   - `UI_Modo 0`: reloj pausado (menús o pruebas).
   Comando de prueba para cambiar de modo en partida.
3. Paneles por cambio: misiones, maldiciones, Evo, mejoras de enemigos, armas, rachas, puntuación, jefes y chat sólo cambian el estado de sus piezas cuando cambia algo (evento) o a 0,1-0,25 s si dependen del tiempo. Ninguno coloca nada.
4. Migración: núcleo y modos, luego misiones y maldiciones (las más caras), medir y seguir con el resto.
5. Cálculo común para todos los jugadores (no local). El coste ×8 se mide antes de tocarlo.

### v31p (05/12/2026, construida, sin jugar)
Habilidad 'AUIt' (U, casilla 0,1 del controlador): apaga o enciende la interfaz de quien la usa (UI_Off[p+1], común).
Apagada: no corre su HB_Jugador; sus piezas (grupo UI_G[p] desde HealthBars__Dummy) y las colocadas con su cámara suben a 5000; sus textos UIText se ocultan; barras sobre unidades con alfa 0 sólo en su cliente. Cámara del sistema igual.
No cubre: piezas creadas sin HealthBars__Dummy que no pasen por HealthBars__Place, ni texttags fuera de UIText.
Scripts: v31p.py, objetos_v31p.py, hacer-v31p.sh, entrar-v31p.sh, lan-v31p.sh.

### v32a (05/12/2026) — núcleo de interfaz, paso 1 (sin jugar)
- `scripts/v32a.py` sobre v31p. Mapas `TerrainDev-Titulo-v32a.w3x` (e7137b9a) y `-lan` (10cb4260).
- Registro de piezas (tabla handle → casilla, libre al salir): `HealthBars__Place` guarda el destino como desfase
  respecto al ojo de la cámara; `UI_Tick` (final del reloj de 0,01 s) sólo suma ojo + desfase interpolado.
  La orientación sólo se recalcula al cambiar (`UIC_Ver`, en `updateAxisMatrix`).
- Textos UIText: mismo desfase e interpolación.
- Interfaz por jugador (`HB_Jugador`) de 100 a 20 veces/s, escalonada por jugador; `HB_Comun` sigue a 100.
  Contadores de Evo, Misiones, Premio y Sup con `HB_Dt`.
- U apagada: cualquier pieza registrada se aparta (incluye nombres de jefes).
- Pendiente: Mis_Hud/MalC_Hud por cambio, resto de paneles, arreglos de Codex, medir.

### v32b (05/12/2026) — paso 2 (sin jugar). v32a jugada: "mejoro mucho, menos bajones".
- `scripts/v32b.py`. Mapas `v32b` (0dab29d6) y `-lan` (99e99c8a).
- Place/setPosition con el mismo destino sólo marcan la pieza viva (sin proyectar).
- Punt_Hud, Mut_Hud y MalC_Hud ocultos: una pasada y luego salen al momento.
- Codex: Esc_HT vaciado al desaparecer la pieza; Bolsa_Soltar respeta el tope 60; Ink_Tick no se pausa con Lgt_N/Shi_MalN.

### v32c (05/12/2026) — paso 3 (sin jugar)
- `scripts/v32c.py`. Mapas `v32c` (d12444f8) y `-lan` (86ee0aef).
- HB_Comun revisado: todas sus partes salen al momento si no están activas; se queda a 100 Hz (lleva tiempos por paso).
- Barras de enemigos: sólo se mueve el modelo visible; alfa por cambio (caché local, sólo visual).
- Arm_Latido salta jugadores ausentes; Mis_Tic2 sin la búsqueda sin uso; estampida de Lob con una búsqueda por paso.
- Quedan del informe: Evo_Tic (separar unidades con trabajo periódico), Yetix/Shinigami, medición ×8 en LAN.

### v32d (05/12/2026) — paso 4, informe GPT `work/auditoria-codex-V4JhnE/informe.md` (sin jugar)
- v32c medida: 607 s a 63,7 fps de media, casi todo a 66 (p99 23 ms).
- `scripts/v32d.py`. Mapas `v32d` (ff16fde3) y `-lan` (7fb3fae1).
- Piezas y textos en su destino con la cámara quieta: no se reescriben.
- Fallo de U corregido: el diálogo compartido (nombre, cuerpo, pista) ya no se oculta a todos.
- HB_Comun no lanza JefePres_Tick ni Punt_Tick inactivos. Registro LAN: `comun ui piezas/pico/casillas/textos`.
- Pendiente del informe: Mal_Hay/Mis_Hud por cambio, Mst_Poner con caché de bolsas, Recarga_Cerca, Barras_Heroes
  por cambio, Esc_HT al retirar piezas, textos con I2S por valor, U que reanuda fases antiguas.

### Recuento de piezas de la interfaz (lectura de v32d, 05/12/2026; sin medir en juego)
Unidades creadas por jugador (máximo; no todas visibles a la vez):
- Durante la wave, ~130: vida 2, wave 1, arma/sobrecarga/dash 12, misiones y armas MVP 15,
  indicadores en el borde 46 (rescate/barriles 12, muertes 12, bolsas 12, tienda 4, caza 2, jefes 4),
  Evo enemigo 16, maldiciones 12, rachas 20, barras de jefe 4, barra sobre el héroe 1, otras 1.
- Entre waves y pantallas, ~86: puntuación 28, cartas del héroe 32 + premio 8, mutaciones 9,
  presentación de jefe ~7, chat 2.
- Comunes: 40 barras de enemigos × 2 modelos (sólo se mueve 1 desde v32c) y el diálogo (~3).
Total: ~216 por jugador → ~1.730 con 8 jugadores + ~83 comunes. Lo que de verdad se mueve lo dirá
`comun ui piezas` en el `-registro` de v32d-lan.
Ideas para bajar el número: fondo+borde+icono de una tarjeta en un solo modelo; indicadores con
icono y esfera en una sola pieza; crear los paneles de pantalla (puntuación, cartas) al abrirlos.

## v32e en adelante — interfaz con pocas piezas (decidido con Leon 05/12/2026)
Meta: de ~216 unidades por jugador a ~15-20. Piezas ocultas: escala 0 sólo en local (visual, sin desync;
nunca ShowUnit local) y fuera del reloj de 0,01 hasta volver a mostrarse; se reutilizan.
- Residuos fuera: `Ronda_Icono` (siempre oculto) y `HealthBars__EnemyBars`.
- Jefes: sin barra, icono ni nombre; quedan sus 2 indicadores. Barra de vida del héroe fuera (vale la nativa).
- Texttags: rachas (estilo DotA 1); arma en la esquina = tipo de arma + barra `IIII` de colores (sobrecarga) en un
  solo texttag, sin icono; dash en texto; sobrecarga de luz en texto `IIII`. Reescribir sólo al cambiar el valor.
- Misión: una unidad en la esquina derecha con animaciones dentro (crecer al mostrar/recordar y volver) y las
  maldiciones debajo dentro del mismo modelo (animación activa si las tiene); detalles de la wave en texttag a su
  derecha.
- Recompensas: un modelo, 2 cartas que dan el doble, icono fijo, salen de arriba.
  Mejoras de jefe: un modelo, 4 cartas, 1 por grupo de Evo_Sortear (daño 0-5 rojo-naranja, parámetros 6-10 azul, habilidades 11-17 morado, conducta 18-40 amarillo; hoy 2 por grupo) con riesgo biológico, salen de abajo.
  Los texttags hacen la animación de baraja; al terminar todo se oculta (ya no va a la izquierda baja).
- Armas MVP: una unidad con los 3 cuadros; animación en fila y animación al apilarse a la izquierda; sin iconos.
- Resultados: cuadros de misión animados; escudo en lugar de icono.
- Indicadores: 1 por misión (el objetivo más cercano fuera de pantalla; al entrar en pantalla pasa al siguiente),
  1 de muestras Evo, 2 de jefes.
- Presentación de jefe: 3 elementos. Fondo oscuro con ráfagas y WARNING arriba al centro (un modelo), y los 2 jefes
  a la misma escala, uno desde la izquierda y otro desde la derecha hasta juntarse al centro; nombres en texttag
  debajo.
- Mismo método para el resto: puntuación/resultados (28 piezas) en un modelo + texttags; cartas del héroe (32)
  pasan a las 2 recompensas; mutaciones (9) y premio de la misión larga (8) en el modelo de baraja; chat en una
  pieza; piezas del tutorial se eliminan al cerrar la guía; barras sobre enemigos de 2 modelos a 1.
- Cuidado: texttags de rachas cuentan en todos los clientes (tope 100; recontar). Elegir objetivo del indicador
  con datos comunes (no GetLocationZ, que es asíncrona).
Orden: v32e sin modelos nuevos (residuos, jefes, barra del héroe, texttags, indicadores, escala 0);
v32f+ un modelo animado por versión (misión, baraja, armas, presentación, resultados).
- Mejoras de enemigo: 4 por wave (1 por grupo) en lugar de 8, para que se lean mejor (Leon, 05/12/2026). Valor de
  cada carta sin cambiar salvo que se pida; los enemigos quedan algo más débiles que con 8.
- Precauciones: indicador con histéresis (no saltar entre dos objetivos casi a la misma distancia); sin barra de
  jefe, poner % de vida en el texttag del indicador del jefe o junto a la wave.

### v32e (05/12/2026) — primera parte sin modelos (sin jugar)
- `scripts/v32e.py`. Mapas `v32e` (28fc3d51) y `-lan` (641a241e).
- Panel de vida fuera; esquina superior izquierda: arma (tipo + tier + 20 palitos de sobrecarga, rojos al
  bloquearse), dash (`Dash xN` + recarga) y luz (`Luz N%` + 10 palitos). Sin iconos ni barras.
- Jefes: sin barras, iconos ni nombres; «Jefe(s) N%» bajo la wave; la wave no se corre.
- Rachas: sólo los dos texttags que ya tenían.
- Un localizador de misión y uno de muestras Evo: el más cercano fuera de pantalla, margen ×0,7 en distancia².
- 4 mejoras de enemigo por wave (una por grupo).
- Pendiente: escala 0 local para ocultar (llega con los modelos de v32f; hoy las ocultas ya salen del reloj
  por el registro y ShowUnit es global, sin desync); quitar las unidades ya sin uso al crearlas.

### v32f (05/12/2026) — piezas ocultas sin soporte de movimiento (sin jugar)
- `scripts/v32f.py` (+ `v32f-nombres.txt`). Mapas `v32f` (8f818502) y `-lan` (afe27782).
- Hud_Ver(false): oculta y saca del reloj al momento; la pieza se queda donde estaba. Oculta, Place sólo apunta
  el destino. Hud_Ver(true): la pone en su destino en ese paso, vuelve al reloj y se muestra.
- 57 ShowUnit directos de la interfaz pasan por Hud_Ver. Barrido cada 10 s de casillas de piezas borradas ocultas.
- Las piezas son de su jugador (alfa 0 para los demás), así que nadie más las ve aunque se queden en el mundo.
- Siguiente: modelos animados (misión + maldiciones, baraja, armas MVP, presentación, resultados).

### v32g (05/12/2026) — cuadros de misión y armas MVP en un modelo cada uno (sin jugar)
- `cuadros_v32g.py` (MisCuadro.mdl 39 secuencias, ArmCuadro.mdl 8), `objetos_v32g.py` (upmM, upmA), `v32g.py`.
  Mapas `v32g` (04c94148) y `-lan` (5a700f6b).
- MisCuadro: mapa + cristal, wave (amarilla/verde/roja) + icono de misión por piel 31, hasta 6 maldiciones con icono
  BTNCurse bajo los pequeños. Recorrido grande<->pequeño (0,6 s) grabado en los huesos; dos poses grandes (normal y con
  premio). ArmCuadro: 2 o 3 tarjetas, fila <-> columna, sin iconos de arma (texto 160 px a la izquierda del centro).
- 26 unidades por jugador -> 2, fijas en el centro de la pantalla; Mis_Hud sólo cambia la secuencia cuando toca.
- Pendiente: baraja (premio arriba + 4 mejoras de enemigo abajo), presentación de jefe en 3 elementos, resultados.

### v32h (05/12/2026) — baraja y resultados en un modelo
- Baraja.mdx ('upmB', BarM): 2 cartas de recompensa que bajan desde arriba (Armas con StatUp, técnicas con
  Skillz; maldiciones en rojo con BTNCurse) y 4 cartas Evo que suben desde abajo (una por grupo, con su color y
  el símbolo de riesgo biológico BioIco.blp). 12 secuencias: (maldición·2 + Evo)·3 + fase (entra/quieta/sale).
  Al terminar los 17 s se esconden; ya no hay columna abajo a la izquierda.
- Recompensa: 2 cartas que valen doble (se aplican dos veces, nombre con «×2»); con Codicia castigada valen
  una vez. Maldiciones: 2 por wave fallada (Mal_Sortear(p, 2, …)). Títulos «Ganaste 2 mejoras dobles».
- Resultados.mdx ('upmR', ResM): 4 cuadros de misión con escudo (BTNDefend) que aparecen cada 0,45 s con un
  pequeño salto; color por resultado (54 secuencias).
- Fuera por jugador: Premio_Bg/Ico (8), Evo_Bg/Ico (16), PuntM_Bg/Ico (8) → 2 unidades.
- Mapas: TerrainDev-Titulo-v32h.w3x `2374f57f`, -lan `43306038`. Validado (pJASS); sin jugar.
- Siguen: presentación del jefe en 3 elementos y el resto (puntuación, cartas del héroe, barras de enemigos).

### v32i (05/12/2026) — presentación del jefe en 3 elementos
- Fondo JefePresFondo.mdx (jefe_fondo_v32i.py): WARNING arriba al centro (961, 110); franja quieta en (961, 655).
- Jefe A entra por la derecha y B por la izquierda, los dos a su escala completa; se acercan al centro y salen
  cada uno por su lado. Sin B, A queda en el centro.
- Nombres en 2 texttags locales bajo cada jefe (nombre de la unidad sin «Jefe: »), sin JefeTx (no se oscurecen);
  fuera las 2 imágenes 'YN' por jugador.
- Mapas: v32i `0874ed39`, -lan `7e1988d6`. Validado (pJASS); sin jugar.

### v32j (05/12/2026) — durante la wave, más ligero (sin jugar)
- `scripts/v32j.py`, `barras_v32j.py`, `cuadro_mision_v32j.py`. Mapas `v32j` (65e68956) y `-lan` (4634d896).
- Cuadro de la wave con icono fijo: pergamino sellado del juego (BTNScroll) en MisCuadro.mdx; sin Ico_Skin.
- Barras de enemigos: una unidad por hueco (BarraC.mdx de 253 secuencias: común 0-100, élite 101-201, jefe
  202 + vida/2, cada 2 %); 40 unidades menos. Clase y altura base guardadas al asignar el hueco.
- Barras de héroes: alfa sólo al cambiar. Chat del juego (fuera panel propio, borrado y 5 filas por jugador).
- Mal_Hay sólo si el panel puede verse; Recarga_Cerca no recorre zonas con la maldición de recarga.
- Leon (05/12): terminar sólo lo que se ve en combate; lo demás después.
- Pendiente para después (fuera de combate): resto de resultados (cuadro principal y lateral, estrellas, premio
  por estrellas, MVP), cartas del héroe a las 2 recompensas, mutaciones y premio de la misión larga al modelo de
  baraja, piezas del tutorial eliminadas al cerrar la guía, quitar destructables 'YN' sin uso, escala 0 local,
  I2S/anchos por valor (Ronda_Hud, Mut_Hud, Punt_PosC), cachés de bolsas (Mst_Poner), medición LAN con 8.

### v32k (05/12/2026, hecho; sin jugar)
- Arma (con barra de sobrecarga), dash y luz en el texttag del nombre sobre el héroe (4 renglones, se reescribe sólo
  al cambiar); fuera los 3 textos de la esquina.
- Cuadros arriba: armas MVP en columna arriba a la izquierda (y 64+44k); misiones arriba a la derecha (y 75/147) y
  maldiciones debajo (215+62k, máx. 2). Texto de wave y de jefes alineado a x 1575, a la izquierda de las misiones.
- Piezas HUD ocultas con escala 0 (Hud_Ver / Hud_Oculto, marca en UI_HT 1/2) en lugar de ShowUnit: ShowUnit volvía
  seleccionables las piezas Locust (círculo y retrato vacío 1/1). Esc_Si/Esc_Pon guardan la escala sin aplicarla
  mientras están ocultas. Tutorial y precarga de la presentación siguen con ShowUnit (fuera de combate).
- Habilidades (mismo daño total, menos ticks y efectos): R de Ivan sin anillo de polvo cada 0,5 s, frenado cada 1 s,
  ráfagas cada 0,6 s con 2 efectos; E del Fénix (rayos) choque 1 vez por vuelta, rayo cada ~1 s ×4, fuego y
  destello a la mitad; R del Tauren rocas cada 18 pasos ×2 y un anillo final; R de Cairne rayos cada 18 ×3, kodos
  buscan cada 4, un anillo final; R de Shinigami atadura cada ~1 s ×3 y atracción cada 8 ×2; estampida de Lob 1
  explosión por paso. Invoker, Soldado y Yetix revisadas sin cambios (pasos ya espaciados).
- Pendiente: Q/W/E y pasivas del resto con el mismo criterio.

### v32l (05/12/2026, hecho; sin jugar)
- Arreglos de la escala 0 de v32k: héroe invisible (se ocultaba con escala y se mostraba con ShowUnit), cuadro del
  diálogo sin verse y esfera del jefe enorme (su escala no se guardaba). Escala 0 sólo para piezas de interfaz
  (dueño CAMERA_DUMMY_PLAYER); el resto vuelve a ShowUnit. Todo ShowUnit posterior pasa por Hud_Ver (98 llamadas).
  Al mostrar: escala guardada, la del objeto (usca, 377 tipos) o 1.

### v32m (05/12/2026, hecho; sin jugar)
- Medido: al seleccionar un mapa en la lista, el juego lee el archivo entero dos veces (medir-seleccion.sh): el cuelgue
  crece con el tamaño. Meta de Leon: 10-20 MB.
- Fuera la Costa del Caribe (6) y la plantilla Zandalari, selva (7) y templo (8): terreno al relleno del rincón, 23.843
  doodads, 215 tipos de w3d y 38 de w3b propios, 276 importados (terreno_v32m.py). 85,5 -> 77,4 MB.
- Rush 0 1 2 3 4 5; el campo de Yetix (5) es el final. Código de 6-8 sin uso (tiendas, puntos, razas, diálogos).
- Pendiente de decidir: progresión a 6 mapas (tiers hasta T7, armas por mapa), música de 7-9 (temas 7/8, 15-17)
  y razas/dinos/presentaciones sólo de esos escenarios (~6 MB más), música y voces (~25 MB), modelos de unidades.

### v32n archivos (06/12/2026, parche listo; mapa sin armar, script sin tocar)
- Leon: «primero quita los modelos y lo que mencione, el script aun no, te voy a dar un nuevo flujo para la intro».
- scripts/archivos_v32n.py (sobre los archivos de v32m; dos pasadas iguales). Fuera 476 archivos, 38,6 MB comprimidos:
  música 12,1 (quedan OleadaTema1..10), jefes por raza (modelos, barras y nombres) 12,0, intro/título/modos/
  estrategia/selección/guía 11,1, dinosaurios 2,5, restos Zerus 0,9. Quedan TitleDummy*, Nebula_PlusZ (tienda, cartas,
  listos), ReadyNebula, retratos, JefePresFondo/JefeRayo, PresTema y los círculos del juego.
- Audio recodificado con el mismo nombre: mp3 y wav a mono 22050 Hz 32 kbps (wav = MP3 dentro de WAV, formato 0x55):
  9,9 -> 2,2 MB. Sin probar en el juego: si algún wav no suena, renombrar a .mp3 en el script al rehacerlo.
- Mapa estimado ~31 MB. El script sigue nombrando lo quitado (intro, Ronda_TemaIndice 11-17, DialogoTema): se rehace con
  el flujo nuevo de intro de Leon antes de armar.
- v32n limpieza (06/12/2026): 51 modelos de unidades/efectos sin uso (sólo precargados o sin nombrar) y 16 texturas propias
  fuera en archivos_v32n.py (SIN_USO_V32N); 0,86 MB comprimidos. Lista en devmission-limpieza-v32n.md. Mapa estimado 28,5 MB.
  Precarga_Todo aún los nombra: limpiarla cuando se toque el script. Sin armar.
- v32n paneles (06/12/2026): 9 paneles 512x512 de tienda, cartas y mutaciones (ShopPanelL/C/R, ShopWindow, CuaCarta,
  CuaPanel, CuaDetalle, CuaMutCarta, CuaMutDes) de paleta a BLP JPEG calidad 75 en archivos_v32n.py: 1,79 -> 1,02 MB,
  a la vista igual (comparado a tamaño real). Mapa estimado 27,9 MB. Sin armar ni jugar.
- v32n sólo Rush (06/12/2026, parches listos; mapa sin armar). El mapa queda exclusivo del modo Rush, sin tienda vieja
  ni tutorial del Tauren. Orden de parches sobre v32m/war3map.j:
  1. scripts/rush_v32n.py J_IN J_OUT [INFORME]: Rush_Modo=true y ArmC_TiendaVieja=false como constantes, condiciones
     plegadas (127 funciones), Shop_Construir sin piezas/pistas viejas, Shop_Abrir y Shop_Clic sólo cartas (Shop_Hit
     sigue: lo usan las pistas de las cartas, tipos >= 40), Tut_Begin/Tut_Entrar -> Inicio_Arranque/Inicio_Entrar sin
     desvío Tut_TrasTitulo; 685 funciones y 564 globales inalcanzables fuera (143 vivas antes: 74 Tut_, 25 Shop_ y
     Her/Cua/Mut/Sup/Ref del modo normal). 244.356 -> 232.8xx líneas.
  2. scripts/archivos_v32n.py: lista SOLO_RUSH (41 archivos: paneles y botones de tienda vieja, ShopHit*, retratos
     dgo0/dts0/dcs0, TutMano/Foco/Panel/Mira/Casilla, EscCirculo0-2, M3D_*.mp3, PuntFanfarria.wav, BossNereus,
     BossTitle/Orn, BTNHydra, HeroColon, KoboldDigger...). Paneles JPEG sólo 6 (sin ShopPanelL/C/R). 600 archivos fuera.
  3. scripts/precarga_v32n.py J_IN J_OUT MANIFIESTO: Precarga_Todo sin las 133 líneas de archivos quitados.
  pJASS correcto y dos pasadas idénticas en cada paso. Mapa estimado 26,6 MB. Quedan en w3u/w3b los objetos de la
  tienda vieja (sin uso; inofensivos). Pendiente: flujo nuevo de intro (Leon), música 1-10, presentación de jefes.
- v32n precarga sin Preload (06/12/2026): precarga_v32n.py además quita todo Preload/PreloadEnd de Precarga_Todo; 105
  modelos que sólo tenían Preload pasan a DestroyEffect(AddSpecialEffect(..., x, y)) en (-13000, -7000); 230 efectos
  precargados en total. Sonidos siguen con Son_Calentar/Racha_Registrar en partida. pJASS y dos pasadas iguales; sin jugar.
- v32n diálogos con SubString (06/12/2026): scripts/dialogo_v32n.py J_IN J_OUT, después de precarga_v32n.py. Antes se
  guardaba cada paso de la máquina de escribir (DialogueBody0..11[cursor], 12.714 pasos x 12 renglones) y
  DialoguePause[cursor]. Ahora Dlg_Lin[p*12+k] (renglón completo, sólo ASCII: sin tildes, ñ -> n, sin ¿ ¡ « »),
  Dlg_Off[p*12+k] (pasos antes de su primera letra, incluye el paso del espacio en cada salto) y Dlg_PausaTxt[p]
  ('1'/'6' por paso). DialogueText corta con SubString; Dlg_Pausa sustituye a DialoguePause. Cursores renumerados
  (los pasos de ¿ ¡ « » salen): 12.714 -> 12.655. Orador también sin tildes. Comprobado paso a paso contra los datos
  viejos (149.844 comprobaciones), pJASS y dos pasadas iguales. Script 8,1 MB -> 2,66 MB (232.777 -> 70.293 líneas).
  Sin jugar: falta ver en el juego la escritura, las pausas y el salto con Esc.
- v32n fondo de jefes (06/12/2026): jefe_fondo_v32n.py = v32i sin los 5 rayos (31 geosets, 4 materiales); lo genera y
  convierte archivos_v32n.py. Fuera JefeRayo1..5 (209 KB comprimidos, ~3,5 MB de vídeo). JefeRafaga 512x64 -> 256x32
  BLP JPEG (en el mapa 6 -> 9 KB, en vídeo de ~170 a ~40 KB). Dos pasadas iguales; sin jugar.
- v32n piezas de interfaz muertas (06/12/2026): scripts/hud_muerto_v32n.py J_IN J_OUT, después de dialogo_v32n.py.
  Se creaban por jugador y sólo se ocultaban desde v32e: icono de ronda (1), arma/batería/sobrecarga/dash (12), caja,
  marco y cara de racha (15), localizador del golem (2), iconos de mutación (6) y barra/nombre de jefe (hasta 4 + 1
  texttag por jefe). Quedan el estado de la barra de jefe (suelta al jefe) y su % en texto (JefeBarra_HayB,
  JefeBarra_Estado). Archivos fuera (HUD_MUERTO en archivos_v32n.py): RondaIcono.blp/.mdx, TiendaEsfera.mdx,
  HudBlindaje, HudCarga, RachaCaja, RachaMarco. Cadena del script: rush -> precarga -> dialogo -> hud_muerto.
  pJASS y dos pasadas iguales; sin jugar.
- v32n esferas como efecto y escala local (06/12/2026, esferas_fx_v32n.py tras hud_muerto_v32n.py; modelos con
  esfera_fx_v32n.cjs desde archivos_v32n.py). Las piezas de interfaz se ocultan a los demás jugadores con escala local,
  como InventorySys (Hud_Loc en Esc_Pon/Esc_Si/Hud_Escala; dueño en UI_HT 4); el alfa local se queda. Las esferas de
  los localizadores (jefes, bolsas, objetivos, muestras, perseguir: 21 unidades por jugador) pasan a efecto pegado al
  origen del icono (Esf_Ver al aparecer en el borde, nace con Birth; Esf_Ruta cambia el color). 8 modelos EsfJefe, EsfOro,
  EsfMis + Azul/Morada/Amarilla/Verde, EsfCaz con escala relativa y color dentro, sólo Birth/Stand/Death (~15 KB
  comprimidos cada uno); fuera JefeEsfera.mdx y OroEsfera.mdx. Muestras: verde/azul pasan a los tonos de misión.
  Por ver en el juego: que el efecto quede centrado en los iconos sin punto Origin (BolsaIcono, JefeIconoRaza*), el
  orden icono/esfera y que otro jugador no vea las piezas ajenas. Sin construir.
- v32n limpieza de datos (06/12/2026, Leon: "borremos las sombras, y limpiar eso que no se usa"), en
  archivos_v32n.py (4.º argumento: script final g1.j) + objetos_v32n.py: fuera war3map.shd, wct y wtg (el editor
  usa v32m), las 10 copias sin extensión del modelo CasterSystem (Zerus*, Barrens_Spires, AncientWall1x5_0,
  HFMWaterLily_Glade), 426 objetos propios sin uso (18 w3u, 13 w3t, 298 w3b, 6 w3h, 16 w3d, 75 w3a: InventorySys,
  tienda vieja, guía, barras de jefe, BonusMod de vista/maná/fuerza/agilidad/inteligencia, SetUnitMaxState sin uso) y
  20 texturas de InventorySys que sólo nombraban esos objetos. Unos 160-200 KB comprimidos. Dos pasadas idénticas;
  sin construir ni jugar. Sin sombras fijas el decorado no proyecta sombra en el suelo: comprobar en el juego.
- v32n decorado y fondos (06/12/2026): todos los reemplazos de Doodads\ que quedan tienen su tipo colocado en
  war3map.doo (juncos LPrs 1171, farolas, antorchas, Firepot, CrystalShield...) salvo Barrens_Rocks0-5 (BRrk, 0
  colocadas): fuera (ROCAS en archivos_v32n.py). Fondos que siguen en uso: NebulaV8 'uidn' (detrás de tienda, cartas
  y lista de listos, ~770 KB), ReadyNebula 'ubrd' + ReadyNebulaV4 (READY tras el diálogo, ~280 KB), CuaPanel 'DS1T'
  (panel de cartas). El código del título/intro (Title_Background, Intro_Begin, Panel_ArmCreate, Pres_Build) sigue
  vivo y apunta a modelos ya quitados: se rehace con el flujo nuevo de la intro.
- v32n nebulosa NebulaV8 ('uidn', fondo de tienda, cartas y listos), Leon "si bajalas": Clouds, Density y Halo de 256
  a 128 JPEG q80; Flow0-2 a JPEG q85 sin bajar (hojas de animación con filamentos de 1 px que a 128 se borraban). De
  ~500 KB a ~195 KB comprimidos. Comparación en imagen; sin ver en el juego.
- v32n resultados y MVP (06/12/2026): en uso los 9 MvpFrente* (hMf*, Pj_Registro), MvpLuz, Resultados.mdx (upmR),
  PuntCuadro/PuntEstrella/PuntEstrellaVacia/PuntLado/PuntTablaRush y los 6 sonidos Punt* (ya a 32 kbps). Fuera:
  PuntTabla.blp + 'DSP4' (tabla del modo normal; hud_muerto_v32n.py deja sólo 'DSP6') e YtxChillStar.blp (nadie la
  nombra). objetos_v32n.py: la familia de 3 letras sólo para literales guardados en una variable que se suma
  (BonusMod), lo que quita además upj2-upjA, hKk4, Ard2, hbi2, dcs0, Zx00 y 42 destructibles de piel sin uso.
- v32n podio del MVP (Leon: "borremos esas tambien, la trabajemos de otro modo"): fuera los 9 MvpFrente*.mdx
  (~1,1 MB comprimidos); su línea de precarga cae sola (precarga_v32n.py con el manifiesto de archivos). Las unidades
  hMf* y el código del podio (Pj_Registro, Mvp_Sube) siguen: hasta rehacer el MVP el podio sale sin modelo.
  esferas_fx_v32n.py ahora inserta su precarga tras la cabecera de Precarga_Todo si la línea de JefeEsfera ya no está.
  Cadena: archivos(r1, g1) -> precarga(r1, a4) -> dialogo -> hud_muerto -> esferas -> g1; dos pasadas idénticas.
- v32n texturas de unidades y efectos a la mitad (Leon: "apliquemos solo a las texturas, dejemos los sonidos sin
  tocar"): archivos_v32n.py, 45 texturas de 256 o más (JPEG: sin su primer mipmap; paleta: a JPEG a la mitad) de 1,76
  a 0,59 MB; fuera de esto la interfaz, el minimapa y las losetas del terreno. Interfaz (40 texturas, 2,19 -> 0,77 MB)
  pendiente de que Leon vea la comparación. Sonidos y música sin tocar.
  Respaldo de las texturas originales que v32n reduce (58 archivos, 8,3 MB): work/titulo-devmission-20261026/
  respaldo-texturas-v32n/ con LEEME.txt (lista y cómo volver a cada una).
- v32n construido (06/12/2026, scripts/hacer-v32n.sh, a petición de Leon): normal 22.528.406 bytes (v32m 77.369.950),
  sha256 9efd64dd…d5fb; -lan 22.530.033, sha256 35b838c1…9b3422dd…7b98 (35b838c1). pJASS correcto en los dos, dos pasadas
  idénticas, reextracción del j igual, verify 831 legibles, diferencias frente a v32m = manifiesto. Sin jugar.

### v32o arena marina de Dimensional (06/12/2026, construido; sin jugar)
- Leon: «vamos a traer terreno mientras, de aqui /home/snz/Descargas/Dev Us Dimensional v0.76a.w3x esta a la derecha
  superior [...] para ese mapa prepararemos las unidades murlok y otras marinas, cangrejos etc para llenar las 3 waves
  que antes eran 10»; orden «Tras VP»; lista de unidades aceptada; puntos «Ponlas en el agua alrededor, nuestras
  unidades de waves deberán ser capaces de nadar en aguas profundas y unas cuantas dentro del mapa».
- Terreno (dimensional_pegar.py, copia en puntos/dimensional076a-terreno): recorte de 81 x 77 casillas al sureste,
  X 16768..27136, Y -26240..-16384 (antiguo cuadrado X 17600..26432, Y -25408..-17088); 2675 doodads; sin el anillo
  YTfc. Todas las 31.284 celdas a pie del recorte se alcanzan nadando desde el agua.
- Puntos (puntos_dimensional.py -> v32o/puntos-v32o.json): centro (22832, -22128), 8 inicios, 10 tiendas, 30
  munición, 22 oleadas (16 en agua profunda fuera, 6 dentro). Visión = recorte; cámara X 15168..28416,
  Y -25664..-16832 (1,5:1).
- Raza 1 (objetos_v32o.py, modelos del juego en modelos/marinos-v32o): 0 Murloc corredor, 1 Cangrejo makrura,
  2 Atrapador mur'gul (distancia), 3 Guerrero mur'gul, 4 Vidente makrura (distancia), 5 Couatl (altura 108/174/341),
  6 Murloc mutante, 7 Sirena naga (distancia), 8 Tortuga marina gigante, 9 Tortuga dragón. Todas anfibias; balance de
  v32n sin tocar (vida, daño, armadura, velocidad); máscara 180. Iconos de barra del jefe JefeIconoRaza10-19 (19 nuevo).
- j (v32o.py sobre v32n y v32n-lan): Rush 0 1 2 3 6 4 5; datos del escenario 6; Raza_Distancia 180, "Los murlocs",
  barras, círculo de impacto, Hud_EscTipo, Vol_Altura; charlas 18-20 con los jefes marinos (1 2 / 4 6 / 8 9). El
  nombre "Costa del Caribe" y el diálogo de llegada no cambian (las páginas 42-55 nombran a los elfos de la noche:
  pendiente de Leon).
- Construido (scripts/hacer-v32o.sh): normal 22.600.281 bytes, sha256 ffad39a0…9c23; -lan 22.600.327, sha256
  83fa0f7a…e535. pJASS correcto, dos pasadas iguales (terreno, puntos, objetos y j), reextracción igual, bytes-diff
  frente a v32n = 17 cambiados + JefeIconoRaza19, verify 832 legibles. Sin jugar.
- Límites: los refuerzos que lanza un jefe desde el agua se quedan cortos (DevWave_PasoLibre pide suelo caminable);
  el agua del recorte se une con la del resto del mapa (los anfibios podrían salir nadando si pierden el blanco).

### v32p terreno de ArenaGrom (06/12/2026, construido; sin jugar)
- Leon: «Descárgala y agrégala a nuestro mapa, sus tiles ya irían con los que tenemos, cambiar su bioma con lo que
  tenemos como con sus árboles». ArenaGrom Fn2.7 + AI (HikonoXVIII, https://www.epicwar.com/maps/257398/, sha256
  19ac6e19…80f1) en ~/Descargas/ArenaGrom-Fn2.7; copia en puntos/arenagrom-fn27-terreno.
- grom_pegar.py: recorte 81 x 92 casillas al suroeste, X -12032..-1664, Y -29184..-17408. Tiles Bgrr->Zgrs,
  Bflr->Zdtr, Bdsr->Zsan, Bdrh->Vdrr, Bdsd->Zdrt (ninguno nuevo); cliffs al 0 (CZdi); 775 árboles BTtw->ZTtw; 2060
  doodads; fuera D000/D003 (importados), verjas DTg5/DTg7 y el rayo YOlb. Sin luces (LITE revisado).
- Construido (scripts/hacer-v32p.sh): normal 22.652.271 bytes, sha256 29c2414a…f51b; -lan 22.652.316, sha256
  a1655ae3…d069. Cambian sólo w3e, wpm, doo y wts frente a v32o; j igual (pJASS correcto); dos pasadas iguales;
  verify 832 legibles. Sin escenario todavía: no se ve jugando.

### v32q Arena de Grom en el Rush (06/12/2026, construido; sin jugar)
- Leon: «Que recomiendas y dónde iría, talvez podrían salir centauros o algo similares por su zona original»; propuesta
  aceptada con «Agregalas».
- Rush 0 1 2 3 6 7 4 5: la Arena de Grom (escenario 7, antes Selva Zandalari) tras la arena marina. Nombre «Arena de
  Grom». Música: temas 1/2 (los 15/16 de la selva no están desde v32n). Misión Destruir: Tambor de guerra (nDB1).
- Puntos (puntos_grom.py -> v32q/puntos-v32q.json, imagen puntos/puntos-grom-v32q.png): paso del wpm más los 775
  árboles; zona principal unida al claro (la sala cerrada del noroeste queda fuera); 22 oleadas en salas y bordes del
  bosque, 10 tiendas y 30 municiones en el claro; cámara X -12928..2384, Y -28912..-18704.
- Raza 3 (objetos_v32q.py, modelos del juego en modelos/baldios-v32q): 0 Bestia plumífera, 1 Centauro corredor,
  2 Centauro arquera, 3 Bestia Razormane, 4 Curandero Razormane, 5 Pícara harpía (vuela, 240/360), 6 Centauro
  empalador, 7 Centauro hechicero, 8 Lagarto de trueno, 9 Centauro khan. A pie, balance de v32p, tinte nativo en común
  y jefe, máscara 485, Jefe_Cod 124689. Iconos JefeIconoRaza30-39 (35, 37, 39 nuevos). Charlas 21-23 reescritas.
- Construido (scripts/hacer-v32q.sh): normal 22.651.682 bytes, sha256 4c3635d1…9f61; -lan 22.652.028, sha256
  aa865579…8e60. pJASS correcto, dos pasadas iguales (puntos, objetos y j), bytes-diff frente a v32p = 11 cambiados
  + 3 nuevos, verify 835 legibles. Sin jugar.
- Pendiente de Leon: diálogo de llegada del escenario 7 (tercer juego, páginas 0-13) sigue hablando de la selva
  Zandalari; los orcos de la selva usaban modelos Dino* que v32n ya había quitado (la raza estaba rota, ahora no).

### v32r Élites y jefes propios por terreno (06/12/2026, construido; sin jugar)
- Leon: «Con ellos se pueden agregar más tipos de unidades comunes, algo como VP que lleva varias unidades, importaremos
  estos ahora» (Epic War 318451 Overcraft 2.1 y 329531 Altar's Rush v4) y «con encajar me referia al terreno pero en
  unidades u oleadas, aplicale las que vendria mejor a cada terreno».
- Como VP: cada tipo con su común, una élite y un jefe de modelo distinto. Los comunes no cambian; élite/jefe toman
  aspecto y ataque de la unidad, conservan balance, habilidades y movimiento; la élite su tinte de élite, el jefe el
  tinte de su unidad. Mismo ataque cuerpo/distancia que el común (máscaras sin cambiar).
- Grom (raza 3), élite / jefe: 0 Bestia plumífera berserk; 1 Guerrero trol* / Ogro Stonemaul; 2 Lanzador orco* /
  Reina harpía (vuela); 3 Jefe Razormane; 4 Ogro vapuleador / Mago Stonemaul; 5 Hechicera de tormenta (vuela);
  6 Rabioso acorazado* / Gran médico brujo*; 7 Bruja harpía de viento (vuela); 8 Salamandra / Wyrm de tormenta;
  9 Señor ogro / Jefe Stonemaul.
- Arena marina (raza 1): 0 Limo verde*; 1 Señor de las mareas makrura / Gigante marino cazador; 2 Mur'gul branquias
  sangrientas / Hidra anciana; 3 Merodeador mur'gul; 4 Elemental del mar / Bruja del mar (Lady Vashj); 5 Boca de dragón
  (deja de volar); 6 Murciélago gigante* (vuela) / Espectro de las profundidades; 7 Invocadora naga; 8 Acechador de la
  jungla anciano / Gigante marino behemoth; 9 Mirmidón naga / Guardia real naga.
- VP: élite 0 = Diablillo* (repetía el Flesh Golem del jefe). Gold Port: jefe 7 = Caballero dragón* (Davion).
- * importados (modelos/oleadas-v32r/importados, SHA256SUMS): TrollWarriorV2, Troll MageMask, OrcSpearthrowerV2 y su
  misil, BerserkerArmoredBV2, GreenSlime, GiantBat_NoBlood e Imp (+ Imp_GhoulVersion.blp en la raíz) de Altar's Rush v4
  (Marcos_M; sin créditos de modelos en el mapa); Davion de Overcraft 2.1 (Marcos_M y Lobo-Eze; créditos de modelos del
  mapa: Vexorian, MuSe, JetFangInferno, Rubellu Sidus, azruk, Stefan K). Todos MDX 800, texturas en los MPQ de 1.27b
  salvo la del diablillo. Lanzador y rabioso sólo tienen animaciones «Alternate»: uani/ualp/ubpr = alternate (sólo
  élites: los jefes reciben SetUnitAnimation por nombre).
- objetos_v32r.py (42 filas, 19 iconos JefeIconoRaza nuevos; 30 y 38 iguales) y v32r.py (Raza_Barras, UnitHitShape,
  Hud_EscTipo, Vol_Altura: vuelan ze16, ze35, zj35, ze37, zj37, zj32; fuera ze15/zj15). Las presentaciones de jefe
  siguen fuera desde v32n.
- Construido (scripts/hacer-v32r.sh): normal 23.335.757 bytes (+684 KB), sha256 eb372af9…5294; -lan 23.336.183, sha256
  0b530616…3e50. pJASS correcto, dos pasadas iguales, bytes-diff frente a v32q = 23 cambiados + 10 nuevos, verify 845
  legibles. Sin jugar: falta ver en juego escala, animaciones Alternate, misil del lanzador y textura del diablillo.

### v32s Terrenos de Overcraft y Altar's Rush (06/12/2026, construido; sin jugar)
- Leon: «Trae sus terrenos, las unidades se cambian o adaptan tranquilamente».
- Malla 353 x 449 -> 449 x 449: 96 columnas nuevas al oeste (origen X -27648); lo viejo no cambia de coordenadas, los
  doodads especiales corren 96 casillas. w3i: jugable X -25728..28416 (cámara -25216..27904); el j aún no usa lo nuevo.
- Overcraft 2.1 (Sunken Ruins, santuario de Azshara medio inundado) al oeste: paso X -25728..-14976, Y -16256..-5504;
  Zdrg -> Adrg, Zbkl -> Zbks, Ztil -> Yrtl; 1988 doodads; fuera los campos de fuerza B001 (9) y D008 (2).
- Altar's Rush v4 (Dalaran) al este de la ciudad: paso X 13696..26240, Y 3968..12160; tiles Dalaran/Vallefresno a los
  nuestros; árboles importados -> ATtr, arcos -> YSaw, setas azules (con luz) -> APms; 504 doodads; fuera D001.
- Sin tiles nuevos. Luces revisadas (170 modelos): sólo faroles y antorchas que el mapa ya cambia por copias sin luz.
- terrenos_v32s.py, hacer-v32s.sh; imagen puntos/mapa-v32s.png. Normal 23.450.813 bytes, sha256 0c487973…c4d6; -lan
  23.451.239, sha256 0f8a9c9f…79cb. Dos pasadas iguales, pJASS, bytes-diff = w3e, wpm, doo, w3i y wts; verify 845.
- Pendiente: escenarios, puntos y razas de las dos arenas (v32t); Battlegrounds v0.12 (Hive, 403 al descargar).

### v32t Cuatro arenas al oeste con los recortes de Leon (06/12/2026, construido; sin jugar)
- Leon pasó `mapa-v32s.png` con zonas rojas «sobrantes y sin usar» para apilar mejor y dejar sitio a más mapas, y pidió
  traer Battlegrounds v0.12 (SoyMante, cuenca de Arathi, Reforged) y ESD 0.203 (Gabzo; con los elfos, y el Anciano
  `e005` del centro como misión de defensa más adelante). Orden aprobado: convertir Battlegrounds, doodads importados a
  nativos o modelos propios sin luz, construir normal y lan.
- Parte de v32r (v32s se rehace entero). Malla 481 x 481 vértices, origen (-31744, -31744): 128 columnas al oeste y 32
  filas al norte sobre v32r; las coordenadas de v32r no cambian y el j es el de v32r tal cual.
- Recortes: las zonas rojas pierden el paso (sólo tenían paso el agua de la ciudad; |0x0E en wpm), los menús de
  (0/2400/4800, 8700) se conservan. Revisado con `revisar_puntos_v25y.py`: mismos avisos en v32r y v32t.
- Arenas (casilla inferior izquierda; cada una pega sólo lo que queda a más de 3 casillas de lo ocupado):
  Battlegrounds girada 90° (17, 39), X -29568..-11264, Y -26752..-384, 4752 doodads; ESD (18, 247), X -29440..-9216,
  Y -128..11648, 13807 doodads; Overcraft (17, 345), 1980 doodads; Altar girada (108, 370), sin la franja de arena
  suelta del este (sin doodads), 504 doodads. Hueco libre al este (donde iba Altar en v32s) y la franja central.
- Battlegrounds (Reforged): vértices de 8 bytes a 7, skin del doo quitado, tiles a los 16, 53 doodads propios Dg00..
  Dg52 (base LOth) con 45 modelos en `war3mapImported\BG_*.mdx`; fuera charcos D002, herrería D00T y ayuntamientos
  D01E/D01F (texturas de 21 MB); farol D014 -> LOlp.
- ESD: piedras y pastos D00G/D00I -> De00/De01 (ZPsh con tinte), B000 -> VTlt, B002 -> ATtr, casas élficas -> De02..
  De04 (VSvb con modelos del juego), estatuas -> De05 (AOks); fuera D009 (brillo).
- Luces: el aserradero de Battlegrounds y el brasero LObz (ruta del juego sobrescrita; también apaga los braseros que
  ya había) pasan sin luz con `doodads_v32t.cjs`.
- terrenos_v32t.py, doodads_v32t.cjs, hacer-v32t.sh; imagen puntos/mapa-v32t.png. Normal 24.280.366 bytes, sha256
  149e1990…13e8; -lan 24.280.791, sha256 50df5598…a5b7. Dos pasadas iguales, pJASS, bytes-diff = w3e, wpm, doo, w3i,
  w3d, imp y wts más 46 nuevos; verify 891.
- Pendiente: escenarios, puntos y razas de las cuatro arenas; misión de defensa del Anciano de ESD (ataca enemigos
  cercanos); comprobar en el editor que abre (malla 481 x 481, bordes dentro de ±32768).

### Diseño de las cuatro arenas nuevas (06/12/2026, en conversación; nada construido)
- Leon: Overcraft con neutrales «tipo sátiros, treants y similares». La arena final con más waves y unidades de todos
  los mapas; «la final debe sentirse un nuevo aire, sobre todo con lo grande que es el mapa».
- Propuesta Overcraft (raza 9, ids zc9x/ze9x/zj9x), criaturas del juego 1.27b comprobadas en NeutralUnitStrings:
  araña del bosque nspg, sátiro nsty, chamán furbolg nfrs, furbolg nfrl, sátiro embaucador nsat, treant venenoso nenp,
  salvaje enfurecido nowe, sátiro ladrón de almas nstl, draco verde ngdk (volador), guerrero furbolg ursa nfra;
  élites/jefes con sátiro pregonero del infierno nsth, treant plagado nepl, sasquatch anciano nsqa, dragón verde ngrd.
- Final (supuesto ESD, sin confirmar): más waves, cada wave mezcla tipos de las razas de los mapas recorridos, élites
  de cada mapa y jefes anteriores como desfile antes de un jefe nuevo; Anciano e005 a defender que ataca enemigos
  cercanos; aparición por varios frentes. Riesgo técnico: `Raza` es una sola variable global (barras, golpe, vuelo,
  distancia, plurales de mutaciones, HUD); mezclar razas exige revisar todos sus consumidores.
- Abierto: cuál es la final (ESD o Battlegrounds), si entran las cuatro en la ruta, razas de Altar y Battlegrounds,
  qué arenas actuales se rehacen (Gold Port candidata).

### Variantes de comunes y élites por raza (06/12/2026, propuesta; nada construido)
- Leon: «agregar las más posibles de unidades relacionadas, no llegar a 30 pero que suba la variedad en comunes como
  VP», «junto a variantes élite también». Método propuesto: el tipo k (0..9) se conserva (rondas, perfiles, máscara
  `Raza_Distancia`, vuelo); cada k gana variantes del mismo papel con otro prefijo de id, mezcladas en la wave; élites
  con modelo propio como VP y también con variante. Rawcodes comprobados en UnitData/UnitWeapons/*Strings de 1.27b
  (catálogo en el scratchpad, unidades.py).
- Nagas (Swamped, raza 5; distancia 2,3,5,6,7,8): 0 nmcf/nmrl, 1 nnmg/nmrr, 2 nmbg/nmsn, 3 nnsw/nltc, 4 nmrv/nlkl,
  5 nhyh/nhyd, 6 nwgs (vuela), 7 nsel/nlds, 8 ntrt/nehy, 9 ntrg/nmmu; élites: nlkl, nahy, ndrv, nmsc, nsrv.
- Humanos (Gold Port, raza 0; distancia 2,3,4,5,8): 0 hmil/nban, 1 hhes/nrog, 2 nhea/nass, 3 nchp/nhym, 4 nwiz/nwzr,
  5 hwat, 6 nenf/nbel, 7 hcth/nbld, 8 hdhw/hgyr (vuelan), 9 hwt3; élites: nwzg, nwzd, nsrw, nbld.
- No-muertos (Zona militar, raza 2; distancia 2,3,4,6,7,9): 0 ucs2/uske, 1 nsko/nspd, 2 nska/nnwl, 3 uskm/nnwr,
  4 ngh1, 5 (gárgola, sin variante voladora cuerpo a cuerpo), 6 nskm, 7 ngh2, 8 nsog/nnws, 9 ubsp/nadk (vuelan);
  élites: nsoc, nnwq, nrvd, ubdd.
- Neutrales (Overcraft, raza 9): base nspg nsty nfrs nfrl nsat nenp nowe nstl ngdk nfra; variantes nspb, nenc, nsts,
  nfrb, nowb, nsgt, nwld, ngrw (vuela), nsqt, nfre; élites nsth, nepl, nsqa, nowk, nfrg; jefe mayor ngrd.
- Ciudad (peruanos) y Yetix (pingüinos): sólo con modelos importados nuevos; por decidir.
- Leon (06/12): reutilizar unidades de VP (30, modelos ya importados: no pesan más) según el tema de cada mapa; elfos
  de sangre (raza 4) junto a Terrallende, por el lore de Kael'thas y las nagas yendo a salvar a Illidan.
  - Reparto de VP propuesto: no-muertos (Zona militar) Flesh Golem, Carro de carne, Esqueleto berserker,
    Abominación, Mutante, Destructor, Reina nerubiana, Ice Spectrum; Terrallende (raza 4) Fel Stalker, Felguard,
    Infernal Stalker, Vulcanus, Demonio guardián, Demonio de lava, Diablillo; Yetix Trol de nieve; Grom Escorpión;
    los zerg (Zergling, Hidralisco, Lurker) sólo en VP y en la final. VP conserva todo lo suyo.
  - Raza 4 «expedición a Terrallende» (fuera los dinosaurios; distancia 2,5,6,8): 0 npfl/ncpn, 1 nchg/nfgu,
    2 arquera alta elfa/nchw, 3 nmyr/nfgb, 4 deshacedor/nbel, 5 mago de sangre/ners, 6 guardabosques/nnsw,
    7 nchr/npfm, 8 Kael'thas/nerw, 9 ninf/nnrg; élites ndqt, nvdg, nndk, nfel y demonios de VP; jefe mayor nndr o
    Illidan demonio como unidad (no héroe). Arena propuesta: Altar (Dalaran, ligada a Kael).
- Leon (06/12): raza 4 completa (~31 comunes), aceptada como wave avanzada. Costa (raza 1, distancia 2,4,5,7) con
  más enemigos que nadan (todos amph o hover en 1.27b): 0 nmcf/nmpe, 1 ntrs/ncfs, 2 nmbg/ntrh, 3 nmrv/nmtw,
  4 nrel/nsns, 5 Couatl (sin variante voladora a distancia), 6 nsgn/nsgh, 7 nsel/nnsu, 8 ntrg/nsgb, 9 ntrd/nnrg;
  élites ntrv, nsrv, ndrv, nahy, nmsc. Swamped deja las de agua para la Costa y se queda con nagas e hidras.
- Leon (06/12): en la Ciudad (raza 6) el jefe Maxmaso (zj68) pasa a «Negro Cabeza», el jefe del pattack130 original
  (u001, base ugrm, modelo Fetish.mdl = bloque sin nombre 54 «FetishANIM4», 79 KB, sin luz, Stand/walk/Attack/Death;
  textura Fetish.blp probablemente el bloque 92, 256 px, por confirmar con una vista del modelo). En el original ataca
  a 700; aquí el tipo 8 es cuerpo a cuerpo. Original sólo lectura: ~/Descargas/pattack130.w3x.
- Leon (06/12): Maxmaso sigue como común y élite (zc68/ze68); sólo el jefe zj68 pasa a Negro Cabeza.
- «Attack of the Brazilians» (/home/snz/Documentos, autor «Jesus», sólo lectura, sha256 6e21fe69…eed5): tower
  defense; todos los enemigos «Brazilian» usan el mismo modelo Fetish (bloque 18, 100 KB, sin luz, con Portrait y
  Birth; textura Fetish.blp = bloque 19, 128 px, criatura azul de un ojo; icono bloques 20-23) y sólo cambian
  estadísticas (cuerpo a cuerpo, 450, francotirador 1000, volador, flotante, langosta, zombi). Renegado con
  TrollShaman importado (150 KB); presidenta con ForgottenOne del juego. El Fetish de pattack (FetishANIM4) es una
  versión del mismo modelo con otra textura.
- Leon (06/12): la Ciudad pasa a peruanos + brasileños (también para el lore). Traer las versiones del mismo modelo
  del original, sus sonidos (sonar al azar con probabilidad al matar ciertos brasileños) y cambiar el jefe final
  Peruano (zj69) por un Brazilian: dos jefes, Negro Cabeza (zj68, textura de pattack) y Brazilian (zj69, azul), dos
  variantes del mismo modelo.
  - Versiones del original (todas Fetish, BTNFetish): chico rápido 0,75/400, normal 1,0, tirador 0,9 (misil
    BloodElfSpellThief), brujo 0,9 (WitchDoctorMissile), volador, grande 2,0, gigante 3,0, francotirador 3,0 a 1000,
    colosal 5,0, zombi; Renegado con TrollShaman. La presidenta (persona real) no se trae.
  - Reparto propuesto por tipo (distancia 2,4,5,7): 0 chico, 1 normal, 2 tirador, 3 grande, 4 brujo,
    5 francotirador, 6 zombi, 7 Renegado (TrollShaman), 8 gigante, 9 colosal; élites también con versión brasileña.
  - Sonidos: 4 voces wav únicas (0,5 / 1,3 / 2,4 / 1,3 s; bloques 31, 32, 38, 39) a 22050 mono nivelados por RMS,
    en la rueda de voces al matar (como las de peruanos v23k). Hay dos canciones mp3 (47 y 66 s) sin usar.
- «TD Dark Citadel v1.6d» (/home/snz/Documentos, sólo lectura, sha256 ccbf9bd5…, 25,9 MB): tower defense con 291
  unidades (la mayoría del juego modificadas), 117 modelos y 91 mp3 (13,6 min; voces de unidades «WTF» y minijefes).
  Inventario en el scratchpad (tdc/modelos.txt). Propuesta de reparto:
  - Ciudad (peruanos+brasileños): policía PNP (cuerpo a cuerpo y antidisturbios, Footman 95 KB y VillagerMan1 85 KB),
    manifestantes (cuerpo a cuerpo y lanza piedras, 141 KB), sicario «Chorro» (82 KB), Tío Quispe (42 KB), Paillán,
    Trollface (87 KB), moneda de oro andante (106 KB, bonus); con sus voces. Jefes posibles: Sideral (dos formas,
    105 y 492 KB), Pio Chicken (73 KB), El Turry (107 KB). No traer personas reales identificables (Pedro Castillo,
    Aníbal Torres, Susana Higuchi, Gahela, Faraón, Chupetín), por la regla de la presidenta.
  - Overcraft: Ent (123 KB), gorila (263+41 KB). ESD (final): treants protectores SaplingOfLife/Lore (126/131 KB)
    como aliados del Anciano. Yetix: elemental de escarcha (69 KB), cometa y ventisca. Zona militar: esqueleto
    (44 KB). Sin traer: Pikachu, Yoshi, Waluigi, Patricio, Plok, Hulk, Cactuar (propiedad de terceros), «Loli
    Killer», Billy, Kael semidesnudo.
- 06/12: Leon confirma que los personajes de Dark Citadel son memes (entran) y propone **Ciudad parte 2**: un terreno
  nuevo con los memes de Dark Citadel y unidades de «Torre - AAA! v1.9fL» (/home/snz/Documentos, sólo lectura, sha256
  8de54ace…, 23,1 MB; arena de héroes con torres, malla 193×193 Dalaran en ruinas, decorado hecho con unidades).
  De AAA para la parte 2: Cuy Mágico (174 KB, jefe), Pio Chicken (73 KB, ya en DC), leopardo futbolista (414 KB),
  maestro cocodrilo (140 KB), gnoll pirómano (73 KB, con luz), robots steampunk/relojería (86/130/70 KB) y el
  incinerador goblin (28 KB). Para otros mapas: tortuga (151 KB) a Costa, mosquetero esqueleto (90 KB, con luz) y mago
  calabaza (30 KB) a Zona militar, centaura arquera (288 KB) a Grom, hechicera carmesí (100 KB) y viajero elfo
  (515 KB, pesado) a Terrallende, araña matriarca (179 KB) a Overcraft, híbrido protozerg-naga (49 KB) a VP o la
  final, brujo goblin (89 KB) y tanque de vapor (125 KB) a Gold Port. Revisados con imagen (06/12): FrikiOgre (ogro con
  gafas, 195 KB) entra a la parte 2; la araña «waifu» (torso con cuernos sobre araña, 287 KB) no es problemática y
  cabe en Overcraft o Zona militar; Emiya Kiritsugu (Fate, 457 KB, 9005 triángulos) y SenSeya (Saint Seiya, 220 KB)
  son personajes de franquicia: decide Leon (criterio propio, no límite técnico). Rachas de AAA (14 voces en inglés) no se traen: el mapa ya tiene las suyas.
- 06/12, decisión de Leon para **Ciudad parte 2**: entran FrikiOgre (war3mapImported\FrikiOgre.mdx, 195 KB, sin luz;
  texturas del juego) y la araña «waifu» (Modelo Arana Elfa\WaifuArana4.mdx, 287 KB, sin luz; texturas del juego),
  ambos de «Torre - AAA! v1.9fL». Quedan fuera Emiya Kiritsugu y SenSeya. Lista de la parte 2 hasta hoy: memes de
  Dark Citadel (policía PNP y antidisturbios, manifestantes, sicario, Tío Quispe, Paillán, Trollface, Macaco,
  moneda de oro; jefes posibles Sideral, El Turry, Faraón, Pio Chicken) y de AAA (Cuy Mágico, Pio Chicken, leopardo
  futbolista, maestro cocodrilo, gnoll pirómano, robots, FrikiOgre, araña «waifu»). Terreno sin elegir.
- 06/12, ajuste del terreno a mano: Leon reordena las arenas en el editor sobre una copia de v32s (448×448, sin ESD ni
  Battlegrounds): /home/snz/Documentos/TerrainDev-Titulo-v32s-ajustar.w3x (sha256 d42df5cd…). Es v32s con
  war3map.doo vaciado (18 864 piezas de 226 tipos fuera; se conservan los 280 bytes de doodads especiales del final,
  cueva y rampas); el resto igual (bytes-diff: sólo doo). Al volver: de su guardado se toma sólo terreno y posiciones;
  la ambientación de cada arena se reconstruye desde el doo de v32s (o v32t para ESD/Battlegrounds) desplazando las
  piezas de cada arena según su nueva posición, y se rehace donde haga falta (cliffs por doodads incluidos).
- 06/12, guardado de Leon (TerrainDev-Titulo-v32s-ajustar.w3x, sha256 dfe5a897…, 448×448, área jugable sin márgenes,
  17.º tile Zbkl sin uso). Desplazamientos medidos frente a v32s (casillas; ×128 = unidades), por textura y altura de
  las casillas con paso: Gold Port +13,+10 (coincide 100 %); Overcraft +240,+241 (100 %); Zona militar/Yetix +14,+77
  (93-94 %); Swamped +182,-36 (99 %); Altar -19,-177 (100 %); Costa +21,+35 (98 %); Grom +246,-23 (99,7 %); VP +22,-31
  (96 %); sin recortes (los «cortes» que medí primero eran casillas de la arena vecina; Grom queda a 1 casilla de
  los bordes derecho e inferior y VP a 1 del inferior); Ciudad -34,-342 (el cuadrado
  interior entero; el anillo exterior no se copió). Arenas pegadas a los bordes derecho e inferior: pedir margen.
  Libre al oeste: cuadrado de 265×265 casillas.
- 06/12, **ajustar2** (/home/snz/Documentos/TerrainDev-Titulo-v32s-ajustar2.w3x, sha256 5b4b5d76…, 23 465 973 bytes),
  sólo para revisar en el editor (el j sigue siendo el de v32s, con las coordenadas viejas: no sirve para jugar).
  scripts/rehacer_ajuste_v32u.py (dos pasadas iguales): en cada arena toma de v32s, con su desplazamiento, el terreno
  (los 7 bytes por vértice: altura, agua, cliffs, capa, textura) hasta 12 casillas de lo transitable, el wpm igual y el
  decorado hasta 20; cada casilla nueva va a la arena más cercana. Menús (X -3072..8192, Y 6144..11264) en su mismo
  sitio con sus 98 piezas. 26 958 vértices corregidos frente al guardado de Leon; 18 475 piezas de 18 864 colocadas
  (389 quedan fuera: bordes de Costa, sur de Swamped y anillo de la Ciudad que Leon no trajo); los 17 doodads
  especiales (rampas de Swamped, rocas de cueva de VP, LCc0 de Zona militar) desplazados. Listas de v32s: 16 tiles y 2
  cliffs (el guardado listaba 17 y 4 sin usarlos). De Leon: w3i (área jugable completa), shd, minimapa y mmp.
  Base v32s: cambian sólo w3e, wpm, doo, w3i, mmp, minimapa y se suma shd; verify 846 legibles. Render en
  puntos/ajuste-leon-v32u.png. Pendiente para v32u: mover puntos de oleada/tienda/munición y Esc_Cam por arena.
- 06/12, Leon aprueba ajustar2. **ajustar3** (/home/snz/Documentos/TerrainDev-Titulo-v32s-ajustar3.w3x, sha256
  4dda10a7…): sólo cambia el doo; en Grom 388 de los 775 árboles de ruinas ZTtw pasan a árbol de Lordaeron LTlt (escala
  ×1,15), mezcla como en Swamped. Overcraft revisado: los modelos son los del original; los cuadros morados son
  bloqueadores de paso (YTfb; en el original eran B000/B002 sobre YTfb), invisibles en juego. Diferencia real desde
  v32s (terrenos_v32s.py, «cambio»): sus 11 tipos propios pasaron a su base del juego, así que arcos ZSas, escombros
  ZOob/ZOrp/ZOls y LSeb vuelven a bloquear el paso (en el original eran caminables y sin textura de paso), se pierden los
  tintes de D005/D006 y faltan B001 (campos de fuerza), D008 (círculo naga) y D000. Pendiente decidir si se restauran
  como tipos propios con el wpm del original.
- 06/12, Leon compara con el original («esta muy diferente»): causa medida. El autor de Overcraft subió el rango de
  escala de sus tipos (dmis 0,01, dmas 10) y usaba escalas fuera del rango base a propósito: D005/D006 (ZOob) con
  altura 0,01 son baldosas planas, D007 (ZSas, 198 de 206 fuera de 0,8-1,2) arcos estrechados, D002 pilares hasta 10,
  muros B003/B004 con giro libre (bfxr -1) y sin textura de paso. Al pasar a los tipos base, el juego los limita a
  0,8-1,2 y los muros quedan a 270. **ajustar4** (/home/snz/Documentos/TerrainDev-Titulo-v32s-ajustar4.w3x, sha256
  73c0c81f…; scripts/overcraft_propios_v32u.py, dos pasadas iguales): tipos propios Do00-Do09 (w3d) y Bo00-Bo09 (w3b)
  con los campos del original (también los base que el original modificaba: ZObz, DOsw, ZTnc, ZTd6, ZTg1, ZTsg,
  ZTsx, ZTtw); 1979 piezas reemplazadas por su entrada original y 2 círculos naga añadidos; B001 sigue fuera. wpm sin
  cambio (ya era el del original). Queda distinto: la luz (el original usa el entorno «G» del w3i, con lluvia y
  niebla), que es de todo el mapa; se podría cambiar al entrar en Overcraft con SetDayNightModels si Leon lo quiere.
- 06/12, idea de Leon para después de importar terrenos (pendiente): en el terreno de Torre AAA hay 2 o 3 puertas que
  separan tramos. En el modo viaje (3 waves por mapa), al pasar la wave 1 se abre la primera puerta y se activan los
  puntos de recarga (nPtB) y de salida de enemigos (nPto) de ese tramo; al pasar la wave 2 se abre la siguiente y se
  activa el último tramo. Puntos agrupados por tramo; puertas como destructibles que el script abre/mata.
- 06/12, **ajustar5** (/home/snz/Documentos/TerrainDev-Titulo-v32s-ajustar5.w3x, sha256 2460a5b4…): sobre ajustar4,
  Battlegrounds (girada) y ESD como quedaron en v32t, en el hueco del oeste (BG casillas x 2..147, y 97..304; ESD x
  2..161, y 319..412) para que Leon las acomode (scripts/agregar_bg_esd_v32u.py: vértices, wpm, 18.476 doodads, 4
  rampas de ESD, 59 doodads propios Dg**/De**; 45 modelos BG_*.mdx y el brasero sin luz sacados de v32t). Escalas
  (scripts/escala_tipos_v32u.py, regla de Overcraft): 9.680 piezas fuera del rango de su tipo; v32t había pasado a
  tipo base los árboles de ESD (B000 VTlt a escala 2, B002 ATtr a 1,5) y dejado los Dg** sin su rango (2 a 5): tipos
  Bz00-Bz04/Dz00 nuevos y rango en 39 propios. En el resto del mapa quedan 916 piezas fuera de rango en 11 tipos
  (ATtr, CPbs, LPfp, YPbs, ZTtw, LTlt de Grom por la escala ×1,15, etc.), sin tocar: arenas ya aceptadas.
  Fallo mío corregido antes de entregar: el desplazamiento de los doodads restaba los orígenes al revés (64 casillas).
- Torre AAA: el w3e trae sólo suelo plano (dos cuadros vacíos de 76×76 y un laberinto pintado de ~55×55) y 25
  doodads; salas, muros, puertas (unidad nDX1 con modelo Gate, GateSystem) y decorado los genera su script al empezar
  (DecGen/ScenarioBuilder, con azar). Pendiente que Leon elija cómo traerlo.
- 06/12, **ajustar6** (/home/snz/Documentos/TerrainDev-Titulo-v32s-ajustar6.w3x, sha256 e523f005…, 23.740.787 bytes):
  ajustar4 + ESD (como en ajustar5, casillas x 2..161, y 319..412; 8.947 piezas con escala corregida: Bz00 ATtr,
  Bz01 LTw0, Bz02 LTw2, Bz03 VTlt) + suelo de Torre AAA en el hueco del oeste. **Battlegrounds quitada** a petición
  (otro terreno en su lugar más adelante): sin sus BG_*.mdx ni Dg**; se queda el brasero sin luz (LObz de ESD).
  AAA (scripts/aaa_terreno_script.py y agregar_aaa_v32u.py): suelos de Pueblo, Bosque, Santuario y Hielo leídos de
  su script y pegados 1:1, el laberinto y la plaza del centro del w3e con sus 25 doodads (ara5 = YSll sólo con
  nombre). Lista de lo que genera su script (salas, muros, puertas, decorado por escenario, modelos):
  docs/planes/aaa-generador-v32u.md. Render: work/.../puntos/ajuste-v32u-ajustar6.png. Dos pasadas iguales;
  miembros cambiados comparados por bytes y verify sin ilegibles. Sin abrir en el editor ni jugar.
- 06/12, decisiones de Leon tras ajustar6: Torre AAA = **Ciudad parte 2** (peruanos) y **escenario final** del viaje
  (pasa delante del campo de Yetix, que deja de ser el final), por tramos con 2 waves cada uno, 10 waves en total
  (lectura mía: 5 tramos × 2; confirmar). ESD = elfos de la noche, con la misión de defender al Anciano. Recomendado
  (sin confirmar): ESD justo después de VP (demonios → elfos de la noche; las páginas 42-55 del diálogo de la Costa,
  que aún hablan de elfos de la noche, sirven para ESD) y la Costa después. Orden propuesto: 0 1 2 3 ESD 6 7 Overcraft
  Altar 4 5 AAA (12 escenarios). **Confirmado por Leon (06/12).**
- 06/12, **ajustar7** (/home/snz/Documentos/TerrainDev-Titulo-v32s-ajustar7.w3x, sha256 ef11ba8d…, 24.912.655
  bytes): ajustar6 + Panda Wars y Sanctuary Streets A01 (/home/snz/Documentos/zyx, sólo lectura), que Leon quiere como
  **un escenario de 2 tramos, como VP** (raza y lugar en el viaje sin decidir). scripts/agregar_pw_ss_v32u.py:
  Sanctuary calles y ríos girada 90° (casillas x 152..293, y 162..277), su plaza de entrada del sur (x 8..43, y
  228..255) y Panda Wars entera (x 52..83, y 228..259); 2.170 doodads. Tipos propios conservados (Ds00-Ds14,
  Bs00-Bs01, Dp00-Dp05, Bp00); LWw0 de Panda Wars pasa a Dp01 sin cambios porque el mapa tiñe el LWw0 base.
  Tiles: cAc1→Agrs, cAc2→Adrt, Xgsb→Ygsb, Adrd→Zdtr, Qstp→Yrtl, Klgb→Ybtl, Agrd→Zgrs, Alvd→Zvin, Arck→Zbks,
  Avin→Vgrt, cWc1→Zsan. Importados 18 modelos + 13 texturas; texturas a la mitad con quitar_mip0 (2,52 MB →
  0,81 MB; TFancyStone era 1024): el mapa sube 1,17 MB. Escalas en rango. Sin abrir en el editor ni jugar.
  Vistas: work/.../puntos/ajuste-v32u-ajustar7.png (render2 pinta de agua lo de capa 3: es fallo de la vista) y
  ajuste-v32u-ajustar7-pandas.png (con capas).
- 06/12, **ajustar7-sin-deco** (sha256 8f5d2464…): ajustar7 con war3map.doo sin doodads (quedan las 21 piezas
  especiales), para que Leon ubique los terrenos sin decorado. **ajustar7b** (sha256 85ec6d6a…, 24.733.292 bytes):
  ajustar7 con los modelos de Sanctuary/Panda Wars optimizados (scripts/optimizar-decorado-v32u/lote.sh: war3-model
  lee/escribe, Blender 3.4 Decimate colapso, normal y grupo del vértice original más cercano con aristas duras, claves
  lineales con tolerancia). Árbol chino 3303→1413 triángulos (fuera un geoset duplicado con UV rotas; hojas sin
  tocar, tronco al 40 %); hierbas A-D, roca A y anillo de piedra al 50 %; arco 196→117; Shumu A/B 901→130 claves
  (Hermite pasado a lineal, 0,002 rad); columnas sin tocar (al 60 % salían cuadradas). Modelos 556→315 KB
  (comprimidos 233→160 KB); triángulos del decorado importado 474.857→269.284; texturas de hierba D/E a 128. Render
  antes/después en puntos/optimizar-decorado-v32u.png; mdx-m3-viewer las lee bien. Sin abrir en editor ni juego.
- 06/12, **ajustar8** (/home/snz/Documentos/TerrainDev-Titulo-v32s-ajustar8.w3x, sha256 fb495daa…, 24.789.391
  bytes): terreno acomodado por Leon en ajustar7-sin-deco (copia en puntos/guardado-ajustar7-sin-deco-1637, sha256
  91ced2b6…) con el decorado de ajustar7b devuelto a cada pieza (scripts/ajustar8_v32u.py; traslaciones halladas
  comparando altura+tile+capa): ESD +(33, 83) casillas (y, x), Sanctuary calles +(−62, 3), Torre: 4 piezas −96 en y
  (Pueblo y Laberinto con alturas cambiadas por Leon), Santuario movido; Centro (25 doodads) y la entrada de Sanctuary
  (30) ya no están y se quitan. Panda Wars: las 4 copias de Leon se cambian por un mosaico 2×2 en espejo de 64×64
  casillas (x 64..127, y 123..186) cuyos ríos forman una X (original abajo-izq., volteado X abajo-der., volteado Y
  arriba-izq., 180° arriba-der.; costuras exactas), 3.080 doodads espejados. El editor había añadido Zbkl como tile 17
  sin usarlo: quitado (16). 36.652 doodads; ninguno nuevo sobre agua libre. Sin abrir en editor ni juego.
- 06/12 16:55, Leon editó ajustar8 (copia en work/.../puntos/guardado-ajustar8-leon, sha256 d7dd8baf…): quitó 300
  doodads y cambió 1.836 vértices en Panda Wars y ESD para que no queden callejones sin salida. Es el **terreno
  definitivo** para v32u. El editor volvió a añadir Zbkl como tile 17 (sin uso): quitarlo al construir.
- 06/12, **decisiones de Leon**: Centro de la Torre y entrada de Sanctuary quedan fuera; Torre AAA final con sus 5
  terrenos como 5 tramos de 2 waves (10 waves); escenario **pandaren** (Panda Wars tramo 1, Sanctuary tramo 2) entre
  Grom y Overcraft. Orden de 13: Swamped → Ciudad → Gold Port → VP → ESD → Costa → Grom → Pandaren → Overcraft → Altar
  → Zona militar → Yetix → Torre AAA.
- 06/12, **Viaje-Puntos-v32u.w3x** (work/.../puntos/, sha256 cd2133b7…; scripts/hacer_puntos_v32u.py, dos pasadas
  iguales): guardado de Leon de ajustar8 con los tipos nPtA/nPtB de Zandalari-Puntos (nombre literal) y un juego de
  marcadores nPto, nPtA+hpea y nPtB para copiar en cada una de las 10 zonas nuevas (ESD, Pandaren 1 y 2, Overcraft,
  Altar y las 5 de la Torre; casillas en puntos/viaje-zonas-v32u.json, vista en Viaje-Puntos-v32u-vista.png).
  Overcraft hallado por su wpm (100 %), Altar = recuadro de cuatro torres x 302..376, y 97..169 (wpm 77 %). Los
  escenarios viejos no llevan marcadores: sus puntos se trasladan con OFF de rehacer_ajuste_v32u.py al construir.
  Ojo para v32u: ESD llega a y 447 y Overcraft a 445 (borde superior en 448): revisar límites de cámara y área jugable.
- 06/12, **guardado de Leon de Viaje-Puntos (18:00)** (puntos/guardado-viaje-1800/, sha256 4b3fee70…): puntos de ESD
  (95/18/60 nPto/nPtA/nPtB), Pandaren 1 (61/9/4), Pandaren 2 (164/28/83), Overcraft (82/25/46), Altar (63/11/34) y la
  Costa rehecha (137/34/91), y zonas del terreno hechas accesibles (3599 vértices en Sanctuary y la Costa, 44 doodads
  fuera en la Costa). **Este guardado es el terreno definitivo de v32u.** Al construir: el código admite 100 puntos de
  oleada por tramo (WAVE_MAX_POINTS): Sanctuary y la Costa pasan; elegir 100 repartidos salvo que Leon diga otra cosa.
  Los dos nPto en (20544, −15552 y −15872) son de la Costa (franja de hierba de su borde oeste, conectada con su
  tierra x 375..447), no de Altar: el recuadro de Altar de viaje_b_v32u.py llega a x 377 y los contaba ahí.
- 06/12, **Viaje-Puntos-v32u-b.w3x** (sha256 8d994e1a…; scripts/viaje_b_v32u.py, dos pasadas iguales; informe en
  puntos/viaje-b-informe-v32u.json): (1) Altar con sus árboles originales: los 124 ATtr que venían de B000-B005 pasan a
  tipos propios Ba00-Ba05 (base WTtw, una variación, modelos NewOak0-2/NewBirch0-2 en war3mapImported\ y texturas
  NewOak.blp/NewBirch.blp en la raíz; ~160 KB); reconocidos por posición (traslación 18432, −17664, 124 de 124). Los 4
  doodads D004/D005 de robles no estaban. (2) Torre AAA: puntos por script en sus 5 terrenos (30 nPto, 3 nPtA+hpea y
  10 nPtB; Santuario 21 nPto), fuera de la sala central, el borde y lo que ocupará el decorado del generador
  (aaa-generador-v32u.md); provisionales hasta recrear ese decorado. Vista: puntos/Viaje-Puntos-v32u-b-torre.png.
- 06/12, **orden de la Torre AAA** (Leon lo deja a elección): tramo 1 Pueblo, 2 Bosque, 3 Hielo, 4 Laberinto,
  5 Santuario (de abierto a cerrado; el Santuario, con más salas, al final).
- 06/12, **unidades de los mapas pandaren** (originales en ~/Documentos/zyx, sólo lectura): Panda Wars trae Maestro
  cervecero (Npbm, modelo del juego), Maestro cervecero de tormenta (modelo del juego) y ShodoPan importado (mdx 206 KB +
  textura 68 KB + retrato 65 KB; usado en N002 y en npn1 n003/n004). Sanctuary Streets: héroes anime importados de
  0,5 a 7 MB cada uno (Chisa 7,0; Emerald Maid 6,5; Demon Drakonian 5,7; Eve Sly 4,0 MB…), descartados por peso; sus
  oleadas son criaturas y no-muertos del juego (furbolgs, arañas, sátiros, murlocs, tortugas, hidras, nigromante,
  esqueletos, abominación, guardia vil, draenei…) y dos importados (Hydra Silver, Furbolg Bone Elder).
- 06/12, Leon: pandaren **sin los héroes anime**; sus oleadas con los dos importados y más unidades que combinen.
  Comprobado en el j de Sanctuary (udg_VOleadas_Units*): sus **oleadas son no-muertos, demonios y draenei** del juego
  (cuerpo a cuerpo u000 necrófago, u002 esqueleto, u006 zombi, u009 esqueleto orco, u00D guardia vil, u00F/u00G
  draenei; distancia u001 nigromante, u003 arquero esqueleto, u004 mago esqueleto, u007 banshee, u008 demonio de la
  cripta, u00B gárgola, u00C estatua de obsidiana, u00E brujo eredar, u00H mago draenei; asalto u005 carro de carne,
  u00A abominación; especiales u00I-u00N Kel'Thuzad fantasma, infernal, banshee fantasma, aparecido de las olas,
  guardia vil azul, visir lagarto de trueno; y u00O-u00V lich, señor del terror, Sylvanas oscura, caballero de la
  muerte, señor del foso, Akama, mutante). Hydra Silver (530 KB) y Furbolg Bone Elder (219 KB con retrato) son de
  los campamentos de criaturas (n008, n00K), no de las oleadas. Propuesta enviada: tramo 1 pandas + bosque, tramo 2
  las oleadas de Sanctuary; a la espera de Leon.
- 06/12, Leon acepta la propuesta pandaren tal cual (tramo 1 pandas + bosque con ShodoPan, hidra plateada y anciano
  furbolg de élites; tramo 2 las oleadas originales de Sanctuary).
- 06/12, Leon: los **jefes de la Torre** son los minijefes del código de TD Dark Citadel, y los **brasileños** de
  «Attack of the Brazilians» van a la Ciudad (peruanos) con sus 13 variantes y escalas. Leído (sólo lectura):
  - Dark Citadel (MPQ sin nombres; modelos en bloques sin nombre, se identifican al construir): minijefes WTF
    mbw1 Faraón Love Shady, mbw2 El Turry, mbw3 «Susani Elektra» (Susana Higuchi), mbw4/mbw5 Sideral humano y
    bebasaurio, mbw6 Pio Chicken, nbw1 «Gahela Kakanero», nbw2 Chupetín Trujillo; y pca1 Pedro Castillo («Asnillo»),
    can1 «Canibal Torres» (Aníbal Torres), sid1 fan bebasaurio. Varios son personas reales (antes se dejaron
    fuera): consultado a Leon.
  - Attack of the Brazilians: un solo modelo, Fetish.mdx (98 KB; Troll Shaman 146 KB para el renegado). 13
    brasileños base hfoo: h001 (vida 20), h003, h005 (0,9; 10), h007 (0,75; 5; vel. 400), h008 (0,75; 5), h00S (5,0;
    150), h012 (0,75; 1; 400), h013 (0,9; 10), h014 (3,0; 50), h015 (3,0; 75), h016 (0,9; 10), h00U (2,0; 50; 400),
    h00W (5); además E001 renegado (2,0), h01C zombi y u000 langosta.
- 06/12, Leon: «lo que está para optimizar aplícalas, prepara el plan». Se toma su «sí» como que entran todos los
  minijefes (Gahela en línea aparte por si la quita). Modelos optimizados en work/.../unidades-v32v/
  (scripts/optimizar-unidades-v32v.sh: 2,05 → 1,16 MB) y plan de construcción en **devmission-viaje-v32u.md**
  (fases v32u terreno/puntos/ruta, v32v unidades y brasileños, v32w Torre AAA).
- 06/12, **v32u preparado** (hacer-v32u.sh, sin armar el .w3x; detalle en devmission-viaje-v32u.md, «Implementado»):
  pantalla de listos sin negro (reloj y fundido primero, un hilo por jugador); terreno del guardado de las 18:00 con
  Altar; arenas viejas desplazadas; escenarios 9 ESD, 10 Pandaren (2 tramos), 11 Overcraft, 12 Altar y 13 Torre
  (3 tramos provisionales); Costa con los puntos de Leon (corregido: ninguno descartado; Grom con los marcadores nuevos de Leon: 92 oleada, 20 tienda, 40 munición); viaje de 13 mapas;
  razas provisionales 5/7/0/4/6 (la 9 no existe); música con los temas 1-10 (11-17 faltaban desde v32n). Leon confirmó
  todos los minijefes, Gahela incluida. Validated: pJASS de normal y -lan, dos pasadas, puntos y rects revisados.
- 06/12, **v32v armada** (hacer-v32v.sh; detalle en devmission-viaje-v32u.md, «v32v / Implementado»): razas 9 Overcraft,
  10 Bosque del Anciano, 11 Panda Wars y 12 Sanctuary con ids de letra (zcA0…), Altar sin dinosaurios e Illidan,
  variantes de comunes y élites por raza, brasileños en la Ciudad (jefes Negro Cabeza y Brazilian, 4 voces al morir).
  v32v sha256 b82c54c9…, -lan f96a1b07…; Validated en estático, sin jugar.
- 06/12, **v32w armada** (hacer-v32w.sh; detalle en devmission-viaje-v32u.md, «v32w / Implementado»): Torre AAA con 5
  tramos y 10 waves (Ola_Max, Mis_I), raza 13 'D' de memes, minijefes con voz de entrada y muerte. v32w sha256
  7448565…, -lan 69c4ad81…; Validated en estático, sin jugar.
- 06/12, **v32x**: v32w se cerraba al terminar de cargar; `umh1` a entero y precarga `YN` sólo razas 0-8
  (hacer-v32x.sh). sha256 6e803118…, -lan 08a611c6…; sin jugar.
