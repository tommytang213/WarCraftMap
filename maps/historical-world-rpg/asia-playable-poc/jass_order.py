"""Check direct map-script function references, not native API signatures.

The pinned original has no forward references. Keep new helper definitions
before their direct callers, and fail closed on unresolved authored symbols.
This is a cheap structural gate, not a JASS compiler or runtime verifier.
"""
import re

# Mask strings, rawcodes and comments while preserving the byte offsets.
NON_CODE = re.compile(rb'"(?:\\.|[^"\\\r\n])*"|\'[^\'\r\n]*\'|//[^\r\n]*')
FUNCTION = re.compile(rb"(?m)^function[ \t]+([A-Za-z_]\w*)[ \t]+takes[ \t]+([^\r\n]*?)[ \t]+returns\b")
REFERENCE = re.compile(rb"\b([A-Za-z_]\w*)[ \t]*\(|\bfunction[ \t]+([A-Za-z_]\w*)\b(?![ \t]+takes\b)")
ORIGIN_HELPERS = (b"WC3Poc_WorldSiteAt", b"WC3Poc_WorldActorAllowed", b"WC3Poc_WorldOriginReady", b"WC3Poc_WorldServiceYardSite")
ORIGIN_CALLER = b"function WC3Poc_DockAction takes"


def _arity(masked, start):
    """Count top-level arguments while keeping nested calls/indexes intact."""
    stack = []
    count = 0
    arg = False
    for index in range(start, len(masked)):
        ch = masked[index]
        if ch == 41 and not stack:  # closing call parenthesis
            if count and not arg:
                raise ValueError("empty map-script call argument")
            return count + int(arg)
        if ch in (40, 91):
            stack.append(ch)
        elif ch in (41, 93):
            if not stack or stack.pop() != {41: 40, 93: 91}[ch]:
                raise ValueError("unbalanced map-script call")
        elif ch == 44 and not stack:
            if not arg:
                raise ValueError("empty map-script call argument")
            count += 1
            arg = False
            continue
        if ch not in b" \t\r\n":
            arg = True
    raise ValueError("unterminated map-script call")


# Conservative project limits, not claimed Warcraft compiler limits. Measured
# native-known baseline is <=688 bytes; integrated authored source <=878.
MAX_NATIVE_SOURCE_LINE_BYTES = 1024
MAX_NATIVE_LOGICAL_OPERATORS = 32


def verify_native_expression_budget(script):
    """Reject oversized source lines and boolean chains before packing."""
    masked = NON_CODE.sub(lambda m: b" " * len(m[0]), script)
    logical = re.compile(rb"\b(?:and|or)\b")
    for number, line in enumerate(masked.splitlines(), 1):
        if bytes([92]) in line:
            raise ValueError(f"unexpected backslash outside JASS string/comment at line {number}")
    for number, line in enumerate(script.splitlines(), 1):
        if len(line) > MAX_NATIVE_SOURCE_LINE_BYTES:
            raise ValueError(f"native JASS source-line budget exceeded at {number}: {len(line)} bytes")
    for number, line in enumerate(masked.splitlines(), 1):
        count = len(logical.findall(line))
        if count > MAX_NATIVE_LOGICAL_OPERATORS:
            raise ValueError(f"native JASS logical-expression budget exceeded at {number}: {count} operators")


# JASS primitive types share the identifier namespace with variables.
# Reforged rejected the packed script's two local integer handle
# declarations. Keep this separate from expression/arity checks, which
# cannot detect collisions between a variable name and a primitive type.
RESERVED_IDENTIFIERS = frozenset(
    b"boolean code handle integer real string nothing type extends globals "
    b"endglobals constant native takes returns function endfunction local "
    b"array set call if then else elseif endif loop exitwhen endloop debug "
    b"return null true false and or not alias".split()
)


