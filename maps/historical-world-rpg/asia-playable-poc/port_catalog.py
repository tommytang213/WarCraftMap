"""Validate authored port content and compile it as data, never executable text."""
import json
import re


MAX_HISTORY = 48
OPENING_FREIGHT_ROUTES = {27: (4, 3), 28: (7, 9)}
PORT_MARKER = b"    // @PORT_STORY_CATALOG@"


def _number(value, minimum, maximum):
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"port catalog value outside {minimum}..{maximum}")
    return value


def _text(value, limit=190):
    if not isinstance(value, str) or len(value) > limit or not re.fullmatch(r"[ -!#-\[\]-{}~-]+", value):
        raise ValueError("port catalog text must be printable ASCII and omit quote, backslash and pipe")
    return json.dumps(value, ensure_ascii=True)


def compile_ports(document, template, history_ids=(), crew_count=4):
    history_ids = tuple(history_ids)
    if (len(history_ids) > MAX_HISTORY or any(not isinstance(event, str) or
           not re.fullmatch(r"[a-z0-9_]{1,72}", event) for event in history_ids)
           or len(set(history_ids)) != len(history_ids)):
        raise ValueError("invalid milestone references")
    history_index = {event: n for n, event in enumerate(history_ids, 1)}
    if set(document) != {"ports", "stories"}:
        raise ValueError("unexpected port catalog fields")
    ports, stories = document["ports"], document["stories"]
    if not isinstance(ports, list) or not 1 <= len(ports) <= 31:
        raise ValueError("invalid port count")
    if not isinstance(stories, list) or not 1 <= len(stories) <= 511:
        raise ValueError("invalid story count")
    rows = [f"    set WC3PocPortCount = {len(ports)}",
            f"    set WC3PocStoryCount = {len(stories)}"]

    def emit(name, index, value):
        rows.append(f"    set WC3Poc{name}[{index}] = {value}")

    seen_locations, seen_names, populated = set(), set(), set()
    for i, port in enumerate(ports, 1):
        if set(port) != {"id", "name", "x", "y", "berthX", "berthY", "roadsteadX", "roadsteadY"} or _number(port["id"], i, i) != i:
            raise ValueError("ports must have contiguous IDs")
        name = _text(port["name"], 40)
        x = _number(port["x"], -32768, 32767)
        y = _number(port["y"], -32768, 32767)
        if name.lower() in seen_names or (x, y) in seen_locations:
            raise ValueError("duplicate port")
        seen_locations.add((x, y))
        seen_names.add(name.lower())
        emit("PortName", i, name)
        emit("PortX", i, f"{x}.0")
        emit("PortY", i, f"{y}.0")
        bx, by, rx, ry = [_number(port[key], -32768, 32767) for key in
                          ("berthX", "berthY", "roadsteadX", "roadsteadY")]
        if not 128**2 <= (bx-rx)**2 + (by-ry)**2 <= 240**2:
            raise ValueError("port roadstead must be near, but distinct from, the berth")
        if (x-bx)**2 + (y-by)**2 > 600**2:
            raise ValueError("port berth must be near its land approach")
        for key, value in (("BerthX", bx), ("BerthY", by), ("RoadsteadX", rx), ("RoadsteadY", ry)):
            emit("Port" + key, i, f"{value}.0")
    titles, outcomes, opening_followups = set(), set(), set()
    numbers = {"destination": ("Destination", 1, len(ports)),
               "costGold": ("CostGold", 0, 1000),
               "costLumber": ("CostLumber", 0, 1000),
               "rewardGold": ("RewardGold", 0, 1000),
               "rewardLumber": ("RewardLumber", 0, 1000),
               "reputation": ("Respect", -10, 10)}
    for i, story in enumerate(stories, 1):
        if set(story) - {"rotation", "gate"} != {"id", "port", "title", "brief", "routes"} or _number(story["id"], i, i) != i:
            raise ValueError("stories must have contiguous IDs")
        port = _number(story["port"], 1, len(ports))
        populated.add(port)
        title = _text(story["title"], 60)
        if title.lower() in titles:
            raise ValueError("duplicate local story title")
        titles.add(title.lower())
        emit("StoryPort", i, port)
        emit("StoryRotation", i, _number(story.get("rotation", 0), 0, 3))
        if "gate" in story:
            gate = story["gate"]
            if not isinstance(gate, dict) or set(gate) != {"kind", "value"} or gate["kind"] not in ("works", "war", "independent", "milestone", "reserve", "office", "faith", "accord", "shippingRisk", "civicGrant", "reconstruction", "priorStory", "legacyWood", "countryAudience", "crewOath", "granary", "countryPetition", "townPetition", "originalDeed", "openingFreight"):
                raise ValueError("invalid harbor story gate")
            kinds = {"works": (1, 1, 3), "war": (2, 0, 0),
                     "independent": (3, 0, 0), "milestone": (4, 1, len(history_ids)),
                     "reserve": (5, 1, 3), "office": (6, 0, 0), "faith": (7, 1, 2), "accord": (8, 1, 2), "shippingRisk": (9, 1, 10), "civicGrant": (10, 0, 0), "reconstruction": (11, 0, 0), "priorStory": (12, 2, 1023), "legacyWood": (13, 0, 0), "countryAudience": (14, 7, 11), "crewOath": (15, 1, crew_count), "granary": (16, 1, 4), "countryPetition": (17, 7, 11), "townPetition": (18, 1, 4), "originalDeed": (19, 1, 3), "openingFreight": (20, 27, 28)}
            kind, lo, hi = kinds[gate["kind"]]
            emit("StoryGateKind", i, kind)
            value = gate["value"]
            if kind == 4:
                if not isinstance(value, str) or value not in history_index:
                    raise ValueError("story must name an existing historical milestone ID")
                value = history_index[value]
            elif kind == 12:
                if not isinstance(value, dict) or set(value) != {"story", "side"}:
                    raise ValueError("follow-up must name a prior story and exact branch")
                parent = _number(value["story"], 1, i - 1)
                side = _number(value["side"], 0, 1)
                if stories[parent - 1]["routes"][side]["destination"] != port:
                    raise ValueError("follow-up must begin at the prior branch destination")
                value = 2 * parent + side
            if kind == 20:
                if OPENING_FREIGHT_ROUTES.get(_number(value, lo, hi), (0, 0))[1] != port:
                    raise ValueError("opening freight follow-up must begin at the receiving wharf")
                if port in opening_followups:
                    raise ValueError("each receiving wharf may have only one opening follow-up")
                opening_followups.add(port)
                emit("PortOpeningFollowup", port, i)
            if kind in (14,17) and value not in (7, 10, 11):
                raise ValueError("country audience must name an original sponsor slot")
            emit("StoryGateValue", i, _number(value, lo, hi))
        if story.get("gate", {}).get("kind") == "townPetition":
            if not any(previous.get("gate", {}).get("kind") == "townPetition" for previous in stories[:i-1]):
                rows.append(f"    set WC3PocTownPetitionFirst = {i}")
            if not any(later.get("gate", {}).get("kind") == "townPetition" for later in stories[i:]):
                rows.append(f"    set WC3PocTownPetitionLast = {i}")
        emit("StoryTitle", i, title)
        emit("StoryBrief", i, _text(story["brief"]))
        routes = story["routes"]
        if not isinstance(routes, list) or len(routes) != 2:
            raise ValueError("each story must offer two choices")
        terms = []
        labels = set()
        for side, route in enumerate(routes):
            if set(route) - {"impact"} != set(numbers) | {"label", "outcome"}:
                raise ValueError("unexpected route fields")
            j = i * 2 + side
            values = []
            for k, (name, lo, hi) in numbers.items():
                value = _number(route[k], lo, hi)
                emit("Story" + name, j, value)
                values.append(value)
            if "impact" in route:
                effect = route["impact"]
                effect_ids = {"offer": 1, "demand": 2, "defense": 3, "repair": 4, "signal": 5, "pilotWatch": 6}
                if not isinstance(effect, dict) or set(effect) != {"kind", "good"} or not isinstance(effect["kind"], str) or effect["kind"] not in effect_ids:
                    raise ValueError("invalid story impact")
                kind = effect_ids[effect["kind"]]
                good = _number(effect["good"], 0, 0) if kind >= 3 else _number(effect["good"], 1, 6)
                if 4 <= kind <= 5 and (story.get("gate") != {"kind": "townPetition", "value": kind - 2} or route["destination"] != port):
                    raise ValueError("repair and signal effects must address the matching urgent need at the same port")
                if kind == 6 and (story.get("gate", {}).get("kind") != "priorStory" or route["destination"] != port or port not in (1, 2, 6)):
                    raise ValueError("civil watch must be a local Guangzhou, Quanzhou or Ryukyu story sequel")
                emit("StoryImpactType", j, kind)
                emit("StoryImpactGood", j, good)
            terms.append(values)
            label = _text(route["label"], 70)
            outcome = _text(route["outcome"])
            if label.lower() in labels or outcome.lower() in outcomes:
                raise ValueError("duplicate route label or outcome")
            labels.add(label.lower())
            outcomes.add(outcome.lower())
            emit("StoryLabel", j, label)
            emit("StoryOutcome", j, outcome)
        if terms[0] == terms[1]:
            raise ValueError("choices must have materially distinct terms")
        if (routes[0]["destination"] == routes[1]["destination"]
                and routes[0].get("impact") == routes[1].get("impact")):
            raise ValueError("currency and reputation alone do not distinguish a story choice")
    if len(populated) != len(ports):
        raise ValueError("each port must offer a story")
    if template.count(PORT_MARKER) != 1:
        raise ValueError("expected one port catalog marker")
    return template.replace(PORT_MARKER, "\n".join(rows).encode("ascii"), 1)


