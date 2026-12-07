#!/bin/bash
# Compila WFECargador.mix (DLL x86 sin CRT) con clang, llvm-dlltool y lld-link.
cd "$(dirname "$0")" || exit 1
printf 'LIBRARY kernel32.dll\nEXPORTS\n  LoadLibraryA@4\n' > kernel32.def
llvm-dlltool -m i386 -k -d kernel32.def -l kernel32.lib || exit 1
clang --target=i686-pc-windows-msvc -O2 -fno-stack-protector -c cargador.c -o cargador.obj || exit 1
lld-link /dll /machine:x86 /nodefaultlib /entry:_DllMainCRTStartup@12 /subsystem:windows /safeseh:no \
  cargador.obj kernel32.lib /out:WFECargador.mix || exit 1
rm -f kernel32.def kernel32.lib kernel32.exp cargador.obj WFECargador.lib
sha256sum WFECargador.mix
