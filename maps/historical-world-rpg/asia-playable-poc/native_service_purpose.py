"""One native-selected service purpose hint, localized, without map clutter."""
from pathlib import Path
from inventory_layout import routine_replace

def patch_native_service_purpose(script):
    def once(a,b):
        nonlocal script
        if script.count(a)!=1:raise ValueError("service purpose witness drift")
        script=script.replace(a,b,1)
    once(b"\nendglobals\n", b"\n    integer array WC3PocLastPurposeSite\nendglobals\n")
    code=(Path(__file__).resolve().parent/"src/native_service_purpose.j").read_bytes()
    once(b"function WC3Poc_WorldSelect takes",code+b"\nfunction WC3Poc_WorldSelect takes")
    script=routine_replace(script,"WC3Poc_WorldSelect",[
        ("call WC3Poc_NativeQuoteSelect(i, target)","call WC3Poc_NativeQuoteSelect(i, target)\n        call WC3Poc_NativeServicePurpose(p, i, site)"),
    ])
    return script
