# Poderes como los de Tauren y Cairne

Cómo se hacen las técnicas Q W E R de Tauren y Cairne en Dev Mission (v20r, v21m tiers, v22o, v23f área jugable).
Objetivo Warcraft III Classic 1.27b, JASS. Nombres y cifras de v26e: comprobarlos en el j vigente antes de usarlos.

Fuentes: `$M/scripts/v20r.py`, `v21m.py`, `v22o.py`, `objetos_v22o.py`, `v23f.py` y los planes
`Proyect/docs/planes/devmission-rework-habilidades-v20r.md`, `devmission-tiers-habilidades-goku.md`,
`devmission-rework-v24f.md`. Para héroes de D.O.N con la biblioteca Missile, ver
[importar-heroes-don.md](importar-heroes-don.md) y la skill `crear-misiles-warcraft3-127b`.

## Reglas de Leon

- Toda técnica la ejecuta una copia o pieza invulnerable; el héroe sigue libre para moverse y disparar (18/11).
- Las técnicas de un solo blanco pasan a área (v21n, helper `Fz_Area`).
- Tiers T1-T7 como las armas: el daño escala por tier, no por nivel de habilidad.
- Sin maná; recargas Q 20, W 30, E 30, R 90 s (luego ×0,75 y R ×0,6 en Rush, v25k).

## 1. Habilidad puente

El héroe tiene una habilidad de objeto propia por técnica (`objetos_v22o.py`) que sólo sirve para pedir objetivo y
recarga: tecla, icono, texto, rango de lanzamiento y área de previsualización; sin efecto propio. Tipo base sin
animaciones forzadas (cast de punto o sin objetivo según la técnica). El efecto lo pone el script:

```jass
call RegisterSpellEffectEvent('ATb1', function Cop_Embestida)
```

Las habilidades puente se numeran en `Tec_Puente[x]` (Tauren 63-69, Cairne 70-77).

## 2. Datos de cada técnica (`Tec_Init`)

| Campo | Uso |
|---|---|
| `Tec_Puente[x]` | rawcode de la habilidad puente |
| `Tec_Real[x]` | habilidad nativa si la hay (0 si todo es script) |
| `Tec_Max[x]` | tier máximo (6 o 7; 0 = retirada) |
| `Tec_T6[x]` | daño de referencia en T6 |
| `Tec_Base[x]` | daño base que usa la función (el factor lo convierte en T6) |
| `Tec_Tecla[x]`, `Tec_Ini[x]` | tecla y si se tiene al empezar |
| `Cua_Nom/Des/Tex` | nombre, descripción e icono del cuadro de la carta |

Ejemplo Tauren: Bombardeo 63 R (T6 5800, base 5040), Embestida 65 Q (2900, 800), Tótem 67 W (2000, 450),
Roca 68 E (2000, 886). Cairne: 70, 72, 73, 74 y pasivas Marca 71 y Guardianes 76 (1500).

## 3. Factor de tier y de área

```
Cop_Fac  = Tec_T6[x] / Tec_Base[x] * Tec_Curva[tier] * Rush_Fac(p, x)
Cop_AFac = 1 + Rush_TArea[p*200 + x]
```

`Tec_Curva`: T1 0,25, T2 0,35, T3 0,45, T4 0,6, T5 0,8, T6 1, T7 1,25. Lo calcula `Tec_FacAb(p, abil)` al lanzar.
El daño escrito en la función es `Tec_Base`; nunca multiplicar a mano por tier.

## 4. Inicio de un lanzamiento: `Cop_Inicio`

Devuelve el jugador o -1. Rechaza si el RapidPair está `down`, el héroe ha muerto o no quedan piezas
(`Cop_N >= 190`). Deja listos `Cop_HX/HY` (héroe), `Cop_PX/PY` (punto, recortado con `Cop_Punto`), `Cop_LA`
(ángulo), `Cop_LD` (distancia) y `Cop_Fac/Cop_AFac`. Patrón de una técnica:

