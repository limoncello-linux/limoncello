#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
# Merge Qualcomm split firmware (.mdt + .bNN) into a single .mbn
import struct, sys, os
mdt, out = sys.argv[1], sys.argv[2]
base = mdt[:-4]
d = open(mdt, 'rb').read()
is64 = d[4] == 2
if is64:
    phoff, = struct.unpack_from('<Q', d, 0x20); phentsize, phnum = struct.unpack_from('<HH', d, 0x36)
else:
    phoff, = struct.unpack_from('<I', d, 0x1c); phentsize, phnum = struct.unpack_from('<HH', d, 0x2a)
img = bytearray()
def put(off, data):
    global img
    if len(img) < off + len(data): img.extend(b'\0' * (off + len(data) - len(img)))
    img[off:off+len(data)] = data
put(0, d[:phoff + phentsize * phnum])
for i in range(phnum):
    p = phoff + i * phentsize
    if is64:
        _, _, off, _, _, filesz = struct.unpack_from('<IIQQQQ', d, p)
    else:
        _, off, _, _, filesz = struct.unpack_from('<IIIII', d, p)
    if filesz == 0: continue
    seg = '%s.b%02d' % (base, i)
    if os.path.exists(seg):
        data = open(seg, 'rb').read()[:filesz]
    elif off + filesz <= len(d):
        data = d[off:off+filesz]
    else:
        sys.exit('missing segment %d for %s' % (i, mdt))
    put(off, data)
open(out, 'wb').write(img)
print('%s -> %s (%d bytes, %d phdrs)' % (os.path.basename(mdt), out, len(img), phnum))
