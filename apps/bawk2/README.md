# bawk2

POSIX `awk` interpreter written in pure Blood with typed register bytecode, explicit string-pool ownership, and `pkg/regex`-backed POSIX ERE matching.

## Build and run

```sh
blood build bawk2.main -o target/bawk
./target/bawk [-F fs] [-v var=value] [-f progfile | -e prog | 'prog'] [--posix] [-safe] [--version] [file ...]
```

## gawk extensions

Supported outside `--posix`:

- Functions: `strtonum`, `strftime`, `systime`, `mktime`, `gensub`, `patsplit`, `asort`, `asorti`, `and`/`or`/`xor`/`lshift`/`rshift`/`compl`, `typeof`, `isarray`, `mkbool`, `match` with an array (also `arr[n, "start"]` and `arr[n, "length"]`), `split` with a fourth argument.
- Language: `switch`, calls by name (`@f(x)`, at most 6 arguments), typed regexes (`@/re/`), parameters that take values and arrays, hex and octal numbers, `\s \S \w \W \y \B \< \>` in patterns, `%'d` and `%2$s` in `printf`.
- Variables: `RT`, `ARGIND`, and `PROCINFO["sorted_in"]`, also with a compare function of your own.

A field past `NF` is the empty string, as in gawk.

An error rather than a silent difference: `IGNORECASE`, `FPAT`, `FIELDWIDTHS`, `ERRNO`, `BEGINFILE`, `ENDFILE`, `SYMTAB`, `FUNCTAB`, the rest of `PROCINFO`, two-way pipes (`|&`), arrays of arrays, `@include`, `@load` and `@namespace`.

Known differences: `typeof` calls a variable that was read but never set `untyped`, gawk `unassigned`. An array that was only looked in stays `untyped`. Entries that tie when sorting can come in another order. `%'d` puts no separator right after the sign of a negative number, where gawk does. Of the older charsets only those with one byte per character are read as characters.

## Tests

```sh
blood check apps/bawk2/
blood test apps/bawk2/
```