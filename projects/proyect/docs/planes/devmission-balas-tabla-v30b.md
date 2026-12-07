# Dev Mission v30b: tabla de choques de las balas para todas las armas

Base: v30a (803eb669…, prueba 7ccc8653…). Fuentes en `work/titulo-devmission-20261026/scripts/`: `v30b.py`,
`hacer-v30b.sh` (registro en `hacer-v30b.log`), `entrar-v30b.sh` y `entrar-v30b-prueba.sh`. Antecedentes: las pruebas
de balas de `devmission-misiles-mana-v30a.md`.

## Pedido (02/12/2026)

Leon pidió:
- que la tabla cubra las armas que faltaban;
- un mensaje cada 5 s, de 3 s de duración, con cuántos datos hay en las dos tablas;
- confirmar si el vaciado entre mapas ya existía;
- si hay algo más que corregir.

Preguntó también si convenía casillas de 32. Se decidió no hacerlo: ver más abajo. Si la memoria diera problemas, la
alternativa acordada es pasar a sin tabla.

## Cambios

- **Clases de radio.** El radio se redondea hacia arriba a una de 13 clases: 6, 10, 15, 16,2, 18, 24, 30, 40, 50, 64, 80,
  100 y 128. Con más de 128, la bala se calcula sin tabla.
  - Antes sólo 6, 16,2, 18 y 30 usaban la rejilla. El francotirador (15), la escopeta (50) y cualquier radio con
    Calibre grueso calculaban cada vez.
  - Cada clase usa 2 bits de la casilla. Se quita la época (`Bala_Epoca`), que nunca cambiaba.
  - Con Calibre grueso, la casilla se calcula con un radio hasta un 20-30 % mayor (por ejemplo 19,8 → 24): la bala se
    para unas pocas unidades antes del borde.
- **Vaciado al montar cada escenario.** Antes `Bala_SueloVaciar` sólo vaciaba la tabla de suelo. Ahora vacía también:
  - la rejilla, por columnas usadas;
  - los tipos de árbol por handle (fila -1), que podían quedar obsoletos si el juego reutiliza un número de handle.
- **Tope.** Si suelo más rejilla pasan de 150.000 casillas, se vacían las dos.
- **Sólo en la de prueba:** cada 5 s, un mensaje local de 3 s ("Tabla de balas: suelo N rejilla M árboles K") que
  también va al registro `lat/v30b-1.txt`.

## Casillas de 32 (no aplicado)

- Gana: unas 4 veces menos casillas en la rejilla.
- Pierde: la decisión vale para un cuadro de 32, así que el error en los bordes llega a unos 23. Es más que el radio de
  la bala (18): las balas se pararían antes de las paredes o cruzarían esquinas finas.
- Con el vaciado y el tope, el tamaño ya queda acotado por escenario.

## Estado

**Validated:**
- pJASS correcto en las dos;
- dos pasadas iguales;
- reextracción correcta;
- sólo cambian j y wts;
- 1663 legibles.

| Mapa | SHA-256 |
|---|---|
| v30b | `645e0c870e3ddbb44141728831c417ab94df9b52ee27b8a44072e338ba75a4fd` |
| v30b-prueba | `eb3c43896e22afb4cb307a5f1aa322e0720e2da0d661eac3e5d842ff7d69a1b0` |

**Sin jugar:**
- las cifras del mensaje en partida real;
- el vaciado al pasar de mapa;
- el choque del francotirador y la escopeta.

## v30b-motor: variante jugable sin tabla

Leon: "dos mapa jugables, con tabla, la de ahora, y con la tabla desactivada pero aplicando setunitposition a solo los
misiles con las collision activada, esto sin alterar los otros misiles de poderes".

**Alcance.** Sólo cambia RapidBolt. Únicamente lo usan las armas: `Arm_Tiro` es el único que llama a `shootFamily`, y las
técnicas no pasan por `Bala_Libre` ni por `Bala_Barrer`.

**Cambios:**
- `Bala_Libre` siempre devuelve libre: sin tabla, ni en vuelo ni en la boca del arma.
- Las balas sin área (subfusil, rifle, francotirador, escopeta) llevan pathing y se mueven con `SetUnitPosition`.
  - Si el motor deja la bala a más de 2 del punto pedido, es pared.
  - Al retirar la bala se le vuelve a apagar el pathing.
- Misil y granada (con área) no cambian: no comprueban paredes en vuelo.

**Mapa:** `TerrainDev-Titulo-v30b-motor.w3x` `45573334b7d5dde037268d89b374e0e65723cbfa064f36da4ccd9056b424fc12`.
Se construye con `hacer-v30b-motor.sh` y se lanza con `entrar-v30b-motor.sh`.

**Validated:**
- pJASS correcto;
- dos pasadas iguales;
- sólo cambian j y wts;
- 1663 legibles.

**Sin jugar.**
