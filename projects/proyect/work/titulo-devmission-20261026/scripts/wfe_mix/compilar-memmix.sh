#!/bin/bash
# Compila memmix.mix (DLL x86 sin CRT) con clang, llvm-dlltool y lld-link.
cd "$(dirname "$0")" || exit 1
printf 'LIBRARY kernel32.dll\nEXPORTS\n' > k32.def
for f in GetModuleHandleA@4 GetProcAddress@8 VirtualProtect@16 VirtualAlloc@16 CreateThread@24 Sleep@4 CreateFileA@28 \
         WriteFile@20 CloseHandle@4 GetTickCount@0 GetModuleHandleExA@12; do echo "  $f" >> k32.def; done
llvm-dlltool -m i386 -k -d k32.def -l k32.lib || exit 1
clang --target=i686-pc-windows-msvc -O2 -fno-stack-protector -fno-builtin -Wall -Wextra -c memmix.c -o memmix.obj || exit 1
lld-link /dll /machine:x86 /nodefaultlib /entry:_DllMainCRTStartup@12 /subsystem:windows /safeseh:no \
  memmix.obj k32.lib /out:memmix.mix || exit 1
rm -f k32.def k32.lib k32.exp memmix.obj memmix.lib
sha256sum memmix.mix
