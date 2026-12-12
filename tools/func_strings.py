#!/usr/bin/env python3
"""List the strings referenced (ADRP+ADD) inside an address range of an AArch64 ELF.
Useful to identify a stripped function from a crash backtrace: source file names and
log messages around the crashing pc tell you which module you are in.

usage: func_strings.py <lib.so> <start_hex> <end_hex>
Assumes the first LOAD segment maps file offset == virtual address (true for the
read-only data of typical Android vendor libraries; check with readelf -l).
"""
import sys, struct
path = sys.argv[1]; lo = int(sys.argv[2], 16); hi = int(sys.argv[3], 16)
data = open(path, 'rb').read()
n = (hi - lo) // 4
words = struct.unpack_from('<%dI' % n, data, lo)
for i, w in enumerate(words):
    if (w & 0x9f000000) != 0x90000000: continue
    rd = w & 31
    imm = (((w >> 5) & 0x7ffff) << 2) | ((w >> 29) & 3)
    if imm & (1 << 20): imm -= 1 << 21
    pc = lo + i * 4
    page = (pc & ~0xfff) + (imm << 12)
    for j in range(1, 4):
        if i + j >= n: break
        w2 = words[i + j]
        if (w2 & 0xffc00000) == 0x91000000 and ((w2 >> 5) & 31) == rd:
            t = page + ((w2 >> 10) & 0xfff)
            if 0 < t < len(data):
                s = data[t:t + 120].split(b'\0')[0]
                if len(s) >= 4 and all(32 <= c < 127 for c in s): print(hex(pc), s.decode())
            break
