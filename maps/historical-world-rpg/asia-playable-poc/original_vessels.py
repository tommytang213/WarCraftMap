"""Compile berth recognition from the verified private map's v2 unit definitions."""
import re
import struct

# The inherited baseline and commissioned stock naval bodies.
STOCK_FLOATING = {b"hbot", b"hbsh", b"hdes", b"obot", b"odes"}
RAW = re.compile(rb"[A-Za-z0-9]{4}")


def floating_types(data: bytes) -> set[bytes]:
    offset = 0

    def read(size):
        nonlocal offset
        end = offset + size
        if end > len(data):
            raise ValueError("truncated original unit definitions")
        value = data[offset:end]
        offset = end
        return value

    def integer():
        return struct.unpack("<I", read(4))[0]

    if integer() != 2:
        raise ValueError("unsupported original unit definition format")
    result, objects = set(STOCK_FLOATING), set()
    for table in (0, 1):
        count = integer()
        if count > 4096:
            raise ValueError("invalid original unit count")
        for _ in range(count):
            parent, custom, fields = read(4), read(4), integer()
            identity = custom if table else parent
            if (not RAW.fullmatch(parent) or not RAW.fullmatch(identity)
                    or (table == 0 and custom != b"\0"*4)
                    or identity in objects or fields > 512):
                raise ValueError("invalid original unit identity or field count")
            objects.add(identity)
            movement = None
            for _ in range(fields):
                key, kind = read(4), integer()
                if kind == 3:
                    end = data.find(b"\0", offset)
                    if end == -1:
                        raise ValueError("unterminated original unit string")
                    value = read(end - offset)
                    read(1)
                elif kind in (0, 1, 2):
                    value = read(4)
                else:
                    raise ValueError("unknown original unit field kind")
                if read(4) not in (b"\0"*4, custom, parent):
                    raise ValueError("original unit field marker mismatch")
                if key == b"umvt":
                    if kind != 3 or movement is not None:
                        raise ValueError("invalid original movement override")
                    movement = value
            if movement == b"float" or (movement is None and parent in result):
                result.add(identity)
            else:
                result.discard(identity)
    if offset != len(data):
        raise ValueError("trailing original unit definition bytes")
    return result


def compile_berths(template: bytes, units: bytes) -> bytes:
    marker = b"    // @FLOATING_UNITS@"
    if template.count(marker) != 1:
        raise ValueError("expected exactly one berth classification hook")
    ids = sorted(floating_types(units))
    conditions = [b"raw == '" + unit + b"'" for unit in ids]
    lines = [b"    if " + b" or ".join(conditions[i:i + 6]) + b" then\n"
             b"        return true\n    endif" for i in range(0, len(conditions), 6)]
    return template.replace(marker, b"\n".join(lines))
