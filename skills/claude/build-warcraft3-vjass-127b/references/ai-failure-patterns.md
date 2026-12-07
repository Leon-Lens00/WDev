# AI-generated JASS/vJASS failure patterns

Check generated or unfamiliar code for:

| Rule | Failure |
|---|---|
| `FOREIGN-ARRAY-SYNTAX` | `real[] x`, `[1, 2]`, or foreign initializer syntax |
| `INVALID-METHOD-SIGNATURE` | Java/C#-style method signatures instead of `takes`/`returns` |
| `MIXED-JASS-VJASS` | structs supplied to a plain World Editor/JASS pipeline |
| `PATCH-NATIVE-MIX` | `Blz*`, Frame API, Lua, or later natives in a 1.27b target |
| `INVENTED-NATIVE` | plausible but absent function or BJ |
| `LIBRARY-API-MIX` | members from another version/fork |
| `WRONG-EVENT-SEMANTICS` | attack declaration confused with damage/impact, order with effect, etc. |
| `UNRESOLVED-RAWCODE` | invented or placeholder object ID treated as real |
| `GLOBAL-MUI-STATE` | overlapping instances overwrite one global state |
| `LOCAL-TAINT` | local-only data later affects synchronized state |
| `OBJECT-FIELD-KIND` | w3u field written with a kind that differs from the metadata (e.g. `usca`/`ussc` as unreal): editor and game read 0; see object-data-127b.md |
| `ELSEIF-CHAIN-CRASH` | one function with a very long `if`/`elseif` chain: pJASS accepts it, the 1.27b game crashes before the loading screen; see below |
| `UNVERIFIED-COMPILATION` | “compatible” claimed without JassHelper and pJASS evidence |

When the compiler reports many errors, find the first causal error. Check unmatched block terminators, failed textmacro expansion, missing imports, visibility, and exact library names before editing the line where later fallout appears.

Do not “repair” unknown functions by inventing similarly named wrappers. Search exact source and explain missing capability when necessary.


## Long `elseif` chains crash the 1.27b script loader

Observed 2026-11-08 in Dev Mission v16k (`Tut_Guion`, a tutorial phase dispatcher): **133** consecutive
`elseif` in one function made Warcraft III 1.27b show *"The application encountered an unexpected error"* before
the loading screen, with no `Errors/*.txt` and no replay. pJASS reported `Parse successful`. The same script with
**91** loaded (v16j), and splitting it into 88 + 44 in two functions (v16m) loaded. The exact limit was not measured.

- Keep each `if`/`elseif` chain to about 90 branches. For phase/state dispatchers, route ranges to separate
  functions (`if Tut_Fase >= 89 then call Tut_Guion2() return endif`) defined before the caller, or use a
  trigger/function table.
- pJASS, JassHelper and `wc3ctl mpq verify` do not catch it; count branches when a generated function grows.
- Diagnosis of a crash before loading with no report: the game parses the whole `war3map.j` (`config`) before the
  loading screen. Put the new j alone into the last map that loaded: if it still crashes, the script is the cause,
  not imports or objects.
