#!/usr/bin/env python3
"""Checks collate.blood's rule against this machine's glibc (what `sort` uses), then writes its table.

Run it again after a glibc update that changes sorting: python3 gen_collate.py
"""
import ctypes, locale, os, random, re
locale.setlocale(locale.LC_ALL, "en_US.UTF-8")
libc = ctypes.CDLL(None)

def last_level(c):
    b = ctypes.create_string_buffer(256)
    n = libc.strxfrm(b, bytes([c]), 256)
    return b.raw[:n].split(b"\1")[4]

w = {c: last_level(c) for c in range(1, 128)}
order = sorted(set(w.values()))
assert len(order) == 127, "two ASCII characters sort alike"
rank = [0] + [order.index(w[c]) + 1 for c in range(1, 128)]
letter = lambda c: 97 <= c | 32 <= 122
digit = lambda c: 48 <= c <= 57 or c == 36  # glibc sorts `$` as text, before 0

def key(s):
    text = [c | 32 if letter(c) else c for c in s if letter(c) or digit(c)]
    # Level 2: glibc skips a digit that has one other non-letter between it and a letter.
    skipped = sum(letter(c) and i > 1 and digit(s[i - 2]) and not letter(s[i - 1]) for i, c in enumerate(s))
    return text, -skipped, [c < 97 for c in s if letter(c)], [rank[c] for c in s]

rnd = random.Random(1)
sets = [b"aAb12 -", b"aZ09_./: \t$", bytes(range(1, 128))]
for i in range(1_000_000):
    chars = sets[i % 3]
    core = [rnd.choice(chars) for _ in range(rnd.randrange(0, 9))]
    pair = []
    for _ in "ab":
        s = core[:]
        for _ in range(rnd.randrange(0, 5)):
            c = rnd.choice(chars)
            if rnd.random() < .1 or not (letter(c) or digit(c)):
                s.insert(rnd.randrange(len(s) + 1), c)
        pair.append(bytes(s))
    a, b = pair
    want, (ka, kb) = libc.strcoll(a, b), (key(a), key(b))
    assert (want > 0) - (want < 0) == (ka > kb) - (ka < kb), ("rule differs from glibc", a, b, want, ka, kb)

rows = "".join("    " + ", ".join(map(str, rank[i:i + 16])) + ",\n" for i in range(0, 128, 16))
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "collate.blood")
s = open(p).read()
open(p, "w").write(re.sub(r"(COLL_RANK: \[u8; 128\] = \[\n)[^\]]*", lambda m: m[1] + rows, s))
print("1,000,000 pairs agree with glibc; table written")
