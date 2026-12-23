"""Bind only native markets proven inside their exact named city regions."""
import re

# Native market index, expansion port and named original city region.
MARKETS = (
    (7, 5, b"TAINAN", "台南府"),
    (12, 1, b"GUANGZHOU", "廣州府"),
    (17, 9, b"HAO_JING", "濠鏡"),
    (18, 10, b"PASALUN", "帕薩輪"),
    (20, 7, b"SHUNHUA", "順化"),
    (26, 2, b"QUAN_ZHOU", "泉州府"),
    (27, 3, b"WENZHOU", "溫州府"),
    (28, 11, b"CHANGQI", "長崎町"),
)


def bind_market_ports(base: bytes, template: bytes) -> bytes:
    def bounds(region):
        hits = re.findall(rb"(?m)^set gg_rct_" + region +
                          rb"=Rect\(([-\d.]+),([-\d.]+),([-\d.]+),([-\d.]+)\)$", base)
        if len(hits) != 1:
            raise ValueError("original market region witness changed")
        return tuple(map(float, hits[0]))

    branches = []
    for market, port, region, label in MARKETS:
        tag = b'CreateTextTagLocBJ("' + label.encode() + b'",GetRectCenter(gg_rct_' + region + b'),'
        mmc = b"MMC" + str(market+1).encode()
        owner = b"PLAYER_NEUTRAL_PASSIVE" if market < 15 else b"bj_PLAYER_NEUTRAL_EXTRA"
        create = (b"call CreateNUnitsAtLoc(1,'h03U',Player(" + owner +
                  b"),GetRectCenter(gg_rct_" + mmc + b"),bj_UNIT_FACING)\n"
                  b"set udg_MaiMaiChang[" + str(market).encode() + b"]=GetLastCreatedUnit()")
        left, bottom, right, top = bounds(region)
        a, b, c, d = bounds(mmc)
        if base.count(tag) != 1 or base.count(create) != 1 or not (
                left <= a <= c <= right and bottom <= b <= d <= top):
            raise ValueError("original market named city or exact sale handle changed")
        branches.append(f"    if market == {market} then\n        return {port}\n    endif\n".encode())
    for index, raw in ((0, b"I01J"), (4, b"I01A")):
        row = b"set udg_WuPingLeiXing[%d]='%s'" % (index, raw)
        if len(re.findall(rb"(?m)^" + re.escape(row) + rb"$", base)) != 1:
            raise ValueError("original silk or porcelain trade witness changed")
    marker = b"    // @VERIFIED_NATIVE_MARKET_PORTS@\n"
    if template.count(marker) != 1:
        raise ValueError("original market port template changed")
    return template.replace(marker, b"".join(branches), 1)
