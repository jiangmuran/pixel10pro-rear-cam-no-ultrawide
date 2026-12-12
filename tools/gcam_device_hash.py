#!/usr/bin/env python3
"""Resolve Pixel Camera's hashed device identifiers back to device codenames.

Pixel Camera does not store device codenames. It computes
    sha256(utf16le(upper(SALT + "|" + Build.DEVICE + "|" + Build.MANUFACTURER)))
and compares the first 8 bytes (little-endian, signed) with constants in one class
(`vop` in 11.3.038). A second hash appends "|" + Build.HARDWARE. Since the set of
plausible codenames is small, the constants can be matched by dictionary.

usage: gcam_device_hash.py <jadx_out>/sources/defpackage/vop.java
The class name and the salt are version specific; see docs/METHODOLOGY.md.
"""
import hashlib, struct, re, sys
src = open(sys.argv[1]).read()
SALT = re.search(r'"([A-Za-z0-9]{20,})\|"', src).group(1) + '|'
fields = {}
for m in re.finditer(r'this\.(\w+) = (j2?) == (-?\d+)L', src): fields[int(m.group(3))] = (m.group(1), m.group(2))
for m in re.finditer(r'if \(j == (-?\d+)L\)', src): fields.setdefault(int(m.group(1)), ('b', 'j'))
def h(s): return struct.unpack('<q', hashlib.sha256(s.upper().encode('utf-16-le')).digest()[:8])[0]
DEVICES = {  # codename: (manufacturer, marketing name)
 'hammerhead': ('LGE', 'Nexus 5'), 'shamu': ('motorola', 'Nexus 6'), 'bullhead': ('LGE', 'Nexus 5X'),
 'angler': ('Huawei', 'Nexus 6P'), 'flounder': ('HTC', 'Nexus 9'), 'dragon': ('Google', 'Pixel C'),
 'sailfish': ('Google', 'Pixel'), 'marlin': ('Google', 'Pixel XL'), 'walleye': ('Google', 'Pixel 2'),
 'taimen': ('Google', 'Pixel 2 XL'), 'blueline': ('Google', 'Pixel 3'), 'crosshatch': ('Google', 'Pixel 3 XL'),
 'sargo': ('Google', 'Pixel 3a'), 'bonito': ('Google', 'Pixel 3a XL'), 'flame': ('Google', 'Pixel 4'),
 'coral': ('Google', 'Pixel 4 XL'), 'needlefish': ('Google', '(unreleased, Pixel 4 era)'),
 'sunfish': ('Google', 'Pixel 4a'), 'bramble': ('Google', 'Pixel 4a 5G'), 'redfin': ('Google', 'Pixel 5'),
 'barbet': ('Google', 'Pixel 5a'), 'slider': ('Google', '(Pixel 6 dev board)'), 'whitefin': ('Google', '(Pixel 6 dev board)'),
 'oriole': ('Google', 'Pixel 6'), 'raven': ('Google', 'Pixel 6 Pro'), 'bluejay': ('Google', 'Pixel 6a'),
 'pipit': ('Google', '(unreleased, Pixel 6 era)'), 'cloudripper': ('Google', '(Pixel 7 dev board)'),
 'panther': ('Google', 'Pixel 7'), 'cheetah': ('Google', 'Pixel 7 Pro'), 'lynx': ('Google', 'Pixel 7a'),
 'tangor': ('Google', '(Pixel Tablet variant)'), 'tangorpro': ('Google', 'Pixel Tablet'), 'felix': ('Google', 'Pixel Fold'),
 'shiba': ('Google', 'Pixel 8'), 'husky': ('Google', 'Pixel 8 Pro'), 'akita': ('Google', 'Pixel 8a'),
 'tokay': ('Google', 'Pixel 9'), 'caiman': ('Google', 'Pixel 9 Pro'), 'komodo': ('Google', 'Pixel 9 Pro XL'),
 'comet': ('Google', 'Pixel 9 Pro Fold'), 'tegu': ('Google', 'Pixel 9a'),
 'frankel': ('Google', 'Pixel 10'), 'blazer': ('Google', 'Pixel 10 Pro'), 'mustang': ('Google', 'Pixel 10 Pro XL'),
 'rango': ('Google', 'Pixel 10 Pro Fold'), 'stallion': ('Google', 'Pixel 10a'),
 'eos': ('Google', '(unknown)'), 'aurora': ('Google', '(unknown)'),
 'cubs': ('Google', '(unreleased, next generation)'), 'grizzly': ('Google', '(unreleased, next generation)'),
 'kodiak': ('Google', '(unreleased, next generation)'),
}
found = {}
for dev, (man, name) in DEVICES.items():
    v = h(SALT + dev + '|' + man)
    if v in fields: found[v] = (dev, name)
print('| field | hash (first 8 bytes of SHA-256, LE, signed) | codename | device |'); print('|---|---|---|---|')
for v, (fld, kind) in sorted(fields.items(), key=lambda kv: (kv[1][1], kv[0] not in found, found.get(kv[0], ('', ''))[1])):
    dev, name = found.get(v, ('?', 'unresolved' + (' (DEVICE+MANUFACTURER+HARDWARE hash)' if kind == 'j2' else '')))
    print(f'| `{fld}` | `{v}` | `{dev}` | {name} |')
print(f'\n{len(found)} of {len(fields)} resolved', file=sys.stderr)
