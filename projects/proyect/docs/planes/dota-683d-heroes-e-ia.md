# Estudio DotA 6.83d: Cairne, Fénix, Invoker, Tinker, Io y la IA aliada

Fecha: 30/11/2026. Estado: **Scanned** (lectura estática de datos y JASS; nada compilado, importado ni jugado).

## Petición de Leon

- "el cairne de dota 1, la podemos ver como esta y traer sus efectos o como hace sus habilidad ya que en nuestro mapa
  es como casi una imitacion a sus poderes, traeremos al fenix, Invoker, tinker,Io."
- "en cuanto a la IA si, serian como aliados que de momento podria haber 2 para probar"
- "estudia como estan las habilidades, tiempos y otros para hacerlos en nuestro mapa con nuestro sistema, asi que no
  sera un simple copia y pega"

## Fuentes (originales sin tocar en `/home/snz/Documentos/dot`)

| Mapa | SHA-256 | Uso |
|---|---|---|
| DotA v6.83d.w3x (IceFrog) | 326d7ea8…07495 | héroes: datos, código y efectos |
| DotA v6.83dAI PMV 1.42 EN.w3x (IA de Ciel, "6.83d.1.5") | 908a8548…b9793 | IA |
| 4 Pleistocene Era.w3x ("DotA 6.8 AI") | c257afcd…9ce31 | misma IA, más vieja; sin uso |
| DotA Allstars 6.88u4.w3x (DracoL1ch) | cc0c2a34…ddb | sin IA; sin uso por ahora |

Trabajo en `Proyect/work/dota-ref-20261130/`:
- `orig/`: copias; `x683*`: extracciones; `n683/`: 6.83d con 1242 de 1283 nombres recuperados (`wc3ctl mpq name-recover`).
- `ana/x683r.j`, `ana/x683air.j`: j con saltos de línea normales y rawcodes en forma `'A1AA'` (el mapa los guarda como enteros).
- `herr/`: `dota_datos.py` (SLK con X/Y persistentes y perfiles), `volcar.py`, `cierre.py` (código ligado a un rawcode),
  `resumen.py`, `ver.py`.
- Resultados:
  - `ana/habilidades-683d.md`: 194 habilidades con sus datos por nivel;
  - `ana/textos-683d.txt`: textos por nivel;
  - `ana/codigo/<raw>.j` y `ana/resumen-codigo.txt`: código por habilidad;
  - `ana/ia-5heroes.txt`: ramas de la IA de los cinco.

## Cómo está hecho DotA (lo que nos sirve aunque no copiemos)

- **Bases del motor y código:** casi todas las habilidades son `ANcl` (Channel, dummy) y el efecto lo hace JASS. Cuando
  conviene, usan una habilidad nativa lanzada por un dummy `e00E` (LOSBlocker invisible), por ejemplo:
  - March of the Machines = Stampede (`ANst`) en espiral;
  - Heat Seeking Missile = Fan of Knives (`AEfk`);
  - Laser = Drunken Haze (`ANdh`).

  Es lo mismo que nuestras «habilidades por copia».
- **Estado por lanzamiento:** cada lanzamiento crea su trigger, con hashtable por `GetHandleId(trigger)`, temporizador
  de 0,02 s y eventos de muerte/hechizo del héroe para cortar. Mismo patrón que nuestro motor.
- **Grupos:** 120 grupos reciclados (`NTI`/`NSI`); aviso de error si se agotan.
- **Triggers:** no se destruyen al momento; se desactivan y se destruyen 60 s después (`S0I`), por la fuga o el
  cierre al destruir un trigger que está en ejecución. Útil para nuestra memoria.
- **Tipos de daño (`P6I`):** 1 = NORMAL+FIRE (mágico de hechizo), 2 = HERO+NORMAL (físico), 3 = HERO+MAGIC.
- **Coste en vida:** varias habilidades cuestan vida (Fénix), restada con `SetUnitState`.

## Héroes

Modelos de héroe, todos del juego:
- Cairne: `HeroTaurenChieftain` (escala 1,1);
- Fénix: `units\human\phoenix\phoenix` (1,05);
- Invoker: `HeroBloodElf` (1,25);
- Tinker: `HeroTinker` (1,0);
- Io: `units\nightelf\Wisp\Wisp` (1,3).

