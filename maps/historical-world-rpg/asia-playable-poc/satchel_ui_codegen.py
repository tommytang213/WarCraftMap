"""Wire the extra bag into the same character screen in fixture builds only."""


def inject(base):
    substitutions = [
        (b"        call WC3Poc_InvQuoteClear(i)\n    endif",
         b"        call WC3Poc_InvQuoteClear(i)\n        call WC3Poc_SatchelUiClear(i)\n    endif"),
        (b"    set hero = null\n    set bagItem = null",
         b"    call WC3Poc_SatchelUiRefresh(p, i, hero)\n    set hero = null\n    set bagItem = null"),
        (b"    set WC3PocInvViewVisible[i] = false",
         b"    set WC3PocInvViewVisible[i] = false\n    call WC3Poc_SatchelUiClear(i)"),
        (b"                if f == WC3PocInvViewCycle and WC3PocInvQuoteOn[i] then",
         b"                if WC3Poc_SatchelUiClick(p, i, f, hero) then\n                    set n = 9\n                endif\n                if f == WC3PocInvViewCycle and WC3PocInvQuoteOn[i] then"),
        (b"                        if n < 3 then\n                            call WC3Poc_InvQuoteStart",
         b"                        if n < 3 then\n                            call WC3Poc_SatchelUiClear(i)\n                            call WC3Poc_InvQuoteStart"),
        (b"                        else\n                            call WC3Poc_InvQuoteClear(i)\n                        endif",
         b"                        else\n                            call WC3Poc_InvQuoteClear(i)\n                            call WC3Poc_SatchelUiPrime(p, i, hero, n - 3)\n                        endif"),
        (b"            set x = 0.372 + 0.087 * I2R(ModuloInteger(n - 3, 3))\n            set y = 0.392 - 0.084 * I2R((n - 3) / 3)",
         b"            set x = 0.371 + 0.041 * I2R(n - 3)\n            set y = 0.399"),
        (b"        call BlzFrameSetText(WC3PocInvViewButton[n], k)",
         b"""        if n >= 3 then
            call BlzFrameSetVisible(art, false)
            call BlzFrameSetSize(WC3PocInvViewIcon[n], 0.019, 0.019)
            call BlzFrameSetSize(WC3PocInvViewCellLabel[n], 0.0001, 0.0001)
            call BlzFrameSetSize(WC3PocInvViewButton[n], 0.021, 0.021)
            call BlzFrameClearAllPoints(WC3PocInvViewButton[n])
            call BlzFrameSetAbsPoint(WC3PocInvViewButton[n], FRAMEPOINT_TOPLEFT, x + 0.018, y)
        endif
        call BlzFrameSetText(WC3PocInvViewButton[n], k)"""),
        (b"    if not WC3PocInvInputReady or TriggerAddAction(click, function WC3Poc_InvViewClick)",
         b"    call WC3Poc_SatchelUiInit(click)\n    if not WC3PocInvInputReady or TriggerAddAction(click, function WC3Poc_InvViewClick)"),
    ]
    for old,new in substitutions:
        if base.count(old) != 1:
            raise ValueError("inventory fixture integration witness changed")
        base = base.replace(old,new,1)
    return base
