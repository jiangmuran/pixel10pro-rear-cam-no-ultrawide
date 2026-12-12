#!/usr/bin/env python3
"""Find code locations in an AArch64 ELF that reference given strings (ADRP+ADD pairs).

usage: adrp_xref.py <lib.so> <file_offset_hex>=<label> [...]
  file offsets come from:  strings -t x <lib.so> | grep <property name>

Prints the virtual address of every ADRP whose ADRP+ADD target equals one of the
strings. Feed those addresses to objdump -d --start-address/--stop-address.
"""
import sys, struct
path = sys.argv[1]
targets = {int(a, 16): n for a, n in (x.split('=') for x in sys.argv[2:])}
data = open(path, 'rb').read()
e_phoff = struct.unpack_from('<Q', data, 0x20)[0]
e_phentsize, e_phnum = struct.unpack_from('<HH', data, 0x36)
segs = []
for i in range(e_phnum):
    p_type, p_flags, p_offset, p_vaddr, _, p_filesz, _, _ = struct.unpack_from('<IIQQQQQQ', data, e_phoff + i * e_phentsize)
    if p_type == 1: segs.append((p_offset, p_vaddr, p_filesz, p_flags))
def off2va(o):
    for po, pv, ps, _ in segs:
        if po <= o < po + ps: return pv + (o - po)
tv = {off2va(o): n for o, n in targets.items()}
for po, pv, ps, fl in segs:
    if not fl & 1: continue                      # executable segments only
    n = ps // 4
    words = struct.unpack_from('<%dI' % n, data, po)
    for i, w in enumerate(words):
        if (w & 0x9f000000) != 0x90000000: continue   # ADRP
        rd = w & 31
        imm = (((w >> 5) & 0x7ffff) << 2) | ((w >> 29) & 3)
        if imm & (1 << 20): imm -= 1 << 21
        pc = pv + i * 4
        page = (pc & ~0xfff) + (imm << 12)
        for j in range(1, 4):
            if i + j >= n: break
            w2 = words[i + j]
            if (w2 & 0xffc00000) == 0x91000000 and ((w2 >> 5) & 31) == rd:   # ADD imm, same reg
                t = page + ((w2 >> 10) & 0xfff)
                if t in tv: print(hex(pc), tv[t])
                break