Efectos: casi todos del juego. Importados pequeños, a revisar uno por uno antes de traerlos: `FireNova2.mdx`
18 KB, `FireSpirit_2` 48 KB, `OrbFireX` 27 KB, `EarthlyEminence.mdl` 14 KB, `Explosion` 8 KB, `RadianceHands.mdx`
4 KB, `Firaga_2` / `FireRayTarget` / `PhoenixDown_2` / `LastWordDamage*` de 1-2 KB.

Marcas de lectura: «leído» = código leído a mano; «texto» = número de la descripción o del SLK, sin confirmar en el
código.

### Cairne (Tauren Chieftain, `O015`): base de nuestro Cairne

Nuestro Cairne (técnicas 70-77) ya imita a este: Grieta ancestral ≈ Earth Splitter, Espíritu ancestral ≈ Ancestral
Spirit, Estampida ≈ Echo Stomp en grande.

- **Echo Stomp `A1AA` (leído).**
  - Canalización de 1,4 s; CD 15 s; 100 de maná.
  - Al terminar, dos pisotones: uno en el héroe y otro en el espíritu, si está fuera.
  - Cada uno: radio 500 y daño 70 + 10 × nivel. Si los dos coinciden, un pisotón hace los dos tipos de daño.
  - Deja a los enemigos dormidos 2-5 s (texto) mediante un dummy con `A1A9` (base Great Stomp/`AOws`, orden `stomp`).
  - Efecto: unidad `h07Z` con el modelo `war3mapImported\Explosion` a escala 2 y velocidad de animación 2,5, vida 2 s.
  - A los 0,65 s un segundo barrido de radio 1000.
- **Ancestral Spirit `A1A8` (leído).**
  - CD 16 s; 110 de maná; alcance 1200.
  - Crea el espíritu `h07U`: el mismo modelo del Tauren, translúcido, invulnerable, etéreo, a la velocidad del héroe.
  - Tick de 0,02 s. Daña al atravesar en radio 300: 60-150 (texto).
  - Al volver, el héroe gana +3/+10 de daño y +1/+5 % de velocidad por golpeado (normal/héroe).
  - Efecto de salida: `AbsorbManaBirthMissile` en el pecho.
  - Mientras está fuera, la habilidad cambia a «volver» (`A2NI`).
- **Natural Order `A1CD` (texto):** aura que quita el 40 % de la resistencia base física y mágica.
- **Earth Splitter `A1A1` (código resumido).**
  - CD 100 s; 175 de maná; alcance 2400.
  - Grieta que tarda unos segundos (temporizador de 0,22 s y 3 s más).
  - Daño del 35 % de la vida máxima, en dos mitades física y mágica; ralentiza un 30 % durante 3 s (`A1CE`).
  - Efecto: `AncientProtectorMissile` a lo largo de la línea, radio 325.

### Fénix (Phoenix, `E02F`)

- **Icarus Dive `A1RJ` (leído).**
  - Cuesta el 15 % de la vida actual; CD 36 s.
  - Recorre media elipse de 1400 de largo y 500 de ancho en 100 ticks de 0,02 s (2 s) y vuelve al origen.
  - Translúcido (alfa 50) y sin colisión durante el recorrido.
  - Quema en radio 225: daño `20 × nivel − 10` y ralentiza un 25 % durante 4 s.
  - Un segundo lanzamiento (`A20N`) o Supernova lo cortan.
- **Fire Spirits `A1YX` (resumen).**
  - Cuesta el 20 % de la vida; CD 45-30 s.
  - 4 espíritus (`h0CU`) que giran alrededor del héroe.
  - Cada uno se lanza aparte (`A1Z2`) a una zona de radio 200: daño en el tiempo y −80/−140 de velocidad de ataque.
  - Efectos: `Firaga_2`, `FireNova2`.
