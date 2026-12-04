"""Check every pack, and that catalog.json is up to date.

    python tools/validate.py            # check (CI runs this)
    python tools/validate.py --write    # also rewrite catalog.json
    python tools/validate.py --show pcap-arp-basics
                                        # one real try of a PCAP exercise: frames, questions, answers
    python tools/validate.py --show pcap-arp-basics --seed 7 --out try7.pcap
                                        # another try, and save its capture for Wireshark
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
from packets import sample as packets_sample  # noqa: E402
from pcap import sample  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--write", action="store_true", help="rewrite catalog.json from the packs")
    parser.add_argument("--root", type=Path, default=ROOT, help="repo folder (for tests)")
    parser.add_argument("--show", metavar="PACK", help="make one try of a PCAP exercise or packet builder pack and print it")
    parser.add_argument("--seed", type=int, default=1, help="with --show: which try (any number)")
    parser.add_argument("--out", type=Path, help="with --show: also write the capture (.pcap) here")
    args = parser.parse_args()

    if args.show:
        builder = sorted((args.root / "packs").glob(f"packets/{args.show}/builder.json"))
        if builder:
            text = packets_sample(load_json(builder[0]), args.seed)
            print(text)
            return 1 if text.startswith("ERROR") else 0
        found = sorted((args.root / "packs").glob(f"*/{args.show}/exercise.json"))
        if not found:
            print(f"ERROR no PCAP or packet builder pack {args.show!r} "
                  f"(looked for packs/pcap/{args.show}/exercise.json and packs/packets/{args.show}/builder.json)")
            return 1
        text = sample(load_json(found[0]), args.seed, args.out)
        print(text)
        return 1 if text.startswith("ERROR") else 0

    catalog, errors = check_all(args.root)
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
