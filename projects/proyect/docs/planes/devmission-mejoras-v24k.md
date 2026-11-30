# Dev Mission v24k: auditoría de mejoras, mutaciones y jefes (para revisión de Leon)

Fecha: 25/11/2026. Base: `TerrainDev-Titulo-v24j.w3x` (sha `4f30b841…`). Fuente leída: el `war3map.j` de v24j y su
`war3map.w3u`. Es una **auditoría estática del código**: nada de esto se ha jugado. Los valores "T1..T5" son la calidad
de la carta (amarillo, verde, celeste, morado, rojo).

Nada se construye hasta que Leon dé el visto bueno a esta lista. Las marcas significan:

- **ROTA**: no hace nada o hace algo distinto de lo que dice.
- **DÉBIL**: funciona, pero aporta poco con las reglas actuales.
- **DESBALANCE**: funciona, pero se sale de escala.
- **OK**: sin problemas vistos.

---

## 1. Lo que pediste, tal como lo entiendo (cambios de v24k)

| Tema | Ahora (v24j) | v24k propuesto |
|---|---|---|
| Mejoras base por oleada | 4 pasos de héroe + Armas (2 la primera vez, luego +4, hasta 8) | **2 pasos de héroe + 2 cartas de Armas** por oleada |
| Rachas | dan hasta 2 pulls extra (1 cada 3 puntos) | **no dan pulls** (siguen el anuncio, la voz y el icono) |
| MVP (2+ jugadores) | 1 pull extra de héroe | **1 pull extra de Armas + 1 pull extra de héroe** al mejor jugador |
| Bolsas | sin oro desde v23g; sólo suerte (+1 cada 5 bolsas) | sin oro (igual); ver la pregunta P5 |
| Oro | 200 por oleada ganada; pull de Armas 100, pull de héroe 100 | **300 fijos por oleada** = 1 pull de Armas + 2 de héroe |
| Tiers nuevos | T2 y T3 ya tras la oleada 1; T4 tras la 2, T5 tras la 3, T6 tras la 4 | **un tier cada 2 oleadas**: T2 tras la 1, T3 tras la 3, T4 tras la 5 |
| Salto de daño por tier | +20 % a +50 % de DPS por tier (francotirador sólo +10 %) | **≈ +60 % por tier** en todas las categorías (tabla en 2.2) |
| Cartas | 40 cartas de héroe/arma, muchas solapadas | **fusionadas en 22**, con valores más altos (sección 3) |
| Mutaciones | 39, varias repetidas | **fusionadas en 26**, sin curación en % de vida en combate (sección 4) |

En modo de 5 oleadas (`Ronda_Paso` 2), con este calendario el tope práctico es **T3** y T4 sólo existiría tras la
oleada 5, que es la última. Si quieres llegar a T4 jugando, ver la pregunta P2.

---

## 2. Armas

### 2.1 DPS actual por tier (daño × perdigones / intervalo, sin cartas)

| Categoría | T1 | T2 | T3 | T4 | T5 | T6 | Salto T1→T3 |
|---|---|---|---|---|---|---|---|
| Misiles | 142 | 214 | 314 | 428 | 570 | 741 | ×2,2 |
| Subfusiles | 150 | 231 | 296 | 396 | 510 | 627 | ×2,0 |
| Rifles | 196 | 263 | 328 | 434 | 540 | 650 | ×1,7 |
| Francotiradores | 150 | 197 | 215 | 293 | 359 | 443 | **×1,4** |
| Escopetas (3 perdigones) | 240 | 390 | 474 | 669 | 786 | 960 | ×2,0 |
| Cuerpo a cuerpo | 299 | 500 | 752 | 1053 | 1448 | 1895 | ×2,5 |
| Explosivos | 111 | 168 | 238 | 322 | 420 | 548 | ×2,1 |

Hallazgos:

- **DÉBIL**: del T2 al T3 el subfusil sube un 28 % y el francotirador un 9 %. Por eso no se nota la mejora de tier.
- **DESBALANCE**: el cuerpo a cuerpo dobla a todo lo demás desde el T2 (es el único sin cargador ni recarga, y eso lo
  compensa en parte). Los explosivos tienen el DPS más bajo, aunque hacen daño en área.

### 2.2 Propuesta: daño por tier con un salto fijo de ×1,6

