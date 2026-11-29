"""RE4 message/container readers. Assets are supplied locally; all sizes are bounded."""
import struct
import zlib
from pathlib import Path

ARGS = {2: 1, 5: 1, 6: 1, 9: 1, 11: 1, 12: 1, 13: 1, 15: 1, 17: 1, 18: 1}
GLYPHS = {0: ' ', 1: '▶', 2: '▼'}
GLYPHS.update({i + 3: str(i) for i in range(10)})
GLYPHS.update(dict(enumerate([':', '%', '&', '+', '−', '/', '=', ',', '.', '·', '…', '(', ')', '!', '?', '“', '”', '~', '★', '—', '<', '>', '[', ']', '①', '②'], 13)))
GLYPHS.update({i + 39: chr(65 + i) for i in range(26)})
GLYPHS.update({i + 65: chr(97 + i) for i in range(26)})
GLYPHS.update(dict(enumerate('âêîôûÂÊÎÔÛàèìòùÀÈÌÒÙáéíóúýÁÉÍÓÚÝäëïöüÿÄËÏÖÜŸãõÃÕñÑåÅçÇøØþÞšŠßÐƒμðæœÆŒ°¡¿\'™;#@', 91)))
GLYPHS.update(dict(enumerate('ẢẠẺẼẸỈĨỊỎỌỦỤỶỸỴảạẻẽẹỉĩịỏọủụỷỹỵĂẮẰẲẴẶƠỚỜỞỠỢƯỨỪỬỮỰăắằẳẵặơớờởỡợưứừửữựđếềểễệẾỀỂỄỆŨũỐỒỖỔỘốồỗổộẤẦẪẨẬấầẫẩậĐỳ', 260)))
GLYPHS.update({168:'→',169:'←',170:'↑',171:'↓',172:'₧',173:'"',174:'„',175:'®',180:'*',181:'×'})


def words(data, endian):
    if len(data) % 2: raise ValueError('Odd message byte count')
    return list(struct.unpack(endian + str(len(data) // 2) + 'H', data))


def tokens(codes):
    result, i = [], 0
    while i < len(codes):
        value = codes[i]
        if value >= 0x80:
            result.append(('g', value - 0x80))
            i += 1
        else:
            if value > 0x12: raise ValueError(f'Unknown control {value:#x}')
            n = ARGS.get(value, 0)
            if i + n >= len(codes): raise ValueError('Truncated control arguments')
            result.append(('c', value, *codes[i+1:i+1+n]))
            i += n + 1
            if value in (1, 14): break
    return result


def decode(codes):
    return ''.join(GLYPHS.get(t[1], f'⟦g{t[1]}⟧') if t[0] == 'g' else
                   '\n' if t[1] == 3 else f'⟦c{t[1]:02x}' + ''.join(f':{v:04x}' for v in t[2:]) + '⟧'
                   for t in tokens(codes))


def mdt(data, endian='>', pointer=4, language=1):
    if len(data) < 12: raise ValueError('Short MDT')
    first, second = struct.unpack_from(endian+'II', data)
    start, end = 0, len(data)
    if first == 6 and second in (28, 48):
        offsets = list(struct.unpack_from(endian+str((second-4)//4)+'I', data, 4))
        if language >= len(offsets): raise ValueError('Missing language slot')
        start = offsets[language]
        end = min((x for x in offsets if start < x <= len(data)), default=len(data))
    if not 0 <= start <= end-8: raise ValueError('Truncated/empty language block')
    x0, count = struct.unpack_from(endian+'II', data, start)
    if count > 0x2000 or start+8+pointer*count > end: raise ValueError('Invalid MDT count')
    offsets = list(struct.unpack_from(endian+str(count)+('I' if pointer==4 else 'Q'), data, start+8))
    if offsets and (offsets[0] < 8+pointer*count or offsets != sorted(offsets) or start+offsets[-1] > end):
        raise ValueError('Invalid MDT offsets')
    messages = [words(data[start+o:start+offsets[i+1] if i+1<count else end], endian) for i,o in enumerate(offsets)]
    return messages


def body_entries(data, endian='<', base=0):
    count, rel, z0, z1 = struct.unpack_from(endian+'4I', data, base)
    if not 0 < count <= 4096 or z0 or z1 or base+16+count*8 > len(data): raise ValueError('Not an archive body')
    offsets = list(struct.unpack_from(endian+str(count)+'I', data, base+16))
    if offsets != sorted(offsets): raise ValueError('Unordered archive offsets')
    result = []
    for i, offset in enumerate(offsets):
        end = offsets[i+1] if i+1<count else rel or len(data)-base
        if offset < 16+count*8 or end < offset or base+end > len(data): raise ValueError('Archive entry out of bounds')
        tag = data[base+16+count*4+i*4:base+20+count*4+i*4].rstrip(b'\0').decode('ascii')
        result.append((tag, data[base+offset:base+end], None))
    return result


def event_entries(data, endian='<'):
    if data[:5] != b'event': raise ValueError('Not EVD')
    count, table = struct.unpack_from(endian+'II', data, 0x48)
    if count > 10000 or table+count*64 > len(data): raise ValueError('Invalid EVD table')
    result = []
    for i in range(count):
        p = table + 64*i
        name = data[p:p+48].split(b'\0')[0].decode('ascii')
        offset, size = struct.unpack_from(endian+'II', data, p+48)
        if offset+size > len(data): raise ValueError('EVD bin out of bounds')
        result.append((Path(name).suffix[1:].upper(), data[offset:offset+size], name))
    return result


def switch_entries(path):
    data = path.read_bytes()
    if path.suffix == '.fen':
        decoder = zlib.decompressobj()
        data = decoder.decompress(data[4:], 256*1024*1024)
        if not decoder.eof: raise ValueError('FEN incomplete or exceeds size limit')
    if data[:5] == b'event': return event_entries(data)
    if path.suffix == '.udas': return body_entries(data, base=0x400)
    return body_entries(data)