- **Sun Ray `A1YY` (leído).**
  - CD 20 s; 100 de maná.
  - Rayo de 6 s (300 ticks) que cuesta el 6 % de la vida actual por segundo.
  - Gira hacia el cursor 1° por tick (7° en los primeros 35 ticks), no al instante.
  - Cada 0,2 s daña a lo largo del rayo en puntos cada 50, radio 155.
  - Daño: 15-30 + 1-4 % de la vida máxima, que sube hasta el doble con el tiempo; cura a los aliados la mitad.
  - Se puede avanzar con el rayo (alternar «immolation»).
  - Efectos: 5 rayos `SRAY` y `FireRayTarget` en el impacto.
- **Supernova `A1RK` (leído en parte).**
  - CD 110 s; 200 de maná.
  - El héroe se oculta y aparece un sol (`h0BX`…) de 6 s que quema a 60 por segundo en radio 1000.
  - Muere con 5 golpes de héroe enemigo.
  - Si aguanta: aturde 1,5 s, el héroe renace con vida y maná llenos, y se le reinician las habilidades
    (quitar y volver a dar cada una).
  - Efectos: `PhoenixDown_2`, `FireNova2`, `FireBlast`, `FireTrapUp`.

### Invoker (`H00U`)

Quas/Wex/Exort (`A21W`/`A21X`/`A21V`, 7 niveles) son esferas con bonos pasivos por instancia:
- Quas: +1 de regeneración por nivel;
- Wex: +2 % de velocidad de ataque y +1 % de movimiento;
- Exort: +3 de daño.

Invoke (`A21Y`; CD 22/17/12/5; maná 20-80) crea el hechizo de la combinación. Tabla `HLI[1..10]` en `main`:

| Combinación | Hechizo | Raw | Resumen (texto; el efecto sale del código) |
|---|---|---|---|
| WWW | EMP | A0VS | detona a los 2,9 s, área 675, quita hasta 550 de maná y daña 0,5 por maná |
| WWQ | Tornado | A0VK | hasta 3200 de distancia, eleva hasta 2,5 s, daño hasta 385 |
| WWE | Alacrity | A0VQ | aliado: +80 % de velocidad de ataque y +80 de daño durante 9 s; efecto `SpeedTarget` |
| QQW | Ghost Walk | A0XL | invisible; frena enemigos hasta un 50 % |
| QQQ | Cold Snap | A0VZ | cada golpe recibido aturde 0,4 s y daña 7 × Quas; misil `SpiritOfVengeanceMissile` |
| QQE | Ice Wall | A0VP | muro de hasta 12 s que frena y daña hasta 42 por segundo |
| EEE | Sun Strike | A0VG | a los 1,7 s, 100-475 repartido en radio 200; `VampPotionCaster` y `DoomDeath` |
| EEW | Chaos Meteor | A0VN | rueda hasta 1550 y daña hasta 325 por segundo; `NeutralBuildingExplosion` |
| EEQ | Forge Spirit | A0VO | 1 o 2 espíritus que quitan armadura; `feralspiritdone` |
| QWE | Deafening Blast | A0VM | onda que empuja hasta 1,75 s y desarma 1-4 s |

Encaja con nuestras Q/W/E/R si se adapta: por ejemplo Q/W/E = esferas y R = Invoke con 2 ranuras. Es el héroe más
grande: 10 hechizos.

### Tinker (`Ntin`)

- **Laser `A049`:** daño puro 80-320 y ceguera de 3 s (base Drunken Haze); CD 14 s.
- **Heat Seeking Missile `A05E`:** base Fan of Knives. 2 misiles a los héroes visibles más cercanos en 2500;
  125-350 de daño; CD 25 s.
- **March of the Machines `A0BQ` (leído):** un dummy con Stampede (`A05F`/`ANst`) intenta lanzar hasta 40 veces, en
  espiral (ángulo +0,4 rad y radio +10 por intento), hasta que una orden entra. 16-40 de daño por robot; CD 35 s.
- **Rearm `A065`:** reinicia los enfriamientos (`P25` quita y devuelve la lista de habilidades); canalización de 3/2/1 s.

### Io (Guardian Wisp, `O01F`)

- **Tether `A1TA` (base `AOcl`):** se une a un aliado; los dos ganan un 17 % de velocidad. El rayo
  `DragonHawkMissile` frena a quien lo cruza 0,75-2,25 s. Se rompe a más de 900. Comparte la regeneración. 12 s;
  CD 12 s.