Se multiplica **el daño por bala** del T1 de cada categoría. Cadencia, cargador y recarga siguen siendo los del modelo
de cada tier. DPS resultante (T1 sin cambios):

| Categoría | T1 | T2 | T3 | T4 | T5 | T6 |
|---|---|---|---|---|---|---|
| Misiles | 142 | 228 | 364 | 583 | 932 | 1492 |
| Subfusiles | 150 | 240 | 384 | 614 | 983 | 1573 |
| Rifles | 196 | 314 | 502 | 803 | 1284 | 2055 |
| Francotiradores | 150 | 240 | 384 | 614 | 983 | 1573 |
| Escopetas | 240 | 384 | 614 | 983 | 1573 | 2517 |
| Cuerpo a cuerpo | 299 | 449 | 673 | 1009 | 1514 | 2271 (×1,5 por tier, para no ampliar su ventaja) |
| Explosivos | 111 | 178 | 284 | 455 | 728 | 1165 (ventaja: área) |

Con un T3 y sin cartas, el jefe de la oleada 5 (12 400 de vida, armadura 10) cae en unos 50 s con un jugador.

### 2.3 Cartas de Armas que siguen como están

- **Subir tier (86) / Arma nueva (87)**: sube un tier del arma de esa categoría, o da el T1 de una nueva. OK. Sólo
  cambia cuándo se permiten (calendario de la sección 1).
- **Vida extra (88)**: +1 vida (Reencarnación), máx. 3. OK.

---

## 3. Cartas del jugador

### 3.1 Estado actual (todas las que pueden salir)

**Daño y crítico**

| Id | Carta | Qué hace (T1..T5) | Máx. | Estado |
|---|---|---|---|---|
| 20 | Filo | +6/9/15/24/30 % de daño de todas las armas | 5 | DÉBIL frente al tier |
| 108 | Afilado | +2/3/5/7/9 % de daño (relleno cuando no queda nada) | – | DÉBIL; duplica Filo |
| 83 | Calibre | +10/15/25/40/50 % de daño de una categoría | 4 | OK |
| 109 | Calibre menor | +3/5/8/12/15 % de daño de una categoría (relleno) | – | DÉBIL; duplica Calibre |
| 23 | Golpe de suerte | +4/6/10/16/20 % de crítico (×2) global | 4 | OK |
| 120 | Puntería letal | +3/4/6/8/10 % de crítico de una categoría | 4 | DÉBIL; duplica Golpe de suerte |
| 119 | Precisión | −10/15/20/28/36 % de dispersión de una categoría (tope 80 %) | 3 | DÉBIL salvo escopeta |

**Arma (por categoría)**

| Id | Carta | Qué hace (T1..T5) | Máx. | Estado |
|---|---|---|---|---|
| 111 | Cadencia | +4/6/8/11/14 % de cadencia | 5 | DÉBIL |
| 112 | Alcance | +5/8/11/15/20 % de alcance | 4 | DÉBIL |
| 113 | Bala rápida | +6/9/13/18/24 % de velocidad de bala | 4 | DÉBIL; casi no se nota |
| 114 | Calibre grueso | +6/9/13/18/24 % de área y tamaño de bala | 4 | OK |
| 115 | Cargador ampliado | +8/12/16/22/30 % de cargador (mín. +1) | 4 | OK |
| 116 | Cartuchos extra | +10/15/20/28/36 % de reserva | 4 | DÉBIL: la munición se llena cada oleada y hay recarga automática |
| 84 | Cargador ágil | −8/12/20/32/40 % de tiempo de recarga (tope 60 %) | 3 | OK |
| 117 | Perforación | atraviesa +1/1/1/2/2 enemigos | 3 | OK |
| 118 | Perdigones | +1/1/1/2/2 perdigones por disparo | 3 | OK |

**Defensa y curación**

| Id | Carta | Qué hace (T1..T5) | Máx. | Estado |
|---|---|---|---|---|
| 21 | Vitalidad | +80/120/200/320/400 de vida | 5 | OK |
| 105 | Fortaleza | +25/40/60/90/120 de vida (relleno) | – | DÉBIL; duplica Vitalidad |
| 122 | Armadura | +1/2/3/4/6 de armadura | 4 | OK |
| 27 | Evasión | +5/5/10/10/15 % de evasión (tope 50 %) | 5 | OK |
| 121 | Regeneración | +2/3/5/8/12 de vida por segundo | 4 | DÉBIL |
| 123 | Robo de vida | cura el 1/2/3/4/5 % del daño hecho | 4 | DÉBIL |
| 124 | Curación al matar | +3/5/8/12/16 de vida por muerte | 4 | DÉBIL |
| 125 | Segundo aliento | al salir el jefe, X s (5/7/10/14/20) de vida que se rellena | 3 | OK |

