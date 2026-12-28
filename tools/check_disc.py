#!/usr/bin/env python3
"""Check a dump of MGS HD Collection disc 1 (Xbox 360) and copy out the five game programs.

    python check_disc.py "D:/path/to/disc1.iso"      (or an extracted folder)

The dump is only ever read. The programs are written to ./mgs-hd-programs.
"""
import hashlib, struct, sys
from pathlib import Path

# SHA-256 of the revision other people have already recompiled
# (title 4B4E0840, media 34C740C3, version 0.0.0.4).
KNOWN = {
    "default.xex": "c827e420d7a0d6b662418e57dc5842dfdf79743335f1596374c58619c4856911",
    "mgs2.xex": "f0c87b56e5699a9a23fa69011afc0d1705735daa546c2f956e47f4163292aaec",
    "mgs3.xex": "c583d7273d8cc93036423f593d299b5620323462b8e03aa5d2dbcba8c1ab465d",
    "mgs3/mg1.xex": "7943a771deb9439cecfd1014c8569c7b867a18c927839f39e34a0753d70508e9",
    "mgs3/mg2.xex": "3cd44077a73789aba03afe4082656592d66e7cabd42bd4202316da8eec453090",
}
SECTOR = 2048
MAGIC = b"MICROSOFT*XBOX*MEDIA"
PARTITIONS = (0, 0xFB20, 0x20600, 0x2080000, 0xFD90000)


class Iso:
    def __init__(self, path):
        self.f = open(path, "rb")
        for base in PARTITIONS:
            head = self.at(base + 32 * SECTOR, 28)
            if head[:20] == MAGIC:
                self.base = base
                self.root = struct.unpack_from("<II", head, 20)
                return
        raise ValueError("this is not an Xbox 360 disc image")

    def at(self, offset, size):
        self.f.seek(offset)
        return self.f.read(size)

    def entries(self, sector, size):
        table, todo, seen, out = self.at(self.base + sector * SECTOR, size), [0], set(), {}
        while todo:
            pos = todo.pop()
            if pos in seen or pos + 14 > len(table):
                continue
            seen.add(pos)
            left, right, start, length, _, n = struct.unpack_from("<HHIIBB", table, pos)
            if left == 0xFFFF:  # padding up to the next sector
                if pos % SECTOR:
                    todo.append((pos // SECTOR + 1) * SECTOR)
                continue
            out[table[pos + 14:pos + 14 + n].decode("latin-1").lower()] = (start, length)
            todo += [c * 4 for c in (left, right) if c]
        return out

    def read(self, name):
        where = self.root
        for part in name.split("/"):
            where = self.entries(*where).get(part)
            if where is None:
                return None
        return self.at(self.base + where[0] * SECTOR, where[1])


class Folder:
    def __init__(self, path):
        self.files = {p.relative_to(path).as_posix().lower(): p
                      for p in path.rglob("*") if p.suffix.lower() == ".xex"}

    def read(self, name):
        path = self.files.get(name)
        return path.read_bytes() if path else None


def main():
    args, wanted = sys.argv[1:], KNOWN
    if len(args) == 3 and args[0] == "--only":
        wanted, args = {args[1]: KNOWN[args[1]]}, args[2:]
    if len(args) != 1:
        sys.exit(__doc__)
    source = Path(args[0])
    if not source.exists():
        sys.exit(f"Not found: {source}")
    try:
        disc = Folder(source) if source.is_dir() else Iso(source)
    except ValueError as error:
        sys.exit(f"{source.name}: {error}")
    out, good = Path("mgs-hd-programs"), 0
    for name, expected in wanted.items():
        data = disc.read(name)
        if data is None:
            print(f"MISSING    {name}")
            continue
        digest = hashlib.sha256(data).hexdigest()
        match = digest == expected
        good += match
        print(f"{'MATCH' if match else 'DIFFERENT'}  {name}  {len(data):,} bytes" + ("" if match else f"  {digest}"))
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    print(f"\n{good} of {len(wanted)} programs match the known revision.")
    return 0 if good == len(wanted) else 1


if __name__ == "__main__":
    sys.exit(main())