def compile_markets(document, template, ports):
    if set(document) != {"goods", "ports"}:
        raise ValueError("unexpected market fields")
    names, markets = document["goods"], document["ports"]
    if not isinstance(names, list) or not 2 <= len(names) <= 15:
        raise ValueError("invalid goods count")
    if not isinstance(markets, list) or len(markets) != ports:
        raise ValueError("market port count must match the story catalog")
    rows = [f"    set WC3PocMarketGoods = {len(names)}"]
    labels = [_text(n, 32) for n in names]
    if len({n.lower() for n in labels}) != len(labels):
        raise ValueError("duplicate good")
    for g, label in enumerate(labels, 1):
        rows.append(f"    set WC3PocGoodName[{g}] = {label}")
    for p, market in enumerate(markets, 1):
        if set(market) != {"port", "offer", "bid", "surplus", "demand"} or _number(market["port"], p, p) != p:
            raise ValueError("market ports must be contiguous")
        offers, bids = market["offer"], market["bid"]
        if len(offers) != len(names) or len(bids) != len(names):
            raise ValueError("market missing a buy or sell price")
        surplus = {_number(g, 1, len(names)) for g in market["surplus"]}
        demand = {_number(g, 1, len(names)) for g in market["demand"]}
        if surplus & demand or not surplus or not demand:
            raise ValueError("market specializations must be distinct and nonempty")
        for g, (a, b) in enumerate(zip(offers, bids), 1):
            k = p * 16 + g
            a, b = _number(a, 5, 1000), _number(b, 1, 1000)
            if a - 2 <= b + 1:
                raise ValueError("market permits same-port arbitrage at favorable standing")
            stock, wanted = (5 if g in surplus else 2), (4 if g in demand else 1)
            for key, value in (("OfferPrice", a), ("BidPrice", b), ("MarketOffer", stock),
                               ("MarketDemand", wanted), ("OfferCap", stock), ("DemandCap", wanted)):
                rows.append(f"    set WC3Poc{key}[{k}] = {value}")
    marker = b"    // @PORT_MARKET_CATALOG@"
    if template.count(marker) != 1:
        raise ValueError("expected one market marker")
    return template.replace(marker, "\n".join(rows).encode("ascii"), 1)