**Movimiento y dash**

| Id | Carta | Qué hace (T1..T5) | Máx. | Estado |
|---|---|---|---|---|
| 22 | Zancada | +10/15/25/40/50 de velocidad | 4 | OK |
| 106 | Paso ligero | +3/5/8/12/15 de velocidad (relleno) | – | DÉBIL; duplica Zancada |
| 24 | Impulso extra | +1 carga de dash (hasta 4) | 2 | OK |
| 25 | Enfriamiento | −6/8/10/12/15 % de recarga del dash (tope 3,5 s) | – | DÉBIL; 4 cartas de dash |
| 78 | Dash largo | +6/8/10/12/15 % de distancia (tope 36 %) | – | DÉBIL |
| 79 | Dash veloz | −5/7/9/11/13 % de duración (tope 30 %) | – | DÉBIL |
| 81 | Pilas reforzadas | +25 % de carga de la batería (con Pacto de sombras) | 3 | sólo con Pacto de sombras |
| 82 | Recarga rápida | +50 % de recarga de la batería (con Pacto de sombras) | 2 | sólo con Pacto de sombras |

**Oro, bolsas y suerte**

| Id | Carta | Qué hace (T1..T5) | Estado |
|---|---|---|---|
| 26 | Botín | +8..40 % de oro de las bolsas | **ROTA**: las bolsas no dan oro (ya bloqueada en `Car_Disp`) |
| 38 | Bolsa doble | 8..40 % de soltar dos bolsas | **ROTA** (ya bloqueada) |
| 107 | Fortuna | +2..12 % de oro de las bolsas (relleno) | **ROTA** y **sigue saliendo** como relleno |
| 19 | Imán | +40..150 de radio para coger bolsas | DÉBIL: las bolsas sólo dan suerte |
| 110 | Recolector | +10..40 de radio de bolsas (relleno) | DÉBIL; duplica Imán |
| 18 | Reembolso | devuelve el 5..20 % del oro gastado (tope 50 %) | DÉBIL con oro fijo |
| 37 | Interés | +3..10 % del oro guardado al acabar la oleada (tope 250) | DESBALANCE con oro fijo: premia no gastar |
| 126 | Trébol | +2/3/4/6/8 a la tirada de calidad | OK |

**Malditas (salen de vez en cuando como 4.ª carta)**

| Id | Carta | Qué hace | Estado |
|---|---|---|---|
| 28 | Pacto maldito | +40 % de daño, −25 % de vida máxima | OK |
| 33 | Sed de sangre | +50 % de daño; los orbes de vida curan la mitad (12,5 %) | OK |
| 36 | Ruleta | +10 % de crítico, críticos ×3, −20 % de vida máxima | OK |
| 80 | Pacto de sombras | +20 % de daño, +35 de velocidad, dash con batería | OK |
| 34 | Codicia | +150 de oro por oleada, mitad de suerte | DESBALANCE con oro fijo: 1,5 pulls más por oleada |
| 35 | Pacto mutante | +8 % de daño por cada mutación activa y sube una mutación | revisar: con 10 mutaciones son +80 % |
| 39 | Purga | quita una mutación | OK |

Las técnicas de cada personaje (40–77, 89–104) no se tocan en esta auditoría.

### 3.2 Propuesta: 22 cartas fusionadas y más fuertes