```jass
function Cop_Embestida takes nothing returns nothing
    local integer p = Cop_Inicio()
    local integer k
    if p < 0 then
        return
    endif
    set k = Cop_Nuevo(p, 1)              // tipo 1: lo mueve Cop_T1 en cada tick
    call Cop_Unidad(k, 'hCp0', Cop_HX, Cop_HY, Cop_LA)
    // parámetros de la pieza (velocidad, pasos, radio, daño base...) en los arrays Cop_*[k]
endfunction
```

## 5. Piezas y tick

- `Cop_Nuevo(p, t)`: reserva una pieza (máx. 200) y guarda `Cop_Mul = Cop_Fac`, `Cop_AMul = Cop_AFac`: el tier del
  momento del lanzamiento, no el del impacto.
- `Cop_Unidad`: copia visible del héroe (color 140,210,255,150, sin pathing, invulnerable).
- `Cop_Proyectil`: dummy `dumi` con un efecto en el origen.
- `Cop_Gesto`: copia que sólo hace una animación (tipo 8). Fase 99: se desvanece y se quita.
- `Cop_Vuelo`: arco de (SX,SY) a (TX,TY) en NT pasos con altura H. `Cop_Lanzar`: proyectil al punto.
- `Cop_Avanzar`: mueve un paso; devuelve false fuera de `Cop_Dentro` o en suelo sin paso.
- `Cop_Tick` cada 0,03 s (`Cop_Arrancar`) reparte por tipo a `Cop_T1..Cop_T17`. Un tipo nuevo = una función
  `Cop_TN` y su `elseif` (vigilar el tope de ~90 elseif por función).
- `Cop_Quitar` compacta los arrays: **todo array nuevo por pieza se mueve también allí** (v22o: `Cop_Mul` no se
  movía y otra pieza heredaba el tier). En la -prueba registra `hab … golpes … dano`.

## 6. Daño y efectos

- `Cop_Area(p, g, a, x, y, r, dano)`: daño en círculo (o segmento con `Cop_oSeg`) escalado por `Cop_Mul` y radio
  por `Cop_AMul`; la fuente es `Cop_Fuente(p)` (dummy `dumi` del jugador) para que cuenten muertes y rachas.
- Estados: `Cop_Empujar`, `Cop_Aturdir`, `Cop_Frenar`, `Cop_Rayo`.
- Un mismo enemigo, una vez por golpe: usar el grupo `g` de la pieza si la técnica atraviesa.

Ejemplos para copiar: `Cop_Embestida` (carga en línea), `Cop_Totem` (pieza fija que pulsa), `Cop_RocaHacer`/`Cop_Roca`
(proyectil en arco), `Cop_Bombardeo` (tipo 6, ritmo y vuelo por tier), `Cop_Estampida` (tipo 17, circular).

## 7. Área jugable

`Cop_Dentro` usa el área jugable del script. Si la arena queda fuera (v23d/v23f), Q/E/R se cortan sin error. Al añadir
un terreno, ver [importar-terreno.md](importar-terreno.md) sección 5.

## 8. Calibrar y comprobar

1. `hacer-vNN.sh`: pJASS, reextracción por hash del j y del w3a, `mpq verify`.
2. La -prueba registra por golpe `enemigo HAB fac F max M golpes G enemigos E base B`. Comprobar que `fac` sigue la
   curva del tier, que `golpes` no se repite sobre el mismo enemigo y que el daño total queda cerca de `Tec_T6` en T6.
3. Informar **Validated** y aparte lo que Leon debe jugar: alcance, recorrido en desniveles, recarga y aspecto.
   Las técnicas no tocan `GetLocalPlayer`: basta prueba de un jugador.

## Cuándo usar Missile en lugar de Cop

Cop sirve para técnicas propias de Dev Mission con pocas piezas a la vez. Los héroes traídos de D.O.N conservan sus
técnicas con la biblioteca Missile del mapa (fidelidad al original); las de Impale/Shockwave lanzadas desde una copia
pasan a ANrf. Ver [importar-heroes-don.md](importar-heroes-don.md).
