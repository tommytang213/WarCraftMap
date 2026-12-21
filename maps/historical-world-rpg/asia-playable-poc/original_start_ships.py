"""Connect the 6 original captains and hulls without creating replacements."""
import re

ORIGINS = ((b"1C", b"o005", 2), (b"2C", b"o005", 2), (b"3P", b"h003", 9),
           (b"4P", b"h003", 9), (b"5N", b"o005", 15), (b"6N", b"o005", 15))


CAPTAINS = (b"H00U_0015", b"H00U_0014", b"H001_0012", b"H001_0013", b"H00U_0016", b"H00U_0017")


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
        captain = b"gg_unit_" + CAPTAINS[i]
        arrival = b"call SetUnitPositionLoc(%s,udg_dian%d)\n" % (captain, point)
        if body.count(arrival) != 1 or body.index(arrival) >= body.index(spawn):
            raise ValueError("original starting captain relocation changed")
        remember = b"set WC3PocStarterCaptain[%d]=%s\n" % (i, captain)
        body = body.replace(arrival, arrival + remember, 1).replace(spawn, spawn + binding, 1)
        script = script[:m.start(1)] + body + script[m.end(1):]
    return script
