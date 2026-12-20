"""Compile data-backed, bounded on-map research with actual company consumers."""
from port_catalog import _number, _text

BOUNDS = dict(study=(1, 3), year=(1591, 1713), gold=(1, 800),
              lumber=(0, 100), trust=(2, 20), earlyPremium=(1, 40))


def compile_institutions(document, template, companies, licensed=()):
    valid = (isinstance(document, dict) and set(document) == {"schema", "institutions"}
             and type(document["schema"]) is int and document["schema"] == 1)
    if not valid:
        raise ValueError("invalid branch research schema")
    studies = document["institutions"]
    if not isinstance(studies, list) or not 1 <= len(studies) <= 24:
        raise ValueError("invalid branch research count")
    lines = [f"    set WC3PocBranchStudyCount = {len(studies)}"]
    names, grants, trade_grants = set(), set(), set()
    orders = {order["id"]: order for order in licensed}
    for n, study in enumerate(studies, 1):
        keys = {"id", "name", "port", "requires", *BOUNDS}
        if not isinstance(study, dict) or (set(study) != keys | {"company"} and set(study) != keys | {"trade"}):
            raise ValueError("invalid branch research fields")
        _number(study["id"], n, n)
        name = _text(study["name"], 70)
        if name.casefold() in names:
            raise ValueError("duplicate institution name")
        names.add(name.casefold())
        values = {field: _number(study[field], *limits) for field, limits in BOUNDS.items()}
        port = _number(study["port"], 1, 11)
        requires = _number(study["requires"], 0, n - 1)
        values.update(name=name, port=port, requires=requires)
        if "company" in study:
            grant = _number(study["company"], 4, 27)
            if grant in grants or grant not in companies:
                raise ValueError("duplicate or unknown company entitlement")
            if port != companies[grant]["port"] or values["study"] != companies[grant]["study"]:
                raise ValueError("institution and company conditions disagree")
            grants.add(grant)
            values["company"] = grant
            lines.append(f"    set WC3PocBranchStudyForCompany[{grant}] = {n}")
        else:
            grant = _number(study["trade"], 1, 63)
            if grant in trade_grants or grant not in orders or orders[grant]["study"] != n or orders[grant]["origin"] != port:
                raise ValueError("institution and freight license conditions disagree")
            trade_grants.add(grant)
            values["trade"] = grant
        for field, value in values.items():
            symbol = field[0].upper() + field[1:]
            lines.append(f"    set WC3PocBranchStudy{symbol}[{n}] = {value}")
    if grants != set(companies) or trade_grants != set(orders):
        raise ValueError("every sponsor company and licensed freight needs one earned institution")
    marker = b"    // @BRANCH_RESEARCH@"
    if template.count(marker) != 1:
        raise ValueError("expected one branch research marker")
    return template.replace(marker, "\n".join(lines).encode("ascii"), 1)
