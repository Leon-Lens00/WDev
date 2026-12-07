/* 05/12/2026: actmix.mix, diagnóstico de ACTIVIDAD para Warcraft III 1.27b (Leon: bajadas de fps con el hilo principal
 * al 75-80 % y la GPU al 30 %). Variante de memmix.c: en vez de memoria viva cuenta cuántas veces cada parte del motor
 * (archivo .cpp y línea, o clase RTTI) pide/cambia/libera memoria a Storm (SMemAlloc 401, SMemReAlloc 405,
 * SMemFree 403) por intervalo de 2 s. Es una medida indirecta del trabajo: lo que gasta CPU sin pedir memoria
 * (bucle del script, dibujo) no sale.
 * Cada 2 s añade a C:\WarcraftIII\actmix.csv: unix_ms;pedidas;bytes;liberadas;archivo;línea, primero la fila TOTAL y
 * luego los 40 lugares con más llamadas (pedidas + liberadas) de ese intervalo. unix_ms permite alinearlo con la traza
 * por cuadro (cuadros.txt de la carpeta rastreo). Sin tabla de bloques: más ligero que memmix. Sólo para pruebas.
 * Sin CRT; compilar con compilar-actmix.sh (clang + lld-link, x86). */
typedef void *HANDLE;
typedef void *HMODULE;
typedef unsigned long DWORD;
typedef struct { DWORD lo, hi; } FT;
#define API __declspec(dllimport) __stdcall
API HMODULE GetModuleHandleA(const char *);
API void *GetProcAddress(HMODULE, const char *);
API int VirtualProtect(void *, unsigned long, DWORD, DWORD *);
API void *VirtualAlloc(void *, unsigned long, DWORD, DWORD);
API HANDLE CreateThread(void *, unsigned long, DWORD(__stdcall *)(void *), void *, DWORD, DWORD *);
API void Sleep(DWORD);
API HANDLE CreateFileA(const char *, DWORD, DWORD, void *, DWORD, DWORD, HANDLE);
API int WriteFile(HANDLE, const void *, DWORD, DWORD *, void *);
API int CloseHandle(HANDLE);
API void GetSystemTimeAsFileTime(FT *);
API int GetModuleHandleExA(DWORD, const char *, HMODULE *);

typedef void *(__stdcall *AllocF)(unsigned, const char *, int, int);
typedef int(__stdcall *FreeF)(void *, const char *, int, int);
typedef void *(__stdcall *ReF)(void *, unsigned, const char *, int, int);
static AllocF o_alloc;
static FreeF o_free;
static ReF o_re;

#define NSITIOS 16384
typedef struct { const char *f; int l; unsigned pid, byt, lib; unsigned pid0, byt0, lib0; int usado; } Sitio;
static Sitio *sit;
static volatile long cerrojo;
static unsigned perdidos;

static void lock(void) { while (__sync_lock_test_and_set(&cerrojo, 1)) while (cerrojo) __builtin_ia32_pause(); }
static void unlock(void) { __sync_lock_release(&cerrojo); }

static Sitio *sitio(const char *f, int l)
{
    unsigned h = ((unsigned)(unsigned long)f * 2654435761u) ^ ((unsigned)l * 40503u);
    for (unsigned k = 0; k < NSITIOS; k++) {
        unsigned i = (h + k) & (NSITIOS - 1);
        if (!sit[i].usado) { sit[i].usado = 1; sit[i].f = f; sit[i].l = l; return &sit[i]; }
        if (sit[i].f == f && sit[i].l == l) return &sit[i];
    }
    perdidos++;
    return 0;
}

static void *__stdcall n_alloc(unsigned t, const char *f, int l, int v)
{
    lock(); Sitio *s = sitio(f, l); if (s) { s->pid++; s->byt += t; } unlock();
    return o_alloc(t, f, l, v);
}
static int __stdcall n_free(void *p, const char *f, int l, int v)
{
    if (p) { lock(); Sitio *s = sitio(f, l); if (s) s->lib++; unlock(); }
    return o_free(p, f, l, v);
}
static void *__stdcall n_re(void *p, unsigned t, const char *f, int l, int v)
{
    lock(); Sitio *s = sitio(f, l); if (s) { s->pid++; s->byt += t; } unlock();
    return o_re(p, t, f, l, v);
}

