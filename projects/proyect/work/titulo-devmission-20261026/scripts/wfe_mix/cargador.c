/* 30/11/2026: cargador .mix de WFE para Warcraft III 1.27b (Leon: ver la memoria dentro del juego con WFE "usando la
 * forma que no requiere abrir su exe"). El juego (Miles, Mss32.dll) carga al iniciar el sonido los .mix de su carpeta,
 * igual que RenderEdge_Widescreen.mix. Este .mix sólo carga C:\WFE-mix\WFEDll.dll; WFEDll busca su configuración,
 * WFE.mpq y Profiles\ en su propia carpeta (GetModuleFileName), por eso no se copia a la carpeta del juego.
 * Sin CRT; compilar con compilar.sh (clang + lld-link, x86). */
typedef void *HMODULE;
__declspec(dllimport) HMODULE __stdcall LoadLibraryA(const char *nombre);

int __stdcall _DllMainCRTStartup(void *h, unsigned long razon, void *res)
{
    (void)h; (void)res;
    if (razon == 1)
        LoadLibraryA("C:\\WFE-mix\\WFEDll.dll");
    return 1;
}
