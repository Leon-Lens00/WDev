/* 30/11/2026: memmix.mix, diagnóstico de memoria para Warcraft III 1.27b (Leon: "un .mix que nos ayude con la memoria o
 * ver algo que este llenandola").
 * game.dll pide memoria a Storm.dll con SMemAlloc(tamaño, archivo, línea, 0) (ordinal 401), la libera con
 * SMemFree(ptr, archivo, línea, 0) (403) y la cambia con SMemReAlloc(ptr, tamaño, archivo, línea, 0) (405); "archivo"
 * es el nombre del .cpp del motor. Este .mix sustituye esas tres entradas en la tabla de importación de game.dll por
 * envoltorios que llevan la cuenta de memoria viva por (archivo, línea) y cada 20 s añaden a
 * C:\WarcraftIII\memmix.csv las 60 mayores: segundos;bytes_vivos;bloques;archivo;línea.
 * No cuenta lo pedido antes de cargarse el .mix (al iniciar el sonido), ni la memoria de DXVK/Wine/Miles, ni la que
 * Storm o el juego piden por otras vías. Su tabla reserva ~48 MB de direcciones (VirtualAlloc). Sólo para pruebas.
 * Sin CRT; compilar con compilar-memmix.sh (clang + lld-link, x86). */
typedef void *HANDLE;
typedef void *HMODULE;
typedef unsigned long DWORD;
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
API DWORD GetTickCount(void);
API int GetModuleHandleExA(DWORD, const char *, HMODULE *);

typedef void *(__stdcall *AllocF)(unsigned, const char *, int, int);
typedef int(__stdcall *FreeF)(void *, const char *, int, int);
typedef void *(__stdcall *ReF)(void *, unsigned, const char *, int, int);
static AllocF o_alloc;
static FreeF o_free;
static ReF o_re;

/* Lugares (archivo, línea). */
#define NSITIOS 16384
typedef struct { const char *f; int l; unsigned bytes; unsigned bloques; int usado; } Sitio;
static Sitio *sit;
/* Bloques vivos: ptr -> (tamaño, lugar); direccionamiento abierto lineal con borrado por desplazamiento. */
#define NBLOQ (1u << 22)
typedef struct { void *p; unsigned tam; unsigned s; } Bloque;
static Bloque *blq;
static volatile long cerrojo;
static unsigned perdidos;   /* tabla llena o lugares agotados */

static void lock(void) { while (__sync_lock_test_and_set(&cerrojo, 1)) while (cerrojo) __builtin_ia32_pause(); }
static void unlock(void) { __sync_lock_release(&cerrojo); }

static unsigned sitio(const char *f, int l)
{
    unsigned h = ((unsigned)(unsigned long)f * 2654435761u) ^ ((unsigned)l * 40503u);
    for (unsigned k = 0; k < NSITIOS; k++) {
        unsigned i = (h + k) & (NSITIOS - 1);
        if (!sit[i].usado) { sit[i].usado = 1; sit[i].f = f; sit[i].l = l; return i; }
        if (sit[i].f == f && sit[i].l == l) return i;
    }
    return 0xFFFFFFFF;
}
static unsigned hp(void *p) { return ((unsigned)(unsigned long)p >> 3) * 2654435761u & (NBLOQ - 1); }
static void anota(void *p, unsigned tam, const char *f, int l)
{
    if (!p) return;
    unsigned s = sitio(f, l);
    if (s == 0xFFFFFFFF) { perdidos++; return; }
    unsigned i = hp(p);
    for (unsigned k = 0; k < NBLOQ; k++, i = (i + 1) & (NBLOQ - 1))
        if (!blq[i].p) { blq[i].p = p; blq[i].tam = tam; blq[i].s = s; sit[s].bytes += tam; sit[s].bloques++; return; }
    perdidos++;
}
static void quita(void *p)
{
    if (!p) return;
    unsigned i = hp(p);
    while (blq[i].p && blq[i].p != p) i = (i + 1) & (NBLOQ - 1);
    if (!blq[i].p) return;  /* pedido antes de cargarse el .mix o por otra vía */
    sit[blq[i].s].bytes -= blq[i].tam; sit[blq[i].s].bloques--;
    blq[i].p = 0;
    unsigned j = i;
    for (;;) {  /* desplazamiento hacia atrás para no dejar huecos en la cadena */
        j = (j + 1) & (NBLOQ - 1);
        if (!blq[j].p) break;
        unsigned d = hp(blq[j].p);
        if ((j > i && (d <= i || d > j)) || (j < i && (d <= i && d > j))) { blq[i] = blq[j]; blq[j].p = 0; i = j; }
    }
}

