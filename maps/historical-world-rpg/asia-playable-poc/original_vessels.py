"""Compile berth recognition from the verified private map's v2 unit definitions."""
import re
import struct

# The inherited baseline and commissioned stock naval bodies.
STOCK_FLOATING = {b"hbot", b"hbsh", b"hdes", b"obot", b"odes"}
RAW = re.compile(rb"[A-Za-z0-9]{4}")


def _unit_rows(data: bytes, fields_to_read=frozenset({b"umvt", b"upgr"})):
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
    objects = set()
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
            properties = {}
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
                if key in fields_to_read:
                    if kind != 3 or key in properties:
                        raise ValueError("invalid original unit field")
                    properties[key] = value
            yield identity, parent, properties
    if offset != len(data):
        raise ValueError("trailing original unit definition bytes")


def floating_types(data: bytes) -> set[bytes]:
    result = set(STOCK_FLOATING)
    for identity, parent, properties in _unit_rows(data):
        movement = properties.get(b"umvt")
        if movement == b"float" or (movement is None and parent in result):
            result.add(identity)
        else:
            result.discard(identity)
    return result


def verify_tradition_consumers(data: bytes, company: bytes, naval: bytes) -> None:
    """Verify build-time map-authored upgrades are distinct from expansion unit bodies."""
    mechanics = (
        (company, b"WC3Poc_CompanyHire", {b"hfoo", b"earc", b"hkni"}),
        (naval, b"WC3Poc_ShipCommission", {b"hbot", b"hbsh"}),
    )
    expansion = set()
    for source, name, expected in mechanics:
        match = re.search(rb"(?ms)^function " + name + rb" takes[^\n]*\n(.*?)^endfunction", source)
        if not match:
            raise ValueError("missing commissioned unit witness")
        types = set(re.findall(rb"(?m)^    +(?:local integer|set) raw = '([A-Za-z0-9]{4})'$", match[1]))
        if types != expected:
            raise ValueError("commissioned stock unit types changed")
        expansion |= types
    tradition = {b"R00F", b"R00E", b"R00C", b"R00D"}
    original = set()
    for identity, _, props in _unit_rows(data):
        tracked = set(props.get(b"upgr", b"").split(b",")) & tradition
        if identity in expansion and tracked:
            raise ValueError("commissioned stock unit also consumes an original tradition upgrade")
        if identity not in expansion:
            original |= tracked
    if original != tradition:
        raise ValueError("original tradition consumer witness changed")


def verify_native_warships(data: bytes, naval: bytes) -> None:
    function = re.search(rb"(?ms)^function WC3Poc_OriginalWarship takes[^\n]+\n(.*?)^endfunction", naval)
    ids = set(re.findall(rb"raw == '([A-Za-z0-9]{4})'", function[1])) if function else set()
    expected = {b"h01M", b"h01N", b"h01R", b"h01S", b"h01U", b"h01X"}
    stock = {raw: fields for raw, _, fields in _unit_rows(data)}
    if ids != expected or not expected <= floating_types(data) or any(
            not {b"R00F", b"R00B", b"R004"} <= set(stock[raw].get(b"upgr", b"").split(b","))
            for raw in expected):
        raise ValueError("original armed warship roster changed")


def verify_native_post_soldiers(data: bytes, garrison: bytes) -> None:
    witness = re.search(rb"(?ms)^function WC3Poc_OriginalPostSoldier takes[^\n]+\n(.*?)^endfunction", garrison)
    ids = set(re.findall(rb"raw == '([A-Za-z0-9]{4})'", witness[1])) if witness else set()
    expected = {b"h007", b"h00A", b"h00W", b"h005", b"e000", b"e008", b"e005", b"h05G"}
    stock = {raw: fields for raw, _, fields in _unit_rows(data, {b"upgr", b"umvt"})}
    if ids != expected or any(raw not in stock or stock[raw].get(b"umvt", b"foot") != b"foot"
            or not {b"R008", b"R002"} <= set(stock[raw].get(b"upgr", b"").split(b","))
            for raw in expected):
        raise ValueError("original inland post defender roster changed")


def compile_berths(template: bytes, units: bytes) -> bytes:
    marker = b"    // @FLOATING_UNITS@"
    if template.count(marker) != 1:
        raise ValueError("expected exactly one berth classification hook")
    ids = sorted(floating_types(units))
    conditions = [b"raw == '" + unit + b"'" for unit in ids]
    lines = [b"    if " + b" or ".join(conditions[i:i + 6]) + b" then\n"
             b"        return true\n    endif" for i in range(0, len(conditions), 6)]
    return template.replace(marker, b"\n".join(lines))