def verify_reserved_identifiers(script):
    """Fail closed on primitive-type/keyword names in declarations."""
    masked = NON_CODE.sub(lambda m: b" " * len(m[0]), script)
    globals_block = False
    for number, raw in enumerate(masked.splitlines(), 1):
        line = raw.strip()
        if line == b"globals":
            globals_block = True
            continue
        if line == b"endglobals":
            globals_block = False
            continue
        names = []
        header = re.match(
            rb"^(?:constant\s+)?(?:function|native)\s+(\w+)\s+takes\s+([^\r\n]+?)\s+returns\b",
            line,
        )
        if header:
            names.append(header[1])
            if header[2].strip() != b"nothing":
                for param in header[2].split(b","):
                    words = param.split()
                    if len(words) == 2:
                        names.append(words[1])
        elif globals_block or line.startswith(b"local "):
            declaration = re.match(
                rb"^(?:constant\s+|local\s+)?\w+\s+(?:array\s+)?(\w+)\b",
                line,
            )
            if declaration:
                names.append(declaration[1])
        for name in names:
            if name in RESERVED_IDENTIFIERS:
                raise ValueError(
                    f"reserved JASS declaration name {name.decode('ascii')} at line {number}"
                )


def verify_order(script):
    verify_reserved_identifiers(script)
    # Keep one opaque token per quoted literal, so a call with one string
    # literal is not confused with a zero-argument call.
    masked = NON_CODE.sub(
        lambda m: b" " * len(m[0]) if m[0].startswith(b"//") else b"@" + b" " * (len(m[0]) - 1),
        script,
    )
    definitions = {}
    for match in FUNCTION.finditer(masked):
        if match[1] in definitions:
            raise ValueError("duplicate map-script function declaration")
        params = match[2].strip()
        n = 0 if params == b"nothing" else len(params.split(b","))
        definitions[match[1]] = (match.start(), n)
    calls = 0
    arity_checked = 0
    callbacks = 0
    for match in REFERENCE.finditer(masked):
        name = match[1] or match[2]
        if name in definitions:
            calls += 1
            pos, n = definitions[name]
            if match.start() < pos:
                raise ValueError("map-script direct call precedes definition")
            if match[1] is not None:
                if n != _arity(masked, match.end()):
                    raise ValueError("map-script call argument count mismatch")
                arity_checked += 1
            else:
                if n:
                    raise ValueError("map-script code reference takes arguments")
                callbacks += 1
        elif name.startswith(b"WC3Poc_"):
            raise ValueError("unresolved authored map-script function")
    return {"mapFunctionCount": len(definitions), "mapReferenceCount": calls,
            "directCallArityChecked": arity_checked, "callbackArityChecked": callbacks}


def move_origin_helpers(gameplay):
    """Move exactly 4 unchanged dependency definitions before dock/diplomacy.

    WorldSiteAt and WorldActorAllowed are needed by WorldOriginReady; the diplomacy and dock quote call sites precede the original world-services block.
    No state, function bodies, or call sites are modified.
    """
    before = []
    if gameplay.count(ORIGIN_CALLER) != 1:
        raise ValueError("world origin caller witness changed")
    for name in ORIGIN_HELPERS:
        pattern = rb"(?ms)^function " + name + rb" takes[^\n]*\n.*?^endfunction\n"
        matches = list(re.finditer(pattern, gameplay))
        if len(matches) != 1 or matches[0].start() < gameplay.index(ORIGIN_CALLER):
            raise ValueError("world origin dependency witness changed")
        span = matches[0]
        before.append(span[0])
        gameplay = gameplay[:span.start()] + gameplay[span.end():]
    return gameplay.replace(ORIGIN_CALLER, b"\n".join(before) + b"\n" + ORIGIN_CALLER, 1)


def move_school_helpers(gameplay):
    """Put exact visit and marker dependencies before the first tuition caller."""
    caller = b"function WC3Poc_StudyBranch takes"
    names = (b"WC3Poc_WorldSiteAt", b"WC3Poc_WorldActorAllowed",
             b"WC3Poc_SchoolVisitReady", b"WC3Poc_ServiceLocation", b"WC3Poc_SchoolLocation",
             b"WC3Poc_StudyDestination", b"WC3Poc_StudyMarkDestination", b"WC3Poc_SchoolMark")
    definitions = []
    if gameplay.count(caller) != 1:
        raise ValueError("school caller witness changed")
    for name in names:
        pattern = rb"(?ms)^function " + name + rb" takes[^\n]*\n.*?^endfunction\n"
        matches = list(re.finditer(pattern, gameplay))
        if len(matches) != 1 or matches[0].start() < gameplay.index(caller):
            raise ValueError("school dependency witness changed")
        span = matches[0]
        definitions.append(span[0])
        gameplay = gameplay[:span.start()] + gameplay[span.end():]
    return gameplay.replace(caller, b"\n".join(definitions) + b"\n" + caller, 1)