def compile_crews(document, template, ports):
    if set(document) != {"recruits", "equipment"}:
        raise ValueError("unexpected recruitment fields")
    recruits, equipment = document["recruits"], document["equipment"]
    if not isinstance(recruits, list) or not 1 <= len(recruits) <= 7:
        raise ValueError("invalid recruit count")
    if set(equipment) != {"slots", "minimumLevel", "sets"} or equipment["slots"] != ["coat", "kit"]:
        raise ValueError("unsupported equipment schema")
    rows = [f"    set WC3PocCrewCount = {len(recruits)}",
            f'    set WC3PocCrewMinLevel = {_number(equipment["minimumLevel"], 1, 10)}']
    seen = set()
    stock_heroes = {"Hpal", "Hamg", "Hmkg", "Hblm"}
    for n, recruit in enumerate(recruits, 1):
        if set(recruit) != {"id", "name", "unit", "port", "gold", "lumber", "standing", "landX", "landY"} or _number(recruit["id"], n, n) != n:
            raise ValueError("unexpected recruit fields")
        name = _text(recruit["name"], 60)
        if name.lower() in seen or recruit["unit"] not in stock_heroes:
            raise ValueError("duplicate recruit or unsupported unit template")
        seen.add(name.lower())
        port = _number(recruit["port"], 1, len(ports))
        x = _number(recruit["landX"], -32768, 32767)
        y = _number(recruit["landY"], -32768, 32767)
        origin = ports[port - 1]
        if (x - origin["x"]) ** 2 + (y - origin["y"]) ** 2 > 375 ** 2:
            raise ValueError("recruit would spawn outside the servicing harbor")
        values = {"Name": name, "Type": f"'{recruit['unit']}'", "Port": port,
                  "LandX": f"{x}.0", "LandY": f"{y}.0"}
        for k, sym, lo, hi in (("gold", "Gold", 1, 1000), ("lumber", "Lumber", 0, 1000), ("standing", "Respect", 0, 12)):
            values[sym] = _number(recruit[k], lo, hi)
        for k, v in values.items():
            rows.append(f"    set WC3PocCrew{k}[{n}] = {v}")
    if len(equipment["sets"]) != 2:
        raise ValueError("unsupported equipment set count")
    for n, (item, name, attr) in enumerate(zip(equipment["sets"], ("Marine", "Pilot"), ("strength", "agility")), 1):
        if set(item) != {"id", "name", "attribute", "pieceBonus", "pairBonus", "gold", "lumber"} or item["name"] != name or item["attribute"] != attr or _number(item["id"], n, n) != n:
            raise ValueError("unsupported equipment set")
        for k, sym, lo, hi in (("gold", "Gold", 1, 1000), ("lumber", "Lumber", 0, 1000), ("pieceBonus", "Piece", 1, 4), ("pairBonus", "Pair", 1, 5)):
            rows.append(f"    set WC3PocEquipment{sym}[{n}] = {_number(item[k], lo, hi)}")
    marker = b"    // @CREW_CATALOG@"
    if template.count(marker) != 1:
        raise ValueError("expected one crew marker")
    return template.replace(marker, "\n".join(rows).encode("ascii"), 1)


