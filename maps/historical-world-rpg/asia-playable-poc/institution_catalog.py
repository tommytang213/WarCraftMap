"""Compile data-backed, bounded on-map research with actual company consumers."""
from port_catalog import _number, _text

BOUNDS = dict(study=(1, 3), year=(1591, 1713), gold=(1, 800),
              lumber=(0, 100), trust=(2, 20), earlyPremium=(1, 40))


def compile_institutions(document, template, companies):
    valid = (isinstance(document, dict) and set(document) == {"schema", "institutions"}
             and type(document["schema"]) is int and document["schema"] == 1)
    if not valid:
        raise ValueError("invalid branch research schema")
    studies = document["institutions"]
    if not isinstance(studies, list) or not 1 <= len(studies) <= 24:
        raise ValueError("invalid branch research count")
    lines = [f"    set WC3PocBranchStudyCount = {len(studies)}"]
    names, grants = set(), set()
    for n, study in enumerate(studies, 1):
        if not isinstance(study, dict) or set(study) != {"id", "name", "port", "requires", "company", *BOUNDS}:
            raise ValueError("invalid branch research fields")
        _number(study["id"], n, n)
        name = _text(study["name"], 70)
        grant = _number(study["company"], 4, 27)
        if name.casefold() in names or grant in grants or grant not in companies:
            raise ValueError("duplicate or unknown company entitlement")
        names.add(name.casefold())
        grants.add(grant)
        values = {field: _number(study[field], *limits) for field, limits in BOUNDS.items()}
        port = _number(study["port"], 1, 11)
        requires = _number(study["requires"], 0, n - 1)
        if port != companies[grant]["port"] or values["study"] != companies[grant]["study"]:
            raise ValueError("institution and company conditions disagree")
        values.update(name=name, port=port, requires=requires, company=grant)
        for field, value in values.items():
            symbol = field[0].upper() + field[1:]
            lines.append(f"    set WC3PocBranchStudy{symbol}[{n}] = {value}")
        lines.append(f"    set WC3PocBranchStudyForCompany[{grant}] = {n}")
    if grants != set(companies):
        raise ValueError("every sponsor company needs one earned institution")
    marker = b"    // @BRANCH_RESEARCH@"
    if template.count(marker) != 1:
        raise ValueError("expected one branch research marker")
    return template.replace(marker, "\n".join(lines).encode("ascii"), 1)
