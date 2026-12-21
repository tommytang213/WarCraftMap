"""Synthetic source-only prototype; no map rendering or object binding."""
import hashlib
from pathlib import Path
import re
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "_shared" / "tooling"))
from warcraft_campaign import FILE_EXISTS, FILE_SINGLE_UNIT, _encrypt, _hash

PATH = re.compile(r"war3mapImported\\HarborTrials\\(?:[a-z0-9_-]{1,40}\\){0,3}[a-z0-9_-]{1,40}\.(mdx|blp)\Z")
EMPTY, DELETED = 0xffffffff, 0xfffffffe
LIST, IMP = "(listfile)", "war3map.imp"
FIXTURE_W3T = "war3map.w3t"
REVIEWED_FIXTURE_W3T = "5b848131d78e11d0a7ef1e860bf77f0f95becd9b3bfb8151811d80d237964a12"
REVIEWED_GEAR_FIXTURE_W3T = "efb0d4cf77ce7ae8afa3482d7eed65d6e3289494c049148b3624e1381e66dccd"
REVIEWED_PAID_SUPPLIES_W3T = "90c673d3aef09b6d0952106d71a30ed429703212dfcddbebc2140a183f6751d5"
REVIEWED_WORLD_GEAR_W3T = "748982be5f72095dac792a628f2eb215facbb4576ebd4f259129859c60259b10"
HDR = struct.Struct("<4sIIHHIIII")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def key(name):
    return name.replace("/", "\\").lower()


def pair(name):
    return _hash(name, 1), _hash(name, 2)


def metadata(archive, name):
    found = [r for r in archive.hashes if r[:2] == pair(name) and r[4] not in (EMPTY, DELETED)]
    if not found:
        return None, None
    index = found[0][4]
    if (len(found) != 1 or found[0][2:4] != (0, 0) or index >= len(archive.blocks)
            or sum(r[4] == index for r in archive.hashes) != 1 or archive.blocks[index][2] > 1024**2):
        raise ValueError("ambiguous or oversized MPQ metadata")
    return index, archive.read(name)


def import_table(raw, names):
    if raw is None:
        raw = struct.pack("<II", 1, 0)
    if len(raw) < 8 or len(raw) > 1024**2:
        raise ValueError("invalid IMP size")
    version, count = struct.unpack_from("<II", raw)
    if version != 1 or count > 4096:
        raise ValueError("unsupported IMP format")
    cursor, old = 8, set()
    for _ in range(count):
        flag = raw[cursor] if cursor < len(raw) else None
        stop = raw.find(b"\0", cursor+1)
        if flag not in (5, 8, 10, 13) or stop <= cursor+1:
            raise ValueError("unsupported IMP entry")
        path = key(raw[cursor+1:stop].decode("utf-8"))
        if flag in (5, 8) and not path.startswith("war3mapimported\\"):
            path = "war3mapimported\\" + path
        if path in old:
            raise ValueError("duplicate IMP path")
        old.add(path)
        cursor = stop+1
    if cursor != len(raw) or old.intersection(map(key,names)):
        raise ValueError("trailing IMP data or path collision")
    return struct.pack("<II", 1, count+len(names)) + raw[8:] + b"".join(
        b"\x0d" + n.encode("ascii") + b"\0" for n in names)