static void *__stdcall n_alloc(unsigned t, const char *f, int l, int v)
{
    void *p = o_alloc(t, f, l, v);
    lock(); anota(p, t, f, l); unlock();
    return p;
}
static int __stdcall n_free(void *p, const char *f, int l, int v)
{
    lock(); quita(p); unlock();
    return o_free(p, f, l, v);
}
static void *__stdcall n_re(void *p, unsigned t, const char *f, int l, int v)
{
    void *q = o_re(p, t, f, l, v);
    if (q || !t) { lock(); quita(p); anota(q, t, f, l); unlock(); }
    return q;
}

/* Salida. */
static char buf[16384];
static int nb;
static void pon(const char *s) { while (*s && nb < (int)sizeof buf - 1) buf[nb++] = *s++; }
static void num(unsigned v)
{
    char t[24]; int n = 0;
    do t[n++] = (char)('0' + v % 10); while ((v /= 10) && n < 23);
    while (n) { char c[2] = { t[--n], 0 }; pon(c); }
}
static void nombre(const char *f)
{
    if (!f) { pon("(sin archivo)"); return; }
    const char *b = f;
    for (const char *q = f; *q && q - f < 260; q++) if (*q == '\\' || *q == '/') b = q + 1;
    for (int k = 0; b[k] && k < 80; k++) { char c[2] = { b[k] == ';' ? ',' : b[k], 0 }; pon(c); }
}
static DWORD __stdcall volcado(void *x)
{
    (void)x;
    DWORD t0 = GetTickCount();
    static unsigned orden[60];
    for (;;) {
        Sleep(20000);
        nb = 0;
        unsigned total = 0, bloques = 0;
        lock();
        int n = 0;
        for (unsigned i = 0; i < NSITIOS; i++) {
            if (!sit[i].usado || !sit[i].bytes) continue;
            total += sit[i].bytes; bloques += sit[i].bloques;
            int k;
            if (n < 60) k = n++;
            else if (sit[orden[59]].bytes < sit[i].bytes) k = 59;
            else continue;
            orden[k] = i;
            while (k > 0 && sit[orden[k - 1]].bytes < sit[orden[k]].bytes) { unsigned c = orden[k]; orden[k] = orden[k - 1]; orden[k - 1] = c; k--; }
        }
        unsigned s = (GetTickCount() - t0) / 1000;
        num(s); pon(";"); num(total); pon(";"); num(bloques); pon(";TOTAL;"); num(perdidos); pon("\r\n");
        for (int k = 0; k < n; k++) {
            Sitio *z = &sit[orden[k]];
            num(s); pon(";"); num(z->bytes); pon(";"); num(z->bloques); pon(";"); nombre(z->f); pon(";"); num(z->l); pon("\r\n");
        }
        unlock();
        HANDLE h = CreateFileA("C:\\WarcraftIII\\memmix.csv", 4 /* FILE_APPEND_DATA */, 1, 0, 4 /* OPEN_ALWAYS */, 0x80, 0);
        if (h != (HANDLE)-1) { DWORD w; WriteFile(h, buf, nb, &w, 0); CloseHandle(h); }
    }
    return 0;
}

static int cambia_iat(HMODULE m, void *viejo, void *nuevo)
{
    unsigned char *b = (unsigned char *)m;
    unsigned pe = *(unsigned *)(b + 0x3C);
    unsigned imp = *(unsigned *)(b + pe + 0x80);   /* directorio de importación (PE32) */
    int n = 0;
    for (unsigned *d = (unsigned *)(b + imp); d[3]; d += 5) {
        void **t = (void **)(b + d[4]);              /* FirstThunk (IAT) */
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
    blq = (Bloque *)VirtualAlloc(0, sizeof(Bloque) * NBLOQ, 0x3000, 0x04);
    if (!sit || !blq) return 1;
    /* Fijar el .mix en memoria: si el sonido lo descargara, los desvíos apuntarían a código liberado. */
    HMODULE yo;
    if (!GetModuleHandleExA(0x1 | 0x4 /* PIN | FROM_ADDRESS */, (const char *)&n_alloc, &yo)) return 1;
    /* El orden importa: liberar primero, luego cambiar y pedir, para no contar a medias. */
    cambia_iat(g, (void *)o_free, (void *)n_free);
    cambia_iat(g, (void *)o_re, (void *)n_re);
    cambia_iat(g, (void *)o_alloc, (void *)n_alloc);
    CreateThread(0, 0, volcado, 0, 0, 0);
    return 1;
}
