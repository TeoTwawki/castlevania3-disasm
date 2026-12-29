
import sys
from alucardSprites import alucardChrEdits

header = [
    0x4e, 0x45, 0x53, 0x1a, 0x10, 0x10, 0x50, 0x00,
    0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
]

isExtended = 'IS_EXTENDED_ROM' in sys.argv[1:]
if isExtended:
    header[4] = 0x40
    header[5] = 0x80

if 'EXTENDED_RAM' in sys.argv[1:]:
    header[6] = 0x52

with open('castlevania3.bin', 'rb') as f:
    prgData = f.read()

with open('original/OR.chr', 'rb') as f:
    chrData = f.read()

# Hack: HUD partner icons. Copies of existing 1KB-page-1 tiles into unused tiles of page 7
# (dest offset, source offset, length) within CHR ROM.
hackChrCopies = [
    (0x1f00, 0x700, 128),
    (0x1f80, 0x660, 64),
    (0x1fc0, 0x5a0, 32),
]
chrData = bytearray(chrData)

# Alucard graphics modernization, credit: Wilver (see tools/alucardSprites.py)
for off, data in alucardChrEdits:
    chrData[off:off+len(data)] = data

# Hack: the ending/credits draw Alucard with his bat-transform tiles in page 7. The HUD icons below replace
# those tiles, so keep an unmodified copy of page 7 in the spare last 1KB page (127); the credits map it
# instead (see hack_endingSprBank).
chrData[0x1fc00:0x20000] = chrData[0x1c00:0x2000]

for dest, src, length in hackChrCopies:
    chrData[dest:dest+length] = chrData[src:src+length]

if isExtended:
    chrData += bytearray(0x100000-len(chrData))

with open('castlevania3build.nes', 'wb') as f:
    f.write(bytearray(header) + prgData + chrData)
