#!/usr/bin/env python3
"""Writes chars.blood: the order glibc's en_US.UTF-8 gives characters in ranges like `[a-z]`, and its
character classes. Run it again after a glibc update with a newer Unicode: python3 gen_chars.py
"""
import ctypes, functools, locale, os
locale.setlocale(locale.LC_ALL, "en_US.UTF-8")
libc = ctypes.CDLL(None)
libc.wctype.restype = ctypes.c_ulong
libc.iswctype.argtypes = [ctypes.c_uint32, ctypes.c_ulong]
CLASSES = "alpha digit alnum upper lower space blank punct graph print cntrl xdigit".split()
MARKS = set(b"/[]\\!^-")
q = lambda c: (b"\\" if c in MARKS else b"") + chr(c).encode()
within = lambda c, a, b: libc.fnmatch(b"[" + q(a) + b"-" + q(b) + b"]", chr(c).encode(), 0) == 0
known = [c for c in range(1, 0x110000) if not 0xD800 <= c < 0xE000 and within(c, c, c)]
known.sort(key=functools.cmp_to_key(lambda a, b: 0 if a == b else -1 if within(a, a, b) else 1))
rank = {c: i for i, c in enumerate(known)}
order, kinds = [], []
handles = [libc.wctype(n.encode()) for n in CLASSES]
for c in range(0x110000):
    r = rank.get(c)
    if not order or (r is None) != (order[-1][1] is None) or (r is not None and r - c != order[-1][1] - order[-1][0]):
        order.append((c, r))
    k = 0 if 0xD800 <= c < 0xE000 else sum(1 << i for i, h in enumerate(handles) if libc.iswctype(c, h))
    if not kinds or kinds[-1][1] != k:
        kinds.append((c, k))
row = lambda v: ", ".join(map(str, v))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "chars.blood"), "w").write(f"""/// Written by `gen_chars.py` from glibc {os.confstr("CS_GNU_LIBC_VERSION").split()[1]}; do not edit.
namespace standin

/// Where each run of neighbours in the English order starts, and the place of its first character.
priv const ORDER_FROM: [u32; {len(order)}] = [{row(c for c, _ in order)}]
priv const ORDER_RANK: [u32; {len(order)}] = [{row(0xFFFFFFFF if r is None else r for _, r in order)}]

/// Where each run of characters of the same classes starts, and those classes as bits.
priv const KIND_FROM: [u32; {len(kinds)}] = [{row(c for c, _ in kinds)}]
priv const KIND_BITS: [u32; {len(kinds)}] = [{row(k for _, k in kinds)}]

priv const CLASS_NAMES: [str; {len(CLASSES)}] = [{", ".join(f'"{n}"' for n in CLASSES)}]
""")
print(len(known), "ordered,", len(order), "runs,", len(kinds), "class runs")