- **Spirits `A1T8`:** 5 espíritus en 4 s que giran alrededor. Al tocar a un héroe enemigo explotan: 25-100 en radio
  300. Misil `FreezingBreathMissile`. CD 20-14 s.
- **Overcharge `A28Q`:** alternable. +40/+70 de velocidad de ataque y un 5-20 % menos de daño recibido; drena un 4,5 %
  de vida y maná por segundo. También lo recibe el aliado unido.
- **Relocate `A1TB`:** tras 2,5 s se teletransporta (con el aliado unido) durante 12 s y vuelve. Efectos
  `EarthlyEminence` y `NECancelDeath`. CD 90-60 s.

Encaja muy bien con bots aliados: está hecho para apoyar a otro héroe.

## IA de referencia (6.83d AI, de Ciel)

Ver `ana/informe-ia-683d.md` y `ana/ia-5heroes.txt`.

- **Estructura:**
  - bucle cada 1,5 s;
  - una función por héroe (`MGG`, 144 ramas);
  - eventos para reaccionar (al ser atacado, al ver un hechizo, al morir alguien);
  - espera al azar de 0,1 a 0,5 s antes de reaccionar.
- **Rama de cada uno (resumen):**
  - Cairne:
    - Earth Splitter: blanco a menos de 1200 con vida < 60 % (< 80 % si está atrapado); desde nivel 6;
    - Ancestral Spirit: si tiene maná para él y para el Stomp;
    - Echo Stomp: blanco a menos de 300 con vida < 70 %.
  - Fénix:
    - Icarus Dive contra el enemigo si tiene más del 70 % de vida, o menos del 30 % con aliados cerca;
    - Supernova con 1 enemigo o más a menos de 600 y la vida propia < 35 %;
    - Fire Spirits hacia el punto previsto del blanco.
  - Invoker: busca blancos en todo el mapa para Sun Strike, adelantándose 1,7 s a su posición, con daño
    37,5 + 46,87 × Exort.
  - Tinker:
    - Laser con más del 60 % de maná;
    - Missile si no;
    - Rearm cuando 2 o más habilidades tienen más de 10 s de enfriamiento y no hay enemigos a menos de 800 (o 3 o
      más con vida > 50 %).
  - Io: se une al aliado más cercano a menos de 900; Relocate a donde haga falta; mira si su vida + 10 es mayor que
    la del aliado.
- **Para nuestros 2 bots aliados:** la misma idea en pequeño, sobre las 3 técnicas de cada uno y nuestro disparo. Un
  tick por bot de 0,5 a 1,5 s y reglas por personaje (umbrales de vida, distancia, recarga). Reacción al recibir
  daño, retirada según la vida perdida por tick, y seguir al jugador o a la tienda en los descansos.

## Cómo se trae a nuestro sistema (propuesta, no hecho)

- Cada habilidad se rehace con nuestro motor: Q/W/E/R, tiers T1-T7 (daño por tier en lugar de por nivel), sin maná
  (CD), lanzada por copia dummy, y regla de área en lugar de un solo blanco.
- De DotA se toman la idea, los tiempos y radios (como proporción) y los efectos.
- Los números se reescalan a nuestras oleadas (vida de comunes, élites y jefes por mapa), no se copian.
- Efectos: los del juego se usan por ruta, sin importar nada. Los importados pequeños se revisan uno a uno en el visor
  antes de importarlos.
- Orden recomendado:
  1. Cairne: comparar su kit con el nuestro y llevarle los efectos y tiempos de Echo Stomp y Ancestral Spirit;
  2. Fénix;
  3. Io;
  4. Tinker;
  5. Invoker, el más grande.
- Bots: 2 aliados, que empiezan como Tauren o Cairne porque ya tienen técnicas. Cada héroe nuevo trae su rama de IA.

## Siguiente paso

Decidir con Leon por cuál empezar y si Cairne se rehace o sólo se le añaden efectos y tiempos. Después:
1. plan de versión v27x sobre v27w;
2. prueba de efectos en el visor;
3. implementación.

Nada de esto está jugado.
