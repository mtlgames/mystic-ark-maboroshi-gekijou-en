"""Insert English pairs into DATA.BIN. Preserve indices and sector alignment at both archive levels."""
import struct
import subprocess

import datbin
import gfx
import latin
import subtitles

SYSTEM = 0x4000
ROOM = 0x40000


def limit(n):
    if n == 3:
        return SYSTEM
    room = datbin.entry(n)
    # e091 already exceeds one slot on the Japanese disc. Never enlarge it.
    return min(0x8000, len(datbin.parts(room)[5]) + max(ROOM - len(room), 0))


def pack(messages):
    """Rebuild the pointer table including empty slots. Share identical strings."""
    data = bytearray(b'\x04\x00\xff\xff' + bytes(2 * len(messages)))
    seen = {}
    for slot, codes in enumerate(messages):
        key = tuple(codes)
        if key not in seen:
            seen[key] = len(data) - 4
            data.extend(struct.pack(f'<{len(key)+1}H', *key, 0))
        struct.pack_into('<H', data, 4 + 2 * slot, seen[key])
    data.extend(bytes(-len(data) % 4))
    if len(data) > 0x8000:
        raise ValueError("15-bit message offset budget exceeded")
    return data


def room_entry(n, block):
    room = datbin.entry(n)
    count, = struct.unpack_from('<I', room)
    offsets = list(struct.unpack_from(f'<{count}I', room, 16))
    start, end = offsets[5:7]
    result = bytearray(room[:start] + block + room[end:])
    for i in range(6, count):
        struct.pack_into('<I', result, 16 + 4 * i, offsets[i] + len(result) - len(room))
    return result


def archive(data, replacements):
    count, = struct.unpack_from('<I', data)
    offsets = struct.unpack_from(f'<{count}I', data, 16)
    sizes = struct.unpack_from(f'<{count}I', data, 16 + 4 * count)
    result = bytearray(data[:offsets[0]])
    for i, (pos, size) in enumerate(zip(offsets, sizes)):
        payload = replacements.get(i, data[pos:pos + size])
        struct.pack_into('<I', result, 16 + i * 4, len(result))
        struct.pack_into('<I', result, 16 + (count + i) * 4, len(payload))
        result.extend(payload)
        result.extend(bytes(-len(result) % 2048))
    return result


def patch(tree, blocks, codes, name, title):
    path = tree / 'DATA.BIN'
    original = path.read_bytes()
    if original != datbin.DATA_BIN.read_bytes():
        raise ValueError("Refresh work/disc/tree (AGENTS.md Unpack)")
    changed = {8: latin.font(datbin.entry(8), codes)}
    for n, messages in blocks.items():
        block = pack(messages)
        if len(block) > limit(n):
            raise ValueError(f'e{n:03d}: {len(block)} bytes exceed {limit(n)}')
        changed[n] = block if n == 3 else room_entry(n, block)


    def payload(n):
        changed[n] = bytearray(changed.get(n) or datbin.entry(n))
        return changed[n]
    for n, parts in gfx.patches().items():
        for pos, data in parts:
            payload(n)[pos:pos + len(data)] = data
    subtitles.rooms(payload)
    path.write_bytes(archive(original, changed))
    exe = tree / 'SLPM_861.47'
    raw = bytearray(exe.read_bytes())
    subtitles.exe(raw)
    if len(name) > 6 or len(title) > 32:
        raise ValueError("EXE field overflow")
    raw[0xa2e64:0xa2e72] = name.encode('utf-16le').ljust(14, b'\0')
    raw[0xa41f4:0xa4216] = title.ljust(34, b'\0')
    exe.write_bytes(raw)
    tools = datbin.ROOT / 'tools'
    subprocess.run([tools / 'armips/armips.exe', tools / 'pairs.asm', '-erroronwarning'], cwd=tree, check=True)
