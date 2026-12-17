"""Check every pack, and that catalog.json is up to date.

    python tools/validate.py            # check (CI runs this)
    python tools/validate.py --write    # also rewrite catalog.json
    python tools/validate.py --show pcap-arp-basics
                                        # one real try of a PCAP exercise: frames, questions, answers
    python tools/validate.py --show pcap-arp-basics --seed 7 --out try7.pcap
                                        # another try, and save its capture for Wireshark
    python tools/validate.py --show netmap-team-network --seed 3
                                        # one try of a network map: addresses, questions, answers
    python tools/validate.py --facts netmap-team-network
                                        # every {fact} a read map's questions can use
    python tools/validate.py --show packets-tcp-handshake --seed 3
                                        # one try of a packet builder pack, answers included

Exit code 0 = all good, 1 = something to fix (listed).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from packs import ROOT, catalog_text, check_all, load_json  # noqa: E402
from netmap import facts as map_facts  # noqa: E402
from netmap import sample as map_sample  # noqa: E402
from packets import sample as packets_sample  # noqa: E402
from pcap import sample  # noqa: E402

import json  # noqa: E402

from paths_reader import check_path  # noqa: E402


def check_paths(root: Path) -> list[str]:
    """Check every path in paths/ with ForgeRange's own path rules (a copy of
    its reader lives in tools/paths_reader.py), so a path that passes here loads
    in ForgeRange. Catches things like a changelog note over 300 characters
    before they reach a teacher's ForgeRange. Returns a flat list of problems."""
    base = root / "paths"
    if not base.is_dir():
        return []
    problems: list[str] = []
    for folder in sorted(p for p in base.iterdir() if p.is_dir()):
        manifest = folder / "path.json"
        if not manifest.is_file():
            continue  # a folder of notes, not a path
        files = {item.name: item.read_bytes() for item in folder.iterdir() if item.is_file()}
        try:
            meta = json.loads(manifest.read_text(encoding="utf-8"))
        except ValueError as error:
            problems.append(f"paths/{folder.name}/path.json: not readable JSON ({error})")
            continue
        problems.extend(check_path(meta, folder.name, files).errors)
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--write", action="store_true", help="rewrite catalog.json from the packs")
    parser.add_argument("--root", type=Path, default=ROOT, help="repo folder (for tests)")
    parser.add_argument("--show", metavar="PACK", help="make one try of a PCAP exercise, network map or packet builder pack and print it")
    parser.add_argument("--facts", metavar="PACK", help="list every fact a network map's questions can use")
    parser.add_argument("--seed", type=int, default=1, help="with --show: which try (any number)")
    parser.add_argument("--out", type=Path, help="with --show: also write the capture (.pcap) here")
    args = parser.parse_args()

    if args.facts or (args.show and (args.root / "packs" / "netmap" / args.show / "map.json").is_file()):
        found = args.root / "packs" / "netmap" / (args.facts or args.show) / "map.json"
        if not found.is_file():
            print(f"ERROR no network map {args.facts!r} (looked for {found})")
            return 1
        doc = load_json(found)
        text = map_facts(doc, args.seed) if args.facts else map_sample(doc, args.seed)
        print(text)
        return 1 if text.startswith("ERROR") else 0

    if args.show and (args.root / "packs" / "packets" / args.show / "builder.json").is_file():
        text = packets_sample(load_json(args.root / "packs" / "packets" / args.show / "builder.json"), args.seed)
        print(text)
        return 1 if text.startswith("ERROR") else 0

    if args.show:
        found = sorted((args.root / "packs").glob(f"*/{args.show}/exercise.json"))
        if not found:
            print(f"ERROR no PCAP pack {args.show!r} (looked for packs/*/{args.show}/exercise.json)")
            return 1
        text = sample(load_json(found[0]), args.seed, args.out)
        print(text)
        return 1 if text.startswith("ERROR") else 0

    catalog, errors = check_all(args.root)
    errors = list(errors) + check_paths(args.root)
    for error in errors:
        print(f"ERROR {error}")
    if errors:
        print(f"{len(errors)} problem(s). Nothing written.")
        return 1

    catalog_file = args.root / "catalog.json"
    wanted = catalog_text(catalog)
    if args.write:
        catalog_file.write_text(wanted, encoding="utf-8")
        print(f"OK: {len(catalog['packs'])} pack(s), catalog.json written.")
        return 0
    current = catalog_file.read_text(encoding="utf-8") if catalog_file.is_file() else ""
    if current != wanted:
        print("ERROR catalog.json is out of date. Run: python tools/validate.py --write")
        return 1
    print(f"OK: {len(catalog['packs'])} pack(s), catalog.json up to date.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
