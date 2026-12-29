#!/usr/bin/env python3
"""Writes count/unknown.blood: the characters this machine's glibc knows no width for (what `wc -L` uses).

Run it again after a glibc update with a newer Unicode: python3 gen_width.py
"""
import ctypes, locale, os
locale.setlocale(locale.LC_ALL, "en_US.UTF-8")
libc = ctypes.CDLL(None)
libc.wcwidth.argtypes = [ctypes.c_uint32]
gaps = []
for c in range(0xA0, 0x110000):
    if 0xD800 <= c < 0xE000 or libc.wcwidth(c) >= 0:
        continue
    if gaps and gaps[-1][1] == c - 1:
        gaps[-1][1] = c
    else:
        gaps.append([c, c])
flat = ", ".join(f"0x{a:X}, 0x{b:X}" for a, b in gaps)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "count/unknown.blood"), "w").write(f"""/// Written by `gen_width.py` from glibc {os.confstr("CS_GNU_LIBC_VERSION").split()[1]}; do not edit.
namespace bwc

/// First and last character of each range that glibc has no width for.
priv const GLIBC_UNKNOWN: [u32; {2 * len(gaps)}] = [{flat}]

/// Whether glibc's `wcwidth` is -1 for `cp`, which `wc -L` counts as no width at all.
pub fn glibc_unknown(cp: u32) -> bool {{
    let lo: u64 = 0
    let hi: u64 = {len(gaps)}
    while lo < hi {{
        let mid: u64 = (lo + hi) / 2
        if cp > GLIBC_UNKNOWN[mid * 2 + 1] {{ lo = mid + 1 }} else {{ hi = mid }}
    }}
    lo < {len(gaps)} && cp >= GLIBC_UNKNOWN[lo * 2]
}}
""")
print(len(gaps), "ranges")