| Nueva carta | Junta | T1..T5 | Máx. |
|---|---|---|---|
| **Filo** | Filo + Afilado | +12/18/25/35/45 % de daño de todas las armas | 4 |
| **Calibre** (categoría) | Calibre + Calibre menor | +20/30/40/55/70 % de daño de la categoría | 4 |
| **Puntería** (categoría) | Puntería letal + Precisión | +6/9/12/16/20 % de crítico y −15..40 % de dispersión | 3 |
| **Golpe de suerte** | (igual) | +6/9/12/16/20 % de crítico global | 3 |
| **Cadencia** (categoría) | (igual) | +8/12/16/22/28 % | 4 |
| **Alcance** (categoría) | Alcance + Bala rápida | +10/15/20/28/35 % de alcance y de velocidad de bala | 3 |
| **Calibre grueso** (categoría) | (igual) | +12/18/25/35/45 % de área y tamaño | 3 |
| **Cargador** (categoría) | Cargador ampliado + Cartuchos extra + Cargador ágil | +15..50 % de cargador y −10..35 % de recarga | 4 |
| **Perforación** | (igual) | +1/1/1/2/2 | 3 |
| **Perdigones** | (igual) | +1/1/1/2/2 | 3 |
| **Vitalidad** | Vitalidad + Fortaleza | +150/220/320/450/600 de vida | 4 |
| **Defensa** | Armadura + Evasión | +2 arm./+5 %, … hasta +7 arm./+15 % | 4 |
| **Vampirismo** | Robo de vida + Curación al matar + Regeneración | 2..6 % del daño, +6..25 por muerte, +4..15/s | 4 |
| **Segundo aliento** | (igual) | (igual) | 3 |
| **Zancada** | Zancada + Paso ligero | +20/30/40/55/70 de velocidad | 3 |
| **Dash** | Enfriamiento + Dash largo + Dash veloz | −10..25 % de recarga, +10..30 % de distancia | 3 |
| **Impulso extra** | (igual) | +1 carga | 2 |
| **Trébol** | Trébol + Imán + Recolector | +3/5/7/9/12 a la calidad y +100 de radio de bolsas | 3 |
| **Ahorro** | Reembolso + Interés | +20/30/45/60/80 de oro al acabar la oleada | 2 |
| **Batería** (sólo con Pacto de sombras) | Pilas reforzadas + Recarga rápida | +25 % de carga y +50 % de recarga | 2 |
| Malditas | Pacto maldito, Sed de sangre, Ruleta, Pacto de sombras, Pacto mutante, Purga | sin cambios; Pacto mutante con tope +40 % | – |
| **Codicia** | (igual) | +100 de oro por oleada (antes 150), mitad de suerte | 1 |

Se quitan: Botín, Bolsa doble y Fortuna (no hacen nada) y todas las de relleno (Afilado, Calibre menor, Fortaleza,
Paso ligero, Recolector). Cuando un jugador ya tiene todo al máximo, el relleno pasa a ser **+5 % de Filo** u **oro**.

Con 2 pasos por oleada, en 5 oleadas se eligen unas 10 cartas de héroe y 10 de Armas, sin contar pulls comprados. Con
22 cartas y topes de 2–4, se llega a nivel 2 de una carta en 2–3 oleadas.

---

## 4. Mutaciones de los enemigos

Escala real (`Mut_Aparece`): los efectos de grupo élite cuentan al 50 % en el jefe, los del grupo común al 35 % en
élites y jefe, y después todo se multiplica por ×0,5 en comunes y ×0,25 en élites y jefe. La regeneración se aplica
como **porcentaje de la vida máxima** (×0,25). Los textos de abajo son los que se ven en el juego (`Mut_DesN`, nivel 1 →
nivel 6). El valor por nivel es 2, 3, 4, 5, 6, 8.

### 4.1 Jefe (13)

| Id | Mutación | Qué dice (nivel 1 → 6) | Estado |
|---|---|---|---|
| 0 | Coloso | jefe +15 % → +60 % de vida | OK; solapa con 143, 146 y 147 |
| 1 | Escolta | el jefe llega con 4 → 16 élites | DESBALANCE en nivel alto |
| 2 | Furia | con media vida, +100 % → +400 % de ataque y +60 % → +240 % de carrera | DESBALANCE en nivel alto |
| 3 | Corona | el jefe gana 1 → 4 mejoras de súper élite | **DESBALANCE**: puede recibir la estadística de regeneración (hasta 2,5 % de vida/s; 310/s con 12 400 de vida) |
| 130 | Caparazón | jefe +3 → +10 de armadura | OK; solapa con 143 |
| 131 | Sangre eterna | jefe recupera 0,25 % → 1 % de vida/s | **DESBALANCE**: 124/s con 12 400 de vida, casi lo que hace un T1 |
| 132 | Embestida | jefe +10 → +40 % de ataque y +8 → +30 % de carrera | OK; solapa con 144 y 145 |
| 142 | Amplificación | jefe +10 → +40 % de daño | solapa con 146 y 147 |
| 143 | Coraza ancestral | jefe +2 → +6 de armadura y +5 → +20 % de vida | duplica Caparazón + Coloso |
| 144 | Ira | jefe +8 → +30 % de velocidad de ataque | duplica Embestida |
| 145 | Paso firme | jefe +5 → +20 % de carrera | duplica Embestida |
| 146 | Gigante | jefe +8 → +30 % de vida y +5 → +20 % de daño | duplica Coloso + Amplificación |
| 147 | Tirano | jefe +3 → +13 % de todo | OK |

