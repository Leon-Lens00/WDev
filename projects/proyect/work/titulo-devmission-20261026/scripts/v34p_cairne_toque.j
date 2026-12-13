// v34p: efecto extra de los poderes de Cairne (w 24-47 = 24 + poder × 2, +1 cargado) sobre la unidad u tocada en (x, y).
function Pod_ToqueC takes integer p, integer w, real a, real x, real y, unit u returns nothing
    local real b
    if w == 24 or w == 26 then
        call Cop_Frenar(u, 2.)
    elseif w == 25 then
        call Cop_Frenar(u, 1.)
        call Cop_Empujar(u, Atan2(GetUnitY(u) - y, GetUnitX(u) - x), 40.)
    elseif w == 27 then
        call Cop_Aturdir(u, 1.)
    elseif w == 28 then
        call Cop_Aturdir(u, 0.5)
    elseif w == 29 then
        call Cop_Empujar(u, a, 70.)
        call Cop_Aturdir(u, 0.4)
    elseif w == 30 then
        call Cop_Aturdir(u, 0.6)
    elseif w == 31 then
        call Cop_Empujar(u, Atan2(GetUnitY(u) - y, GetUnitX(u) - x), 160.)
        call Cop_Aturdir(u, 0.6)
    elseif w == 34 then
        call Cop_Aturdir(u, 1.2)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\FrostArmor\\FrostArmorTarget.mdl", u, "chest"))
    elseif w == 35 or w == 38 then
        set b = a + bj_PI / 2.
        if Cos(a) * (GetUnitY(u) - y) - Sin(a) * (GetUnitX(u) - x) < 0. then
            set b = a - bj_PI / 2.
        endif
        if w == 35 then
            call Cop_Empujar(u, b, 150.)
            call Cop_Aturdir(u, 1.5)
            call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Undead\\FrostArmor\\FrostArmorTarget.mdl", u, "chest"))
        else
            call Cop_Empujar(u, b, 160.)
            call Cop_Aturdir(u, 0.8)
        endif
    elseif w == 36 then
        call Cop_Empujar(u, a, 80.)
    elseif w == 37 then
        call Cop_Empujar(u, Atan2(GetUnitY(u) - y, GetUnitX(u) - x), 90.)
        call Cop_Aturdir(u, 0.3)
    elseif w == 39 then
        call Cop_Aturdir(u, 1.5)
        call Cop_Elevar(u, 120.)
    elseif w == 40 or w == 47 then
        call Cop_Aturdir(u, 0.3)
    elseif w == 41 then
        call Cop_Aturdir(u, Pod_tAtu)
        call DestroyEffect(AddSpecialEffectTarget("Abilities\\Spells\\Orc\\Ensnare\\ensnareTarget.mdl", u, "origin"))
    elseif w == 42 then
        call Cop_Aturdir(u, 0.5)
    elseif w == 43 then
        call Cop_Frenar(u, 1.)
    elseif w == 44 then
        call Cop_Frenar(u, 1.5)
    elseif w == 46 then
        call Cop_Aturdir(u, 0.6)
    endif
endfunction

