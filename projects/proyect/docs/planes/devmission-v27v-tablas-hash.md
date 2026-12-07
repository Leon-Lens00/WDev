# Dev Mission v27v: fugas de tablas hash

Base: v27u (30/11/2026). Construcción: `work/titulo-devmission-20261026/scripts/hacer-v27v.sh` (parche `v27v.py`).

## Origen

Partida v27u-jugadores-registro de 43 min (5 mapas, 1 jugador) con `memmix.mix` (`scripts/wfe_mix/memmix.c`):
memoria contada de game.dll 330 → 373 MB; entradas enteras de tablas hash (`GameHashTableIntegerReg`) 24.000 →
332.000, unas 70.000 por mapa y sin estancarse; filas (`ChildDataReg`) 3.257 → 6.775. Registro en `v27u-memmix/`.
Leon: "vamos con ello".

## Cambios (sólo war3map.j)

- `Bala_Celda` (v16r) guardaba en `Bala_Suelo` una entrada por casilla de 16 que cruza una bala y nunca se vaciaba.
  Ahora apunta las columnas usadas (`Bala_ColVista`/`Bala_ColLista`) y `Bala_SueloVaciar`, al principio de
  `Etapa_Montar`, las vacía con `FlushChildHashtable` al pasar al escenario siguiente. La fila −1 (árboles por handle)
  se conserva: está acotada por los destructibles.
- `DevFuego_Muere` quita también las claves 0 y 2 de `DevWave_HT`. La 2 sólo se lee al aparecer; la 0 la lee el núcleo
  Wave al morir, pero el valor no se usa.
- Variantes con registro: el renglón `handles` añade `casillas N` y el vaciado anota `suelo vaciado columnas C casillas N`.

## Estado

**Validated** (pJASS, dos pasadas iguales, reextracción del j, bytes-diff: sólo cambia el j, `mpq verify` 2024
legibles). Sin jugar. Por comprobar con `entrar-memmix-v27v.sh`: que `GameHashTableIntegerReg` deje de crecer de mapa en
mapa y el registro muestre el vaciado en cada cambio de escenario; que no haya tirón visible al vaciar.

Sin tocar: habilidades (`CAgentBaseAbs` +5,4 MB, parece caché por tipo) y sonidos del motor (`HSOUND` 37 → 141; el mapa
sólo tiene 33 vivos).

| Mapa | SHA-256 |
|---|---|
| v27v | 55dbefe53c8127fa2d3abf667d551cb6e0826bdce17b78e9328ab6c3db5236d1 |
| v27v-intro-original | 2077c425d60f522be6f309127df04aa1f678c60cbfb45c20be5723ef923d0c43 |
| v27v-prueba | 11ff75fb66b054467a26ba36b57ed5ca752df119b20925e3fcd8ee51b7b45760 |
| v27v-lan | 3721cb8e0473f33f6bb16799ee28a22c62a1adae3ed9be568d5151c71b220708 |
| v27v-jugadores | ade4a0932be7199af9ce80987087d6930da010283c0bf0714a50146ff16cd35c |
| v27v-jugadores-registro | 4b09f65ae14f9273b24db3604e3384bc7484843ec0f90f9d04c049a0ef9ecc4d |