### 4.2 Élites (10)

| Id | Mutación | Qué dice (nivel 1 → 6) | Estado |
|---|---|---|---|
| 4 | Ascenso | +2 → +8 élites más por tipo | solapa con Promoción |
| 5 | Promoción | el 20 % → 80 % de los comunes son élite | DESBALANCE en nivel alto; solapa con Ascenso |
| 6 | Élite feroz | élites y jefe ganan 1 → 2 pasivas de súper élite | OK |
| 7 | Último aliento | al morir, élites y jefe explotan por (30 + 15·ronda) × valor | OK |
| 133 | Élite robusta | élites y jefe +20 % → +80 % de vida | OK |
| 134 | Élite furiosa | +15 % → +60 % de daño | OK |
| 135 | Élite ágil | +10 → +40 % de carrera y ataque | solapa con Furiosa |
| 148 | Élite blindada | +1 → +4 de armadura | solapa con Robusta |
| 149 | Élite regenerante | élites y jefe recuperan 0,25 % → 1 % de vida/s | **DESBALANCE** (igual que Sangre eterna) |
| 150 | Súper élite | activa las tiradas de súper élite | revisar su estadística de regeneración (0,5–2,5 %/s) |

### 4.3 Todos (16)

| Id | Mutación | Qué dice (nivel 1 → 6) | Estado |
|---|---|---|---|
| 8 | Piel gruesa | +25 % → +100 % de vida | OK |
| 9 | Marea rápida | +20 % → +80 % de carrera | solapa con Asalto inicial |
| 10 | Veteranos | los 3 tipos más viejos: +60 % → +240 % de vida y +50 % → +200 % de daño | OK |
| 11 | Horda | +40 % → +160 % de unidades | DESBALANCE en nivel alto (rendimiento) |
| 12 | Pocos pero fuertes | menos unidades con ×2 → ×5 de vida y daño | OK |
| 13 | Espinas | élites y jefe devuelven 4 → 16 % del daño; "rondas 3, 9 y 10 +arm." | **ROTA (texto)**: la armadura va a los **tipos** 3, 9 y 10, no a las rondas; con 5 oleadas el texto confunde |
| 14 | Lluvia de flechas | los de distancia atacan +25 → +100 % más rápido | solapa con Frenesí |
| 15 | Red de pesca | la raza ataca y corre +30 → +120 % | OK; el nombre es de nagas pero vale para todas |
| 16 | Asalto inicial | la oleada sale antes y los primeros corren +30 → +120 % | solapa con Marea rápida |
| 17 | Regeneración | todos recuperan 0,5 % → 2 % de vida/s | **DESBALANCE** en élites y jefe |
| 136 | Coraza | todos +2 → +8 de armadura | OK |
| 137 | Colmillos | todos +20 % → +80 % de daño | solapa con Frenesí |
| 138 | Frenesí | todos atacan +15 → +60 % más rápido | OK |
| 139 | Vanguardia | cuerpo a cuerpo +35 % → +140 % de vida y +10 → +40 % de carrera | OK |
| 140 | Marea creciente | pasados 30 s, los que salen +30 % → +120 % de vida y +20 → +80 % de daño | OK |
| 141 | Estallido | el 20 % → 80 % de los enemigos explota al morir (8 + 4·ronda) × valor | OK |

Los textos estáticos de `Cua_Des` de las mutaciones muestran valores antiguos; el juego usa `Mut_DesN`, así que sólo se
ven si falla este. Se corregirán igual.

### 4.4 Propuesta: 30 mutaciones (corregido: el borrador decía 26; son 9 de jefe + 7 de élites + 14 de todos)

