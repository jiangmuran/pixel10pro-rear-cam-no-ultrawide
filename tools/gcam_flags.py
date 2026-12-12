#!/usr/bin/env python3
"""Extract Pixel Camera (GCam) internal flag names and per-device-family defaults
from a jadx decompile of base.apk.

usage: gcam_flags.py <jadx_out>/sources/defpackage <out_dir>

Class/method names below are obfuscated and change with every app version; they are
valid for Pixel Camera 11.3.038.1034874806.21 only. Re-derive them as described in
docs/METHODOLOGY.md for other versions.
"""
import re, sys, os, csv, glob
src, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)

# 1. flag definitions: public static final kqi X = new kqi("camera.foo", ...)
flags = {}   # "kqt.af" -> name
for f in glob.glob(os.path.join(src, '*.java')):
    cls = os.path.basename(f)[:-5]
    try: txt = open(f, encoding='utf-8', errors='replace').read()
    except OSError: continue
    if 'new kq' not in txt: continue
    for m in re.finditer(r'public static final kq[ghi] (\w+) = new kq[ghi]\("([^"]+)"', txt):
        flags[f'{cls}.{m.group(1)}'] = m.group(2)
names = sorted(set(flags.values()))
open(os.path.join(out, 'gcam-flag-names.txt'), 'w').write('\n'.join(names) + '\n')

# 2. per-family config functions (file, method, label)
FAMILIES = [
    ('fvt', 'by', 'P6/6Pro (oriole,raven)'),
    ('fvt', 'bF', 'P6a (bluejay)'),
    ('fvt', 'bE', 'P7/7Pro (panther,cheetah)'),
    ('fvt', 'bz', 'P7a (lynx)'),
    ('fvt', 'bC', 'Fold (felix)'),
    ('kpl', 'a',  'P8/8Pro (shiba,husky)'),
    ('fvt', 'bG', 'P8a (akita)'),
    ('fvt', 'bA', 'P9/9Pro/9ProXL (tokay,caiman,komodo)'),
    ('fvt', 'bD', 'P9ProFold (comet)'),
    ('fvt', 'bv', 'P9a (tegu)'),
    ('hml', 'q',  'P10/10Pro/10ProXL (frankel,blazer,mustang)'),
    ('fvt', 'bx', 'P10ProFold (rango)'),
    ('fvt', 'bw', 'P10a (stallion)'),
    ('fvt', 'bB', 'next-gen (unresolved codenames)'),
]
table = {}  # flag -> {label: value}
call = re.compile(r'^\s*ksvVar2?\.(\w+)\((\w+\.\w+),\s*(.+)\);\s*$')
for cls, meth, label in FAMILIES:
    lines = open(os.path.join(src, cls + '.java'), encoding='utf-8', errors='replace').read().split('\n')
    start = next(i for i, l in enumerate(lines) if re.search(rf'static void {meth}\(ksv ', l))
    depth = 0; began = False
    for l in lines[start:]:
        d0 = depth
        depth += l.count('{') - l.count('}')
        if '{' in l: began = True
        m = call.match(l)
        if m and m.group(2) in flags:
            v = m.group(3).strip()
            v = re.sub(r'^Float\.valueOf\((.*)\)$', r'\1', v)
            v = re.sub(r'^Integer\.valueOf\((.*)\)$', r'\1', v)
            if not re.fullmatch(r'true|false|-?[\d.]+[fFL]?|"[^"]*"', v): v = '(computed)'
            v = v.strip('"')
            if d0 > 1: v += ' †'
            cur = table.setdefault(flags[m.group(2)], {})
            cur[label] = v if label not in cur else cur[label] + ' / ' + v
        if began and depth == 0: break
labels = [l for _, _, l in FAMILIES]
with open(os.path.join(out, 'gcam-flags-by-device.csv'), 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(['flag'] + labels)
    for n in sorted(table): w.writerow([n] + [table[n].get(l, '') for l in labels])
print(len(flags), 'definitions,', len(names), 'unique names,', len(table), 'flags set by device configs')
for l in labels: print(f'  {l}: {sum(1 for n in table if l in table[n])}')