def compile_civic(document, template, ports, goods):
    if set(document) != {"ports", "research"} or len(document["ports"]) != ports:
        raise ValueError("civic catalog must cover every port")
    if len(document["research"]) != 3:
        raise ValueError("civic works must have three study tiers")
    rows = []
    schools = set()
    for i, entry in enumerate(document["ports"], 1):
        if set(entry) != {"port", "council", "work", "good", "school"} or _number(entry["port"], i, i) != i:
            raise ValueError("civic ports must be contiguous")
        school = _number(entry["school"], 0, 3)
        schools.add(school)
        for sym, val in {
            "CouncilName": _text(entry["council"], 64),
            "CivicWorkName": _text(entry["work"], 64),
            "CivicGood": _number(entry["good"], 1, goods),
            "CivicSchool": school,
        }.items():
            rows.append(f"    set WC3Poc{sym}[{i}] = {val}")
    if schools - {0} != {1, 2, 3}:
        raise ValueError("every study tier needs a reachable institution")
    for i, entry in enumerate(document["research"], 1):
        if set(entry) != {"id", "title", "gold", "lumber", "trust", "requires"} or _number(entry["id"], i, i) != i:
            raise ValueError("research IDs must be contiguous")
        requires = _number(entry["requires"], i - 1, i - 1)
        for sym, val in {
            "Title": _text(entry["title"], 50), "Gold": _number(entry["gold"], 1, 1000),
            "Lumber": _number(entry["lumber"], 0, 1000),
            "Trust": _number(entry["trust"], 0, 12), "Requires": requires,
        }.items():
            rows.append(f"    set WC3PocTech{sym}[{i}] = {val}")
    marker = b"    // @CIVIC_CATALOG@"
    if template.count(marker) != 1:
        raise ValueError("expected one civic marker")
    return template.replace(marker, "\n".join(rows).encode("ascii"), 1)


def compile_politics(document, template, port_count):
    if set(document) != {"factions", "ports"} or len(document["ports"]) != port_count:
        raise ValueError("unexpected politics catalog")
    factions = document["factions"]
    if not isinstance(factions, list) or not 2 <= len(factions) <= 15:
        raise ValueError("invalid faction count")
    rows = [f"    set WC3PocFactionCount = {len(factions)}"]
    seats = set()
    for i, faction in enumerate(factions, 1):
        if set(faction) != {"id", "name", "seat", "rival", "strength", "title"} or _number(faction["id"], i, i) != i:
            raise ValueError("faction IDs must be contiguous")
        seat = _number(faction["seat"], 1, port_count)
        rival = _number(faction["rival"], 0, len(factions))
        if seat in seats or rival == i or (rival and factions[rival - 1]["rival"] != i):
            raise ValueError("duplicate seat, self-war or asymmetric rivalry")
        seats.add(seat)
        if document["ports"][seat - 1]["faction"] != i:
            raise ValueError("each faction must control its own seat")
        for sym, val in {"Name": _text(faction["name"], 60), "Title": _text(faction["title"], 40),
                         "Seat": seat, "Rival": rival, "Power": _number(faction["strength"], 1, 6)}.items():
            rows.append(f"    set WC3PocFaction{sym}[{i}] = {val}")
        rows.append(f'    set WC3PocCoastalBulletin[{i}] = "At peace."')
    for i, port in enumerate(document["ports"], 1):
        expected = {"id", "faction", "defense"} | ({"front"} if i not in seats else set())
        if set(port) != expected or _number(port["id"], i, i) != i:
            raise ValueError("political ports must be contiguous, with land fronts only at peripheral ports")
        if i not in seats:
            front = port["front"]
            if not isinstance(front, list) or len(front) != 4:
                raise ValueError("land front requires landing and post coordinates")
            x, y, gx, gy = (_number(v, -32768, 32768) for v in front)
            if not 192**2 <= (x - gx)**2 + (y - gy)**2 <= 352**2:
                raise ValueError("land approach must be long enough to march and close enough to defend")
            for sym, val in zip(("LandingX", "LandingY", "PostX", "PostY"), (x, y, gx, gy)):
                rows.append(f"    set WC3PocFront{sym}[{i}] = {val}.0")
        rows.append(f'    set WC3PocPoliticalOwner[{i}] = {_number(port["faction"], 1, len(factions))}')
        rows.append(f'    set WC3PocPoliticalDefense[{i}] = {_number(port["defense"], 1, 6)}')
    marker = b"    // @POLITIC_CATALOG@"
    if template.count(marker) != 1:
        raise ValueError("expected one politics marker")
    return template.replace(marker, "\n".join(rows).encode("ascii"), 1)