**Regla nueva de curación enemiga.** Ningún enemigo se cura en % de vida mientras recibe daño. Sangre eterna, Élite
regenerante, Regeneración y la estadística de regeneración de súper élite pasan a curar **sólo si llevan 3 s sin
recibir daño**, con un tope del 2 % de vida/s. Así un arma de tier temprano siempre gana al jefe si le sigue disparando.

| Grupo | Fusión propuesta |
|---|---|
| Jefe | **Coloso** = Coloso + Gigante (vida, y daño en niveles altos) · **Caparazón** = Caparazón + Coraza ancestral (armadura y algo de vida) · **Embestida** = Embestida + Ira + Paso firme · **Amplificación** (daño) · **Tirano**, **Furia** (tope +200 % de ataque), **Escolta** (tope 10 élites), **Corona** (sin regeneración en combate), **Sangre eterna** (sólo fuera de combate) → 9 |
| Élites | **Ascenso** = Ascenso + Promoción · **Élite robusta** = Robusta + Blindada · **Élite furiosa** = Furiosa + Ágil · **Élite feroz**, **Último aliento**, **Élite regenerante** (fuera de combate), **Súper élite** → 7 |
| Todos | **Marea rápida** = Marea rápida + Asalto inicial · **Frenesí** = Frenesí + Lluvia de flechas · **Colmillos** · **Piel gruesa**, **Veteranos**, **Horda** (tope +100 %), **Pocos pero fuertes**, **Espinas** (texto corregido), **Red de pesca**, **Regeneración** (fuera de combate), **Coraza**, **Vanguardia**, **Marea creciente**, **Estallido** → 14 |

Las mutaciones fusionadas se quedan con la suma de sus efectos en el mismo nivel. Por ejemplo, Embestida de nivel 1:
+10 % de ataque, +8 % de carrera y +8 % de velocidad de ataque.

---

## 5. Enemigos: parámetros base (w3u, un jugador)

Mismos valores en las 7 razas (humanos 0, nagas 5, peruanos 6…). Daño = base + 1 dado de N caras.

| Tipo | Común vida / arm. / daño | Élite vida / arm. | Jefe | Jefe vida / arm. / daño |
|---|---|---|---|---|
| 0 | 120 / 0 / 5–6 | 320 / 2 | sale su élite como jefe | 1400 por jugador |
| 1 | 100 / 0 / 5–6 | 320 / 2 | zj·1 | 2800 / 4 / 11–15 |
| 2 | 100 / 0 / 3–4 | 320 / 2 | zj·2 | 4000 / 4 / 5–9 |
| 3 | 210 / 3 / 7–8 | 320 / 5 | zj·3 | 5200 / 7 / 15–19 |
| 4 | 160 / 3 / 4–5 | 320 / 5 | zj·4 | 6400 / 7 / 9–13 |
| 5 | 200 / 3 / 4–5 | 320 / 5 | zj·5 | 7600 / 7 / 9–13 |
| 6 | 380 / 6 / 7–9 | 320 / 8 | zj·6 | 8800 / 10 / 15–22 |
| 7 | 150 / 0 / 3–4 | 320 / 2 | zj·7 | 10000 / 4 / 7–11 |
| 8 | 620 / 6 / 9–11 | 320 / 8 | zj·8 | 11200 / 10 / 20–27 |
| 9 | 1200 / 6 / 14–19 | 320 / 8 | zj·9 | 12400 / 10 / 33–47 |

- Las **élites** suben su vida en el juego al 20 % del jefe de la ronda: 560 (oleada 1), 1040, 1520, 2000 y 2480
  (oleada 5). Además reciben mutaciones y, con Súper élite, ×1,25–2,55 de vida y daño.
- La mitad de los comunes sale con el doble de vida (v23h).
- **Jefes por oleada** (5 oleadas): 1.ª élite-jefe 1400 + 2800; 2.ª 4000 + 5200; 3.ª 6400 + 7600; 4.ª 8800 + 10000;
  5.ª 11200 + 12400. A eso se suman las mutaciones de jefe (Coloso, Gigante…) y Segundo aliento no les afecta.
- El daño del jefe además suma el 2,5 × el daño base del común en Súper élite y en Corona.
- Armadura en 1.27b: cada punto reduce un ~6 %. Con 10 de armadura el jefe recibe un 62 % del daño; con Caparazón
  nivel 6 (+10) y Coraza (+8), recibiría alrededor de un 37 %.