def append_imports(archive, assets, *, fixture_w3t=None, gear_w3t=None, paid_supplies=False):
    if fixture_w3t is not None and gear_w3t is not None:
        raise ValueError("do not mix fixture and world gear item manifests")
    if fixture_w3t is not None and (type(fixture_w3t) is not bytes or digest(fixture_w3t) not in (REVIEWED_FIXTURE_W3T, REVIEWED_GEAR_FIXTURE_W3T)):
        raise ValueError("only the reviewed satchel fixture object member may be added")
    if gear_w3t is not None and (type(gear_w3t) is not bytes or digest(gear_w3t) != (REVIEWED_PAID_SUPPLIES_W3T if paid_supplies else REVIEWED_WORLD_GEAR_W3T)):
        raise ValueError("only the reviewed world gear item member may be added")
    item_w3t = gear_w3t if gear_w3t is not None else fixture_w3t
    if not isinstance(assets, dict) or not 0 < len(assets) <= 256:
        raise ValueError("invalid asset count")
    for name, content in assets.items():
        match = PATH.fullmatch(name) if type(name) is str else None
        if not match or type(content) is not bytes or not 8 <= len(content) <= 8*1024**2:
            raise ValueError("invalid namespaced import or size")
        if content[:4] not in ((b"MDLX",) if match[1] == "mdx" else (b"BLP1", b"BLP2")):
            raise ValueError("wrong asset type marker")
    if sum(map(len, assets.values())) > 24*1024**2:
        raise ValueError("aggregate asset limit")
    base, data = archive.base, archive.data
    if base != 512 or data[:4] != b"HM3W":
        raise ValueError("expected classic wrapped map")
    magic, size, length, version, _, hash_at, block_at, hn, bn = HDR.unpack_from(data, base)
    if (magic != b"MPQ\x1a" or size != 32 or version != 0 or base+length != len(data)
            or hn != len(archive.hashes) or bn != len(archive.blocks) or not hn or hn & (hn-1)
            or min(hash_at, block_at) < 32 or hash_at+hn*16 > length or block_at+bn*16 > length):
        raise ValueError("unsupported MPQ layout")
    hashes, blocks = list(archive.hashes), list(archive.blocks)
    active = {r[:2] for r in hashes if r[4] not in (EMPTY, DELETED)}
    if any(r[4] >= bn for r in hashes if r[4] not in (EMPTY, DELETED)):
        raise ValueError("invalid block index")
    if any(pair(n) in active for n in ("(attributes)", "(signature)")):
        raise ValueError("cannot preserve signatures or attributes safely")
    names = sorted(assets)
    list_idx, raw = metadata(archive, LIST)
    imp_idx, imp = metadata(archive, IMP)
    raw = raw or b""
    known = {key(n.decode("utf-8")) for n in raw.splitlines()}
    if item_w3t is not None and (key(FIXTURE_W3T) in known or pair(FIXTURE_W3T) in active):
        raise ValueError("authored item member would shadow an inherited one")
    extra = (FIXTURE_W3T,) if item_w3t is not None else ()
    if known.intersection(map(key, names)):
        raise ValueError("case/slash collision in original listfile")
    if raw and not raw.endswith((b"\r", b"\n")):
        raw += b"\r\n"
    raw += b"".join(n.encode("ascii")+b"\r\n" for n in (LIST, IMP, *names, *extra) if key(n) not in known)
    entries = [(LIST,raw,list_idx),(IMP,import_table(imp,names),imp_idx)]
    entries += [(n, assets[n], None) for n in names]
    if item_w3t is not None:
        entries.append((FIXTURE_W3T, item_w3t, None))
    # Do not resize: original hash-0 positions for unnamed members are unknown.
    used = sum(r[4] not in (EMPTY, DELETED) for r in hashes)
    if used+sum(i is None for _,_,i in entries) >= hn:
        raise ValueError("original hash table capacity exhausted")
    out = bytearray(data)
    for name, value, index in entries:
        row = len(out)-base, len(value), len(value), FILE_EXISTS | FILE_SINGLE_UNIT
        if index is None:
            hashes12 = pair(name)
            if hashes12 in active:
                raise ValueError("hash collision with original or authored member")
            for step in range(hn):
                i = (_hash(name,0)+step) & (hn-1)
                if hashes[i][4] in (EMPTY,DELETED):
                    hashes[i] = (*hashes12,0,0,len(blocks))
                    break
            else:
                raise ValueError("no open hash slot")
            active.add(hashes12)
            blocks.append(row)
        else:
            blocks[index] = row
        out.extend(value)
    hpos = len(out)-base
    out.extend(_encrypt(b"".join(struct.pack("<IIHHI",*r) for r in hashes),_hash("(hash table)",3)))
    bpos = len(out)-base
    out.extend(_encrypt(b"".join(struct.pack("<IIII",*r) for r in blocks),_hash("(block table)",3)))
    struct.pack_into("<I",out,base+8,len(out)-base)
    struct.pack_into("<II",out,base+16,hpos,bpos)
    struct.pack_into("<I",out,base+28,len(blocks))
    if (out[:base] != data[:base] or out[base+32:len(data)] != data[base+32:]
            or any(row != hashes[i] for i,row in enumerate(archive.hashes) if row[4] not in (EMPTY,DELETED))
            or any(row != blocks[i] for i,row in enumerate(archive.blocks) if i not in (list_idx,imp_idx))):
        raise ValueError("original archive member moved or changed")
    payload=bytes(out)
    return payload, {"baseSha256":digest(data),"mapSha256":digest(payload),
                     "members":[{"path":n,"sha256":digest(v),"bytes":len(v),"added":i is None}
                                for n,v,i in entries]}