def compile_dispatches(document, template, markets):
    ports = markets["ports"]
    goods = markets["goods"]
    if set(document) - {"dispatches", "licensed", "opening"} or not isinstance(document.get("dispatches"), list):
        raise ValueError("unexpected dispatch catalog")
    base = document["dispatches"]
    licensed = document.get("licensed", [])
    opening = document.get("opening", [])
    if (not isinstance(licensed, list) or not isinstance(opening, list) or len(opening) > 2
            or len(base) != 2 * len(ports) or not 1 <= len(base) + len(licensed) + len(opening) <= 63):
        raise ValueError("each market requires two rotating dispatches")
    entries = base + licensed + opening
    rows = [f"    set WC3PocDispatchCount = {len(entries)}"]
    names, licensed_ports, opening_ports = set(), set(), set()
    for i, entry in enumerate(entries, 1):
        entry_voyage = i > len(base) + len(licensed)
        premium = not entry_voyage and i > len(base)
        fields = {"id", "origin", "destination", "good", "lots", "gold", "title", "brief"}
        if premium:
            fields.add("study")
        if not isinstance(entry, dict) or set(entry) != fields or _number(entry["id"], i, i) != i:
            raise ValueError("dispatch IDs must be contiguous")
        if premium:
            origin = _number(entry["origin"], 1, len(ports))
            if origin in licensed_ports:
                raise ValueError("duplicate licensed dispatch harbor")
            licensed_ports.add(origin)
            rows.append(f'    set WC3PocDispatchStudy[{i}] = {_number(entry["study"], 1, 24)}')
        elif entry_voyage:
            origin = _number(entry["origin"], 1, len(ports))
            if origin not in {4, 7} or origin in opening_ports:
                raise ValueError("invalid opening freight origin")
            opening_ports.add(origin)
            rows.append(f"    set WC3PocDispatchOpening[{i}] = true")
        else:
            origin = _number(entry["origin"], (i + 1) // 2, (i + 1) // 2)
        destination = _number(entry["destination"], 1, len(ports))
        g = _number(entry["good"], 1, len(goods))
        lots = _number(entry["lots"], 1, 5)
        if origin == destination or (g not in ports[origin - 1]["surplus"] and lots > 2):
            raise ValueError("dispatch must be a voyage and origin must stock enough")
        pay = _number(entry["gold"], 1, 200)
        if entry_voyage and (OPENING_FREIGHT_ROUTES.get(i) != (origin, destination) or lots != 1 or g not in ports[origin - 1]["surplus"]
                             or g not in ports[destination - 1]["demand"]
                             or pay > ports[origin - 1]["offer"][g - 1] + 12):
            raise ValueError("opening freight should be one affordable lot of local surplus")
        if pay <= (ports[origin - 1]["offer"][g - 1] + 2) * lots:
            raise ValueError("delivery must cover the wholesale outlay at low trust")
        title = _text(entry["title"], 64)
        if title.lower() in names:
            raise ValueError("duplicate dispatch title")
        names.add(title.lower())
        for sym, val in {"From": origin, "To": destination, "Good": g, "Lots": lots,
                         "Pay": pay, "Title": title, "Brief": _text(entry["brief"])}.items():
            rows.append(f"    set WC3PocDispatch{sym}[{i}] = {val}")
    marker = b"    // @DISPATCH_CATALOG@"
    if template.count(marker) != 1:
        raise ValueError("expected one dispatch marker")
    return template.replace(marker, "\n".join(rows).encode("ascii"), 1)


def compile_faith(document, template, ports):
    if set(document) != {"networks"} or len(document["networks"]) != 2:
        raise ValueError("expected 2 faith networks")
    port_names = {p["id"]: p["name"] for p in ports}
    rows, help_rows, used = [], [], set()
    benefits = {"research": "Research gold relief", "recovery": "Recruit recovery gold relief"}
    found = []
    shares_by_port = [0] * len(ports)
    for index, network in enumerate(document["networks"], 1):
        if set(network) != {"id", "name", "ports", "benefit", "cap", "shares"} or _number(network["id"], index, index) != index:
            raise ValueError("unexpected faith network fields or ID")
        name = _text(network["name"], 45)
        effect = network["benefit"]
        if not isinstance(effect, str) or effect not in benefits or effect in found:
            raise ValueError("expected one network for each relief profile")
        found.append(effect)
        cap = _number(network["cap"], 1, 20)
        shares = network["shares"]
        if not isinstance(shares, list) or len(shares) != len(ports):
            raise ValueError("each port needs a population share")
        for pos, value in enumerate(shares):
            shares_by_port[pos] += _number(value, 0, 100)
            if shares_by_port[pos] > 100:
                raise ValueError("network shares exceed port population")
            rows.append(f"    set WC3PocFaithShare[{(pos + 1) * 4 + index}] = {value}")
        rows.append(f"    set WC3PocFaithCap[{index}] = {cap}")
        rows.append(f"    set WC3PocFaithReliefProfile[{1 if effect == 'research' else 2}] = {index}")
        locations = network["ports"]
        if not isinstance(locations, list) or not 1 <= len(locations) <= 3:
            raise ValueError("expected 1..3 hosts per network")
        rows.append(f"    set WC3PocFaithName[{index}] = {name}")
        for port in locations:
            _number(port, 1, len(port_names))
            if port not in port_names or port in used:
                raise ValueError("missing or duplicate faith host")
            used.add(port)
            rows.append(f"    set WC3PocFaithHost[{port}] = {index}")
        hosts = ", ".join(port_names[port] for port in locations)
        help_rows.append(f'        call WC3Poc_Say(p, {_text(benefits[effect] + ": " + network["name"] + " (" + hosts + ").")})')
    for marker, values in ((b"    // @FAITH_CATALOG@", rows), (b"        // @FAITH_HELP@", help_rows)):
        if template.count(marker) != 1:
            raise ValueError("expected single faith insertion marker")
        template = template.replace(marker, "\n".join(values).encode("ascii"))
    return template


def compile_imports(rows, template, market):
    marker = b"    // @IMPORT_CATALOG@"
    if not isinstance(rows, list) or not 1 <= len(rows) <= 12 or template.count(marker) != 1:
        raise ValueError("invalid market import routes or insertion marker")
    output = [f"    set WC3PocImportCount = {len(rows)}"]
    seen = set()
    for i, entry in enumerate(rows, 1):
        if set(entry) != {"id", "source", "target", "good", "interval"} or _number(entry["id"], i, i) != i:
            raise ValueError("invalid import fields")
        src = _number(entry["source"], 1, len(market["ports"]))
        dst = _number(entry["target"], 1, len(market["ports"]))
        good = _number(entry["good"], 1, len(market["goods"]))
        if src == dst or (src, dst, good) in seen or good not in market["ports"][src - 1]["surplus"] or good in market["ports"][dst - 1]["surplus"]:
            raise ValueError("import requires a unique route from a real surplus")
        seen.add((src, dst, good))
        interval = _number(entry["interval"], 6, 15)
        for field, value in (("Source", src), ("Target", dst), ("Good", good), ("Interval", interval)):
            output.append(f"    set WC3PocImport{field}[{i}] = {value}")
    return template.replace(marker, "\n".join(output).encode("ascii"))


def compile_offices(doc, template, port_count, crews):
    marker = b"    // @OFFICE_CATALOG@"
    if set(doc) != {"schema", "officials", "governance", "specialties"} or _number(doc["schema"], 1, 1) != 1:
        raise ValueError("invalid office catalog schema")
    if len(doc["officials"]) != port_count or len(doc["governance"]) != crews or len(doc["specialties"]) != crews or template.count(marker) != 1:
        raise ValueError("each port and companion needs an office profile")
    rows = []
    names = set()
    for port, row in enumerate(doc["officials"], 1):
        if set(row) != {"port", "name", "title"} or _number(row["port"], port, port) != port:
            raise ValueError("invalid automatic official")
        if row["name"] in names:
            raise ValueError("duplicate automatic official")
        names.add(row["name"])
        rows += [f'    set WC3PocDeputyName[{port}] = {_text(row["name"], 48)}',
                 f'    set WC3PocOfficeTitle[{port}] = {_text(row["title"], 36)}']
    spec = {"trade": 1, "works": 2, "supply": 3}
    for index, (rating, specialty) in enumerate(zip(doc["governance"], doc["specialties"]), 1):
        rating = _number(rating, 1, 3)
        if not isinstance(specialty, str) or specialty not in spec:
            raise ValueError("invalid administration specialty")
        rows += [f"    set WC3PocGovernance[{index}] = {rating}",
                 f"    set WC3PocOfficeSpecialty[{index}] = {spec[specialty]}"]
    return template.replace(marker, "\n".join(rows).encode("ascii"))


def compile_personal_stories(rows, template, crews, ports):
    marker = b"    // @PERSONAL_STORIES@"
    if not isinstance(rows, list) or len(rows) != len(crews) or template.count(marker) != 1:
        raise ValueError("each companion needs 1 personal story and one catalog marker")
    crew_ports = {r["id"]: r["port"] for r in crews}
    valid_ports, seen, out = {r["id"] for r in ports}, set(), []
    for row in rows:
        if set(row) != {"crew", "destination", "title", "brief", "outcome"}:
            raise ValueError("unexpected companion story fields")
        key = _number(row["crew"], 1, len(crews))
        dest = _number(row["destination"], 1, len(ports))
        if key in seen or key not in crew_ports or dest not in valid_ports or dest == crew_ports[key]:
            raise ValueError("duplicate companion or unresolved personal itinerary")
        seen.add(key)
        out.append(f"    set WC3PocCrewPersonalTo[{key}] = {dest}")
        for field, name in (("title", "Title"), ("brief", "Brief"), ("outcome", "End")):
            out.append(f"    set WC3PocCrewPersonal{name}[{key}] = {_text(row[field], 200)}")
    return template.replace(marker, "\n".join(out).encode("ascii"))


def compile_gazette(rows, template, port_count, goods_count):
    marker = b"    // @GAZETTE_CATALOG@"
    fields = {"port", "good", "minute", "condition", "duration", "askDelta", "bidDelta", "title", "body"}
    if not isinstance(rows, list) or not 1 <= len(rows) <= 16 or template.count(marker) != 1:
        raise ValueError("invalid gazette count or marker")
    seen = set()
    out = [f"    set WC3PocGazetteCount = {len(rows)}"]
    for i, row in enumerate(rows, 1):
        if set(row) - {"perWar"} != fields:
            raise ValueError("unexpected gazette fields")
        port, good = _number(row["port"], 1, port_count), _number(row["good"], 1, goods_count)
        if (port, good) in seen:
            raise ValueError("duplicate gazette event market")
        seen.add((port, good))
        kinds = {"works": 1, "peace": 2, "war": 3, "free": 4}
        if row["condition"] not in kinds:
            raise ValueError("unknown gazette trigger")
        repeat = row.get("perWar", False)
        if type(repeat) is not bool or (repeat and row["condition"] != "war"):
            raise ValueError("recurring gazette alerts require a declared war")
        v = {"PerWar": str(repeat).lower(), "Port": port, "Good": good, "Earliest": _number(row["minute"], 1, 120),
             "Duration": _number(row["duration"], 1, 15), "Condition": kinds[row["condition"]],
             "Ask": _number(row["askDelta"], -4, 4), "Bid": _number(row["bidDelta"], -4, 4),
             "Title": _text(row["title"], 70), "Body": _text(row["body"], 190)}
        out.extend(f"    set WC3PocGazette{k}[{i}] = {val}" for k, val in v.items())
    return template.replace(marker, "\n".join(out).encode("ascii"))


def compile_relics(rows, template, port_count, crew_count, story_count=0):
    # Player relic state uses a 32-slot stride with index 0 reserved.
    marker = b"    // @RELIC_CATALOG@"
    if not isinstance(rows, list) or not 1 <= len(rows) < 32 or template.count(marker) != 1:
        raise ValueError("invalid relic count or catalog marker")
    gates = {"clue": (1, 3), "watch": (2, port_count), "voyage": (3, crew_count),
             "free": (4, port_count), "story": (5, story_count), "storyA": (6, story_count),
             "patrol": (7, port_count), "standing": (8, 30), "polity": (9, port_count),
             "alliance": (10, port_count), "storyB": (11, story_count)}
    stats = {"STR": 1, "AGI": 2, "INT": 3}
    names = set()
    out = [f"    set WC3PocRelicCount = {len(rows)}"]
    for i, row in enumerate(rows, 1):
        if set(row) != {"name", "grade", "port", "level", "stat", "bonus", "gate", "key", "source"}:
            raise ValueError("unexpected relic fields")
        if row["name"] in names or row["grade"] not in ("Fine", "Superior", "Rare", "Masterwork") or row["gate"] not in gates or row["stat"] not in stats:
            raise ValueError("duplicate name or unknown relic classification")
        names.add(row["name"])
        gate, key_max = gates[row["gate"]]
        port, key = _number(row["port"], 1, port_count), _number(row["key"], 1, key_max)
        if row["gate"] in ("watch", "free", "patrol", "polity", "alliance") and key != port:
            raise ValueError("local relic eligibility must reference its port")
        v = {"Name": _text(row["name"], 45), "Grade": _text(row["grade"], 15),
             "Source": _text(row["source"], 90), "Port": port,
             "Level": _number(row["level"], 1, 10), "Stat": stats[row["stat"]],
             "Value": _number(row["bonus"], 1, 6), "Gate": gate, "GateKey": key}
        out.extend(f"    set WC3PocRelic{field}[{i}] = {value}" for field, value in v.items())
    return template.replace(marker, "\n".join(out).encode("ascii"))


def compile_history(rows, template, region_history, port_count, goods_count, stories=()):
    marker = b"    // @HISTORY_CATALOG@"
    keys = {"id", "year", "round", "port", "good", "condition", "duration", "title", "open", "closed",
            "normalAsk", "normalBid", "divertedAsk", "divertedBid", "source"}
    if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_HISTORY or template.count(marker) != 1:
        raise ValueError("invalid history catalog")
    parent_date = {e["id"]: e["date"] for e in region_history["events"]
                   if e["region"] in ("east_asia", "southeast_asia")}
    kinds = {"works": 1, "peace": 2, "defended": 3}
    used = set()
    out = [f"    set WC3PocHistoryCount = {len(rows)}"]
    prior_date, prior_round = 0, 0
    for i, row in enumerate(rows, 1):
        if set(row) - {"legacy", "recovery", "campaignDate"} != keys or row["id"] in used:
            raise ValueError("history must reference a distinct event")
        if row["id"] in parent_date:
            if "campaignDate" in row:
                raise ValueError("cannot override a regional event's authored date")
            date = parent_date[row["id"]]
        else:
            date = row.get("campaignDate")
            if (not re.fullmatch(r"poc_[a-z0-9_]{1,64}", row["id"]) or not isinstance(date, str)
                    or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date)
                    or not 1 <= int(date[8:10]) <= 30):
                raise ValueError("local events require a scoped ID and explicit in-game date")
        if int(date[:4]) != row["year"]:
            raise ValueError("history date must match its anchor year")
        if not isinstance(row["source"], str) or not row["source"].startswith("https://"):
            raise ValueError("history needs a cited historical anchor")
        year = _number(row["year"], 1450, 1820)
        round_ = _number(row["round"], 1, 120)
        if row["condition"] not in kinds or row["open"] == row["closed"]:
            raise ValueError("history needs a state gate and distinct outcomes")
        used.add(row["id"])
        # The base map has 30-day months. Preserve each authored month/day
        # without asking the engine for a nonexistent 31st.
        month = _number(int(date[5:7]), 1, 12)
        day = min(30, _number(int(date[8:10]), 1, 31))
        # The date is the primary schedule; council rounds are only a floor.
        # Adjacent openings may share this floor without shifting older ones.
        start = 10000 * year + 100 * month + day
        if start < prior_date or round_ < prior_round:
            raise ValueError("history dates and council floors must be ordered")
        prior_date, prior_round = start, round_
        v = dict(Year=year, StartDate=start, Round=round_, Port=_number(row["port"], 1, port_count),
                 Good=_number(row["good"], 1, goods_count), Condition=kinds[row["condition"]],
                 Duration=_number(row["duration"], 1, 15), Title=_text(row["title"], 75),
                 Open=_text(row["open"], 185), Closed=_text(row["closed"], 185))
        for key in ("normalAsk", "normalBid", "divertedAsk", "divertedBid"):
            v[key[0].upper() + key[1:]] = _number(row[key], -4, 4)
        if "legacy" in row:
            legacy = row["legacy"]
            if not isinstance(legacy, dict) or set(legacy) != {"story", "side", "text", "ask", "bid"}:
                raise ValueError("invalid historical alternate outcome")
            story = _number(legacy["story"], 1, len(stories))
            side = _number(legacy["side"], 0, 1)
            branch = stories[story - 1]["routes"][side]
            if branch["destination"] != row["port"] or not branch.get("impact"):
                raise ValueError("historical alternate outcome must name an actual local consequence")
            if legacy["text"] in (row["open"], row["closed"]) or (legacy["ask"], legacy["bid"]) in (
                (row["normalAsk"], row["normalBid"]), (row["divertedAsk"], row["divertedBid"])
            ):
                raise ValueError("historical alternate outcome must change both text and markets")
            v.update(LegacyBranch=2*story+side, LegacyText=_text(legacy["text"], 185),
                     LegacyAsk=_number(legacy["ask"], -4, 4), LegacyBid=_number(legacy["bid"], -4, 4))
        if "recovery" in row:
            policy = row["recovery"]
            if not isinstance(policy, dict) or set(policy) != {"policy", "text", "ask", "bid"}:
                raise ValueError("invalid recovery outcome")
            alternatives = [(row["open"], row["normalAsk"], row["normalBid"]),
                            (row["closed"], row["divertedAsk"], row["divertedBid"])]
            if "legacy" in row:
                alternatives.append((legacy["text"], legacy["ask"], legacy["bid"]))
            if any(policy["text"] == t or (policy["ask"], policy["bid"]) == (a,b) for t,a,b in alternatives):
                raise ValueError("recovery branch needs distinct text and market effects")
            v.update(RecoveryPolicy=_number(policy["policy"], 1, 2), RecoveryText=_text(policy["text"], 185),
                     RecoveryAsk=_number(policy["ask"], -4, 4), RecoveryBid=_number(policy["bid"], -4, 4))
        out.extend(f"    set WC3PocHistory{k}[{i}] = {val}" for k, val in v.items())
    return template.replace(marker, "\n".join(out).encode("ascii"))


