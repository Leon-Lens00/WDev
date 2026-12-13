// v34q: motor genérico de poderes (Ivan, Fénix, Invoker, Soldado, Lob, Yetix, Shinigami). Cada poder w (48-215) y cada
// subpoder (216+) es una fila de datos Pg_* (scripts/poderes_v34q.py). Pg_T: 1 balas, 2 arcos, 3 zona, 4 nova, 5 dash,
// 6 compañero, 7 muro, 8 bumerán, 9 órbita, 10 rebote, 11 embestida, 12 rayo, 13 cadena. Pg_Sig: subpoder que nace al
// chocar/caer/acabar. Piezas de tipo 21-31.

function PodG_Tiene takes integer w, integer f returns boolean
    return ModuloInteger(Pg_Fl[w] / f, 2) == 1
endfunction

// Efecto e de valor v sobre u (a: dirección de la pieza; (x, y): su centro).
function PodG_Ef takes integer e, real v, real a, real x, real y, unit u returns nothing
    local real b
    if e == 1 then
        call Cop_Frenar(u, v)
    elseif e == 2 then
        call Cop_Aturdir(u, v)
    elseif e == 3 then
        call Cop_Empujar(u, Atan2(GetUnitY(u) - y, GetUnitX(u) - x), v)
    elseif e == 4 then
        call Cop_Empujar(u, a, v)
    elseif e == 5 then
        call Cop_Elevar(u, v)
        call Cop_Aturdir(u, 0.8)
    elseif e == 6 then
        call Cop_Aturdir(u, v)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\FrostArmor\\FrostArmorTarget.mdl", u, "chest"))
    elseif e == 7 then
        call Cop_Aturdir(u, v)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\NightElf\\EntanglingRoots\\EntanglingRootsTarget.mdl", u, "origin"))
    elseif e == 8 then
        set b = a + bj_PI / 2.
        if Cos(a) * (GetUnitY(u) - y) - Sin(a) * (GetUnitX(u) - x) < 0. then
            set b = a - bj_PI / 2.
        endif
        call Cop_Empujar(u, b, v)
        call Cop_Aturdir(u, 0.4)
    elseif e == 9 then
        call Cop_Empujar(u, Atan2(y - GetUnitY(u), x - GetUnitX(u)), RMinBJ(v, SquareRoot((x - GetUnitX(u)) * (x - GetUnitX(u)) + (y - GetUnitY(u)) * (y - GetUnitY(u)))))
    elseif e == 10 then
        call Cop_Aturdir(u, v)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Ensnare\\ensnareTarget.mdl", u, "origin"))
    elseif e == 11 then
        call Cop_Frenar(u, v)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\Curse\\CurseTarget.mdl", u, "overhead"))
    endif
endfunction

function Pod_ToqueG takes integer p, integer w, real a, real x, real y, unit u returns nothing
    if Pg_Ef[w] != 0 then
        call PodG_Ef(Pg_Ef[w], Pg_EfV[w], a, x, y, u)
    endif
    if Pg_Ef2[w] != 0 and GetWidgetLife(u) > 0.405 then
        call PodG_Ef(Pg_Ef2[w], Pg_EfV2[w], a, x, y, u)
    endif
endfunction