Sin cambios propuestos en estos números hasta jugar con el nuevo daño de tier. Si el T3 se queda corto contra el jefe
de la oleada 5, la opción es bajar la vida de los jefes 9 y 10 y no subir más el daño.

---

## 6. Preguntas para Leon

- **P1. Primera sangre.** Ahora da 1 pull extra de héroe. ¿Se queda, se quita o pasa a dar oro?
- **P2. Calendario de tiers.** Con "un tier cada 2 oleadas" quedaría T2 tras la oleada 1, T3 tras la 3 y T4 tras la 5.
  Con 5 oleadas el T4 no se llega a usar. ¿Lo dejo así o el T4 tras la 4?
- **P3. Oro por oleada.** ¿300 fijos (1 mejora de arma + 2 de habilidades a 100 cada una) o prefieres otro precio?
- **P4. MVP con un solo jugador.** Ahora el MVP sólo existe con 2 o más jugadores. ¿Se queda así?
- **P5. Bolsas.** Sólo dan suerte. ¿Se quedan así, se quitan o se convierten en otra cosa?
- **P6. Fusiones.** ¿Te sirven las 22 cartas y las 30 mutaciones propuestas (el borrador decía 26 por error), o quieres cambiar alguna?
- **P7. Curación enemiga.** ¿Sirve que sólo se curen fuera de combate (3 s sin recibir daño), o prefieres quitarles la
  curación del todo?

## 7. Estado

- Auditoría: **Scanned** (lectura del j y del w3u de v24j). Nada jugado.
- Corrección: la curación del jefe no venía de Corona (sólo da pasivas y daño), sino de la súper élite con la
  estadística 5 (regeneración), que también puede tocarle al jefe. En v24k también pasa a "fuera de combate".

## 8. v24k construida (25/11/2026)

Leon: "si, tal cual" más cuatro añadidos. Respuestas tomadas por defecto: P1 primera sangre sigue; P2 T4 tras la
oleada 5; P3 300 de oro; P4 MVP sólo con 2+ jugadores; P5 bolsas sólo con suerte; P6 22 cartas y 30 mutaciones;
P7 curación sólo tras 3 s sin recibir daño (y como mucho 2 % de vida por segundo).

Añadidos de Leon:
- Alcance de armas en tiers bajos: Misiles 1200 fijo; Subfusiles 950→1200; Rifles 1250→1650; Escopetas 650→800;
  Explosivos 900→1050; Francotiradores igual. El texto "Alcance N" de cada arma, igual.
- Rifle y escopeta disparan un 50 % más rápido (intervalo ÷ 1,5). Daño por tier: DPS del T1 × 1,6 por tier
  (cuerpo a cuerpo × 1,5). Tabla completa en `work/titulo-devmission-20261026/v24k/armas-v24k.txt`.
- Enemigos a distancia (común con alcance ≥ 200): +20 % del alcance del común (común), +30 % (élite), +50 % (jefe),
  tope 1600, adquisición ≥ alcance + 200. 131 unidades; lista en `v24k/alcance-enemigos-v24k.txt`.
- Refuerzos del jefe: multiplicador (3k+1)/2 en la llamada k = 2, 3, 5, 6, 8… (hasta la llamada 12), sin depender de
  los jugadores; el tipo más nuevo sigue ×2.

Fuentes: `scripts/v24k.py` (j), `scripts/objetos_v24k.py` (w3u), `scripts/hacer-v24k.sh`, lanzadores
`entrar-v24k.sh` y `entrar-v24k-intro-original.sh`. Sólo cambian `war3map.j` y `war3map.w3u` (bytes-diff).

| Mapa | SHA-256 |
|---|---|
| TerrainDev-Titulo-v24k.w3x | `e5da18e2332c9b60a8b02c1c7aef3d6d2e9089c6e8ab1a14fffe398de797d6b1` |
| TerrainDev-Titulo-v24k-intro-original.w3x | `dedfcd61b8638956451500b09bc8c0d45e4d2cfcbcc2bea67594d91f424e2367` |

Estado: **Validated** (pJASS correcto, dos pasadas iguales, reextracción por hash, `mpq verify`). Sin jugar: falta
comprobar en partida el ritmo de oro y tiers, las cartas fusionadas, la curación fuera de combate, los refuerzos y el
alcance de los enemigos.
