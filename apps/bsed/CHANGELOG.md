# Changelog

## Unreleased

- UTF-8 locales: `.`, bracket classes, `\w`, `\s`, the `I` flag, `\U`/`\L`/`\u`/`\l` and `y` work on
  characters. ASCII text keeps the byte engines and every fast plan.
- Started under the name `sed`, the program behaves like GNU `sed` 4.10 in every language (`gnu/`), with no other `sed` needed.
- `q` leaves the unread rest of a seekable standard input to the next program, `sed -n 1p` reads a pipe
  to its end, a closed output pipe ends the program with `SIGPIPE`, and reading a directory exits 4.
- Added whole-buffer fast plan `E3 AddressedSingleSubst` (regex-addressed `/re/s/.../` or
  `/re/!s/.../` with `g` or nth flags), bringing the total to eight fast plans (keeping the
  `0.1.0` section below as historical context).

## 0.1.0 — 2026-12-10

- First public release: a drop-in POSIX and GNU `sed` with the full command set, line addresses
  and ranges, the hold space, branches and labels, and `-i[SUFFIX]` in-place editing.
- Seven whole-buffer fast plans run ahead of the instruction VM: chained literal substitutions,
  one `y` transliteration, line filters, line slices, one global `s///g`, substitution pipelines
  and pair joins.
- `-e`/`-f` join every script source in command-line order, `-z` separates lines with NUL, and
  `-s` treats each file as its own stream.
