"""Bound authored startup work independently of the inherited map's startup."""
import re

START = b"function WC3Poc_Init takes nothing returns nothing\n"
PORTS = b"function WC3Poc_PortsInit takes nothing returns nothing\n"
END = b"endfunction\n"
CATALOG_BATCH = 512
GLOBALS = b"\n    integer WC3PocBootStage = 0\n    timer WC3PocBootTimer = null\n    boolean WC3PocBootComplete = false\n    boolean WC3PocBootInterrupted = false\n    boolean WC3PocBootEntered = false"


def segment_startup(script: bytes) -> bytes:
    port_start = script.index(PORTS)
    body_start = port_start + len(PORTS)
    port_end = script.index(END, body_start)
    body = script[body_start:port_end]
    before, catalog = body.split(b"    set WC3PocPortCount = ", 1)
    catalog, after = (b"    set WC3PocPortCount = " + catalog).split(
        b"    set WC3PocStorySeed = ", 1
    )
    catalog_rows = catalog.splitlines(keepends=True)
    if not catalog_rows or any(not re.fullmatch(rb"    set WC3Poc\w+(?:\[\d+\])? = [^\r\n]+\n", row)
                               for row in catalog_rows):
        raise ValueError("world startup requires straight-line port catalog assignments")
    names = []
    chunks = []
    for offset in range(0, len(catalog_rows), CATALOG_BATCH):
        name = b"WC3Poc_LoadPortRows" + str(len(names) + 1).encode("ascii")
        names.append(name)
        chunks.append(b"function " + name + b" takes nothing returns nothing\n" +
                      b"".join(catalog_rows[offset:offset + CATALOG_BATCH]) + END)
    script = (script[:port_start] + b"\n".join(chunks) + b"\n" + PORTS + before +
              b"    set WC3PocStorySeed = " + after + script[port_end:])
    start = script.index(START)
    end = script.index(END, start)
    init = script[start + len(START):end]
    locals_and_guard, steps = init.split(b"    call WC3Poc_PortsInit()\n", 1)
    locals_, guard = locals_and_guard.split(b"    if WC3PocStarted then\n", 1)
    calls, hooks = (b"    call WC3Poc_PortsInit()\n" + steps).split(b"    set chat = CreateTrigger()\n", 1)
    if not re.fullmatch(rb"(?:    call WC3Poc_\w+Init\(\)\n)+", calls):
        raise ValueError("unexpected world startup dependency or unbounded phase")
    # Remove the inherited terminal victory actions before leaving main. That
    # exact startup seam is intentionally not deferred behind the catalog work.
    deeds = b"    call WC3Poc_DeedsInit()\n"
    if calls.count(deeds) != 1:
        raise ValueError("expected one original goal rebind at startup")
    ordered = calls.replace(deeds, b"", 1).splitlines(keepends=True)
    phases = [b"    call " + name + b"()\n" for name in names]
    # Keep the largest remaining catalog/UI initializers in separate callbacks.
    grouped = []
    for call in ordered:
        if re.search(rb"(?:History|Panel|WorldServices|Relic)Init\(", call):
            if grouped:
                phases.append(b"".join(grouped))
                grouped.clear()
            phases.append(call)
        else:
            grouped.append(call)
            if len(grouped) == 4:
                phases.append(b"".join(grouped))
                grouped.clear()
    if grouped:
        phases.append(b"".join(grouped))
    phases.append(b"    call WC3Poc_BootHooks()\n")
    explicit = b"function WC3Poc_BootHooks takes nothing returns nothing\n" + locals_ + b"    set chat = CreateTrigger()\n" + hooks + END
    explicit += (b"\nfunction WC3Poc_BootStep takes nothing returns nothing\n"
                 b"    if WC3PocBootComplete or GetExpiredTimer() != WC3PocBootTimer then\n"
                 b"        return\n    endif\n"
                 b"    if WC3PocBootEntered then\n"
                 b"        set WC3PocBootInterrupted = true\n"
                 b"        call DestroyTimer(WC3PocBootTimer)\n"
                 b"        set WC3PocBootTimer = null\n"
                 b"        return\n    endif\n"
                 b"    set WC3PocBootEntered = true\n")
    for step, call in enumerate(phases):
        explicit += (b"    " + (b"if" if step == 0 else b"elseif") +
                     b" WC3PocBootStage == " + str(step).encode("ascii") + b" then\n" + b"".join(b"    " + row for row in call.splitlines(keepends=True)) +
                     b"        set WC3PocBootStage = " + str(step + 1).encode("ascii") + b"\n")
    explicit += (b"    else\n        set WC3PocBootComplete = true\n"
                 b"        call DestroyTimer(WC3PocBootTimer)\n        set WC3PocBootTimer = null\n    endif\n"
                 b"    set WC3PocBootEntered = false\n" +
                 END + b"\n" + START + b"    if WC3PocStarted then\n" + guard +
                 deeds + b"    set WC3PocBootTimer = CreateTimer()\n"
                 b"    call TimerStart(WC3PocBootTimer, 0.010, true, function WC3Poc_BootStep)\n")
    result = script[:start] + explicit + script[end:]
    # An already registered repeating timer must not operate on half-filled
    # catalogs if startup spans a timer boundary. Start-up one-shots keep
    # their own deadlines; gameplay intro is scheduled by the final hooks.
    callbacks = set(re.findall(rb"TimerStart\(CreateTimer\(\), [0-9.]+, true, function (WC3Poc_\w+)\)", result))
    for name in callbacks:
        definition = rb"(?m)^function " + name + rb" takes nothing returns nothing\n(?:    local [^\n]+\n)*"
        result, count = re.subn(definition,
            lambda match: match[0] + b"    if not WC3PocBootComplete then\n        return\n    endif\n", result)
        if count != 1:
            raise ValueError("could not guard a periodic world startup callback")
    return result