def compile_marches(rows, template, politics):
    marker = b"    // @MARCH_CATALOG@"
    if not isinstance(rows, list) or not 1 <= len(rows) <= 32 or template.count(marker) != 1:
        raise ValueError("invalid land march catalog")
    fixed_seats = {f["id"]: f["seat"] for f in politics["factions"]}
    posts = {p["id"]: p["front"][2:] for p in politics["ports"] if "front" in p}
    used = set()
    out = []
    for row in rows:
        if set(row) != {"faction", "port", "points"}:
            raise ValueError("invalid land march fields")
        f = _number(row["faction"], 1, 15)
        port = _number(row["port"], 1, 31)
        points = row["points"]
        if (f, port) in used or f not in fixed_seats or port not in posts:
            raise ValueError("march needs a distinct faction and peripheral post")
        if not isinstance(points, list) or not 2 <= len(points) <= 15 or points[-1] != posts[port]:
            raise ValueError("march must end at its catalogued post")
        used.add((f, port))
        key = (f-1)*32+port
        out.append(f"    set WC3PocMarchCount[{key}] = {len(points)}")
        seen = set()
        for n, point in enumerate(points):
            if not isinstance(point, list) or len(point) != 2:
                raise ValueError("invalid land waypoint")
            x, y = (_number(v, -32768, 32768) for v in point)
            if (x, y) in seen or (n and (x-points[n-1][0])**2 + (y-points[n-1][1])**2 > 1344**2):
                raise ValueError("march contains a repeated or remote waypoint")
            seen.add((x, y))
            out.append(f"    set WC3PocMarchX[{key*16+n}] = {x}.0")
            out.append(f"    set WC3PocMarchY[{key*16+n}] = {y}.0")
    return template.replace(marker, "\n".join(out).encode("ascii"))


