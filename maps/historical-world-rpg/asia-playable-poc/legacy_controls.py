"""Small, build-checked adapters for inherited native player actions.

Only adapters and witnesses are stored here, never a copy of the base script.
The exact private base is already pinned by the builder.
"""
from __future__ import annotations

import hashlib
import re

# The two adapters run existing operations, without synthesizing a chat event.
# One reset is visual; the other opens the original player diplomacy dialog.
PLAYER_ACTIONS = (
    (b"Trig_JINGTOUActions", b"WC3Poc_OriginalCameraReset",
     "eaa7d7c3d2498a370fab755d02bef6a8a2bfc52eaba8cd287cbc84bcc4e9bc10"),
    (b"Trig_WaiJiao1Actions", b"WC3Poc_OpenOriginalDiplomacy",
     "36ef9426badf8a8cf2d0685eeba21517734e8a2f3d2f71989a03aed4fcb805d0"),
)


def share_player_action(script: bytes, original: bytes, shared: bytes, body_sha: str) -> bytes:
    """Move the existing body to a shared action parameterized by the event player."""
    anchor = b"function " + original + b" takes nothing returns nothing\n"
    pat = re.compile(rb"(?m)^" + re.escape(anchor) + rb"([^\n]+\n)^endfunction\n")
    matches = list(pat.finditer(script))
    if len(matches) != 1 or b"function " + shared + b" takes " in script:
        raise ValueError("original player action boundary changed: " + original.decode())
    match = matches[0]
    body = match[1]
    if (hashlib.sha256(body).hexdigest() != body_sha
            or body.count(b"GetTriggerPlayer()") != 1):
        raise ValueError("original player action witness changed: " + original.decode())
    shared_body = body.replace(b"GetTriggerPlayer()", b"p")
    return (script[:match.start()]
            + b"function " + shared + b" takes player p returns nothing\n"
            + shared_body + b"endfunction\n\n"
            + anchor + b"call " + shared + b"(GetTriggerPlayer())\nendfunction\n"
            + script[match.end():])


def add_original_controls(script: bytes) -> bytes:
    for args in PLAYER_ACTIONS:
        script = share_player_action(script, *args)
    return script
