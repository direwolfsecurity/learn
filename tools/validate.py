"""Check every pack, and that catalog.json is up to date.

    python tools/validate.py            # check (CI runs this)
    python tools/validate.py --write    # also rewrite catalog.json
    python tools/validate.py --show pcap-arp-basics
                                        # read a PCAP exercise's questions with example values

Exit code 0 = all good, 1 = something to fix (listed).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from packs import ROOT, catalog_text, check_all, load_json  # noqa: E402
from pcap import sample  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--write", action="store_true", help="rewrite catalog.json from the packs")
    parser.add_argument("--root", type=Path, default=ROOT, help="repo folder (for tests)")
    parser.add_argument("--show", metavar="PACK", help="print a PCAP exercise's questions with example values")
    args = parser.parse_args()

    if args.show:
        doc = load_json(args.root / "packs" / args.show / "exercise.json")
        print(sample(doc))
        return 0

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