static char buf[16384];
static int nb;
static void pon(const char *s) { while (*s && nb < (int)sizeof buf - 1) buf[nb++] = *s++; }
static void num64(unsigned long long v)
{
    char t[24]; int n = 0;
    do t[n++] = (char)('0' + v % 10); while ((v /= 10) && n < 23);
    while (n) { char c[2] = { t[--n], 0 }; pon(c); }
}
static void num(unsigned v) { num64(v); }
static void nombre(const char *f)
{
    if (!f) { pon("(sin archivo)"); return; }
    const char *b = f;
    for (const char *q = f; *q && q - f < 260; q++) if (*q == '\\' || *q == '/') b = q + 1;
    for (int k = 0; b[k] && k < 80; k++) { char c[2] = { b[k] == ';' ? ',' : b[k], 0 }; pon(c); }
}
static unsigned long long unix_ms(void)
{
    FT ft; GetSystemTimeAsFileTime(&ft);
    unsigned long long t = ((unsigned long long)ft.hi << 32) | ft.lo;
    return t / 10000ull - 11644473600000ull;
}
#define TOP 40
static DWORD __stdcall volcado(void *x)
{
    (void)x;
    static unsigned orden[TOP], dp[NSITIOS], db[NSITIOS], dl[NSITIOS];
    for (;;) {
        Sleep(2000);
        nb = 0;
        unsigned tp = 0, tb = 0, tl = 0;
        int n = 0;
        lock();
        for (unsigned i = 0; i < NSITIOS; i++) {
            Sitio *s = &sit[i];
            if (!s->usado) { dp[i] = 0; continue; }
            dp[i] = s->pid - s->pid0; db[i] = s->byt - s->byt0; dl[i] = s->lib - s->lib0;
            s->pid0 = s->pid; s->byt0 = s->byt; s->lib0 = s->lib;
        }
        unlock();
        for (unsigned i = 0; i < NSITIOS; i++) {
            if (!sit[i].usado) continue;
            unsigned c = dp[i] + dl[i];
            if (!c) continue;
            tp += dp[i]; tb += db[i]; tl += dl[i];
            int k;
            if (n < TOP) k = n++;
            else if (dp[orden[TOP - 1]] + dl[orden[TOP - 1]] < c) k = TOP - 1;
            else continue;
            orden[k] = i;
            while (k > 0 && dp[orden[k - 1]] + dl[orden[k - 1]] < dp[orden[k]] + dl[orden[k]]) { unsigned z = orden[k]; orden[k] = orden[k - 1]; orden[k - 1] = z; k--; }
        }
        unsigned long long t = unix_ms();
        num64(t); pon(";"); num(tp); pon(";"); num(tb); pon(";"); num(tl); pon(";TOTAL;"); num(perdidos); pon("\r\n");
        for (int k = 0; k < n; k++) {
            unsigned i = orden[k];
            num64(t); pon(";"); num(dp[i]); pon(";"); num(db[i]); pon(";"); num(dl[i]); pon(";"); nombre(sit[i].f); pon(";"); num(sit[i].l); pon("\r\n");
        }
        HANDLE h = CreateFileA("C:\\WarcraftIII\\actmix.csv", 4 /* FILE_APPEND_DATA */, 1, 0, 4 /* OPEN_ALWAYS */, 0x80, 0);
        if (h != (HANDLE)-1) { DWORD w; WriteFile(h, buf, nb, &w, 0); CloseHandle(h); }
    }
    return 0;
}

static int cambia_iat(HMODULE m, void *viejo, void *nuevo)
{
    unsigned char *b = (unsigned char *)m;
    unsigned pe = *(unsigned *)(b + 0x3C);
    unsigned imp = *(unsigned *)(b + pe + 0x80);
    int n = 0;
    for (unsigned *d = (unsigned *)(b + imp); d[3]; d += 5) {
        void **t = (void **)(b + d[4]);
        for (; *t; t++)
            if (*t == viejo) {
                DWORD v;
                if (VirtualProtect(t, 4, 0x04, &v)) { *t = nuevo; VirtualProtect(t, 4, v, &v); n++; }
            }
    }
    return n;
}

int __stdcall _DllMainCRTStartup(void *h, unsigned long razon, void *res)
{
    (void)h; (void)res;
    if (razon != 1) return 1;
    HMODULE g = GetModuleHandleA("game.dll"), st = GetModuleHandleA("Storm.dll");
    if (!g || !st) return 1;
    o_alloc = (AllocF)GetProcAddress(st, (const char *)401);
    o_free = (FreeF)GetProcAddress(st, (const char *)403);
    o_re = (ReF)GetProcAddress(st, (const char *)405);
    if (!o_alloc || !o_free || !o_re) return 1;
    sit = (Sitio *)VirtualAlloc(0, sizeof(Sitio) * NSITIOS, 0x3000, 0x04);
    if (!sit) return 1;
    HMODULE yo;
    if (!GetModuleHandleExA(0x1 | 0x4, (const char *)&n_alloc, &yo)) return 1;
    cambia_iat(g, (void *)o_free, (void *)n_free);
    cambia_iat(g, (void *)o_re, (void *)n_re);
    cambia_iat(g, (void *)o_alloc, (void *)n_alloc);
    CreateThread(0, 0, volcado, 0, 0, 0);
    return 1;
}
