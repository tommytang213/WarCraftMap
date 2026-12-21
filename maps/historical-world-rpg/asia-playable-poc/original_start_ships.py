"""Connect the 6 exact inherited starter hulls, never a parallel spawn."""
import re

ORIGINS = ((b"1C", b"o005", 2), (b"2C", b"o005", 2), (b"3P", b"h003", 9),
           (b"4P", b"h003", 9), (b"5N", b"o005", 15), (b"6N", b"o005", 15))


def bind_starter_hulls(script):
    for i, (tag, raw, point) in enumerate(ORIGINS):
        pattern = rb"(?ms)^function Trig_HERO" + tag + rb"Actions takes nothing returns nothing\n(.*?)^endfunction\b"
        rows = list(re.finditer(pattern, script))
        if len(rows) != 1:
            raise ValueError("original starting hull initializer changed")
        m = rows[0]
        body = m[1]
        spawn = b"call CreateNUnitsAtLoc(1,'%s',Player(%d),udg_dian%d,bj_UNIT_FACING)\n" % (raw, i, point)
        if body.count(spawn) != 1:
            raise ValueError("original starting hull placement changed")
        binding = (b"set WC3PocStarterHull[%d]=GetLastCreatedUnit()\n" % i +
                   b"call UnitAddAbility(WC3PocStarterHull[%d],'ZQ02')\n" % i)
        script = script[:m.start(1)] + body.replace(spawn, spawn + binding, 1) + script[m.end(1):]
    return script
