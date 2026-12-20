"""Build scenario-defined sponsor companies without changing base unit templates."""
from port_catalog import _number, _text

RANGES = dict(role=(1, 3), rank=(1, 5), study=(1, 3), year=(1591, 1713),
              trust=(2, 20), gold=(1, 1000), lumber=(0, 100),
              rations=(1, 10), armor=(-3, 8), damage=(-5, 16), speed=(-60, 60),
              support=(1, 10), supportCost=(1, 4))


def compile_companies(document, template, muster_ports):
    if set(document) != {"schema", "companies"} or type(document["schema"]) is not int or document["schema"] != 1:
        raise ValueError("invalid company roster schema")
    companies = document["companies"]
    if not isinstance(companies, list) or not 1 <= len(companies) <= 24:
        raise ValueError("invalid company roster size")
    lines = [f"    set WC3PocCompanyOfferLast = {len(companies) + 3}"]
    names = set()
    for i, row in enumerate(companies, 4):
        if not isinstance(row, dict) or set(row) != {"id", "name", "sponsor", "port", *RANGES}:
            raise ValueError("invalid company roster fields")
        _number(row["id"], i, i)
        name = _text(row["name"], 70)
        if name.casefold() in names:
            raise ValueError("duplicate company name")
        names.add(name.casefold())
        sponsor = _number(row["sponsor"], 7, 11)
        port = _number(row["port"], 1, 11)
        if sponsor not in (7, 10, 11) or port not in muster_ports:
            raise ValueError("unknown original sponsor or company muster port")
        values = {"name": name, "sponsor": sponsor, "port": port}
        values.update({key: _number(row[key], *bounds) for key, bounds in RANGES.items()})
        if values["supportCost"] * 2 > values["rations"]:
            raise ValueError("new specialist must start able to support a front")
        for key, val in values.items():
            lines.append(f"    set WC3PocCompanyOffer{key[0].upper() + key[1:]}[{i}] = {val}")
    marker = b"    // @COMPANY_ROSTER@"
    if template.count(marker) != 1:
        raise ValueError("expected one company roster marker")
    return template.replace(marker, "\n".join(lines).encode("ascii"), 1)
