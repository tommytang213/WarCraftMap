#!/usr/bin/env python3
"""Verify JASS in an exact private W3X using a trusted, local pjass toolchain."""
import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parent / "_shared" / "tooling"))
from warcraft_campaign import MpqReader


def verify(candidate, expected, pjass, common, blizzard):
    if not re.fullmatch(r"[a-fA-F0-9]{64}", expected):
        raise ValueError("invalid expected SHA-256")
    tools = tuple(p.resolve(strict=True) for p in (pjass, common, blizzard))
    if not all(p.is_file() for p in tools) or not os.access(tools[0], os.X_OK):
        raise ValueError("invalid local verifier or declaration files")
    # MpqReader accepts a path; verify and parse the same immutable private copy,
    # not a candidate pathname that may be replaced between hash and extraction.
    with tempfile.TemporaryDirectory(prefix="wc3-jass-") as directory:
        work = Path(directory)
        private_map = work / "candidate.w3x"
        payload = candidate.read_bytes()
        digest = hashlib.sha256(payload).hexdigest()
        if not hmac.compare_digest(digest, expected.lower()):
            raise ValueError("candidate SHA-256 mismatch")
        private_map.write_bytes(payload)
        try:
            jass = MpqReader(private_map).read("war3map.j")
        except (OSError, ValueError, KeyError, RuntimeError) as exc:
            raise ValueError("cannot extract war3map.j") from exc
        finally:
            private_map.unlink()
        script = work / "war3map.j"
        script.write_bytes(jass)
        # Verifier diagnostics may quote source lines or private pathnames.
        # Never relay stdout/stderr, on success or failure.
        result = subprocess.run([*map(str, tools), str(script)], cwd=work,
                                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                stderr=subprocess.DEVNULL, timeout=120, check=False)
        return {"candidateSha256": digest, "jassLines": len(jass.splitlines()),
                "pjass": "pass" if result.returncode == 0 else "fail",
                "verifierExitCode": result.returncode, "nativeReforged": "not_run"}


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("candidate", type=Path)
    cli.add_argument("sha256")
    cli.add_argument("--pjass", required=True, type=Path)
    cli.add_argument("--common", required=True, type=Path)
    cli.add_argument("--blizzard", required=True, type=Path)
    args = cli.parse_args()
    try:
        report = verify(args.candidate, args.sha256, args.pjass, args.common, args.blizzard)
    except subprocess.TimeoutExpired:
        cli.exit(1, "JASS verification timed out\n")
    except Exception:
        # Parsing errors and OS exceptions can include archive strings or paths.
        cli.exit(1, "JASS input or verifier could not be validated\n")
    print(json.dumps(report, sort_keys=True))
    sys.exit(report["verifierExitCode"] != 0)