def compile_polity_forms(rows, template):
    marker = b"    // @POLITY_FORM_CATALOG@"
    fields = {"id","name","levy","cap","rice","riceCost","recognitionRounds","tradeRevenue","repairGold"}
    if not isinstance(rows,list) or not 1 <= len(rows) <= 8 or template.count(marker) != 1:
        raise ValueError("invalid polity form catalog")
    out = [f"    set WC3PocPolityFormCount = {len(rows)}"]
    used=set()
    for n,row in enumerate(rows,1):
        if set(row) != fields or _number(row["id"],n,n) != n:
            raise ValueError("polity forms need contiguous IDs")
        name = _text(row["name"],44)
        if name.lower() in used:
            raise ValueError("duplicate polity form")
        used.add(name.lower())
        levy,cap,rice,charge,duration,revenue,repair=(_number(row[k],low,hi) for k,low,hi in
                              (("levy",1,4),("cap",8,36),("rice",1,4),("riceCost",2,6),("recognitionRounds",8,24),("tradeRevenue",0,1),("repairGold",6,10)))
        if cap < max(rice*charge, repair+5):
            raise ValueError("public relief or repair may exceed spendable treasury")
        for k,value in (("Name",name),("Levy",levy),("Cap",cap),("Rice",rice),("RiceCost",charge),("RecognitionRounds",duration),("TradeRevenue",revenue),("RepairGold",repair)):
            out.append(f"    set WC3PocPolityForm{k}[{n}] = {value}")
    return template.replace(marker,"\n".join(out).encode("ascii"))
