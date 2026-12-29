#!/usr/bin/env python3
"""Writes chars.blood: the classes glibc puts the characters of UTF-8 in, alike in every language. Run it again after a glibc update with a newer Unicode: python3 gen_chars.py
"""
import ctypes, locale, os
locale.setlocale(locale.LC_ALL, "en_US.UTF-8")
libc = ctypes.CDLL(None)
libc.wctype.restype = ctypes.c_ulong
libc.iswctype.argtypes = [ctypes.c_uint32, ctypes.c_ulong]
CLASSES = "alpha digit alnum upper lower space blank punct graph print cntrl xdigit".split()
kinds = []
handles = [libc.wctype(n.encode()) for n in CLASSES]
for c in range(0x110000):
    k = 0 if 0xD800 <= c < 0xE000 else sum(1 << i for i, h in enumerate(handles) if libc.iswctype(c, h))
    if not kinds or kinds[-1][1] != k:
        kinds.append((c, k))
row = lambda v: ", ".join(map(str, v))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "chars.blood"), "w").write(f"""/// Written by `gen_chars.py` from glibc {os.confstr("CS_GNU_LIBC_VERSION").split()[1]}; do not edit.
namespace standin

/// Where each run of characters of the same classes starts, and those classes as bits.
priv const KIND_FROM: [u32; {len(kinds)}] = [{row(c for c, _ in kinds)}]
priv const KIND_BITS: [u32; {len(kinds)}] = [{row(k for _, k in kinds)}]

priv const CLASS_NAMES: [str; {len(CLASSES)}] = [{", ".join(f'"{n}"' for n in CLASSES)}]
""")
print(len(kinds), "class runs")
