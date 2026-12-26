# bawk2

POSIX `awk` interpreter written in pure Blood with typed register bytecode, explicit string-pool ownership, and `pkg/regex`-backed POSIX ERE matching.

## Build and run

```sh
blood build bawk2.main -o target/bawk
./target/bawk [-F fs] [-v var=value] [-f progfile | -e prog | 'prog'] [--posix] [-safe] [--version] [file ...]
```

## gawk extensions

Supported outside `--posix`: `strtonum`, `strftime` (numeric and English codes, not `%c`, `%x`, `%Z`), `gensub`, `and`/`or`/`xor`/`lshift`/`rshift`/`compl`, `match(s, re, arr)` (groups only, no `arr[n, "start"]`), hex and octal numbers, and `\s \S \w \W \y \B \< \>` in patterns. A field past `NF` is the empty string, as in gawk.

An error rather than a silent difference: `IGNORECASE`, `FPAT`, `FIELDWIDTHS`, `PROCINFO`, `RT`, `ERRNO`, `BEGINFILE`, `ENDFILE` and `printf "%'d"`. Arrays of arrays, `asort`, `asorti`, `systime` and `switch` are errors too.

## Tests

```sh
blood check apps/bawk2/
blood test apps/bawk2/
```