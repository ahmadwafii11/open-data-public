#!/usr/bin/env python3
"""Periksa label `catalog` terhadap idx_catalog_tags.json.

  - GAGAL (exit 1): label ganda di file referensi (tanpa membedakan huruf besar/kecil).
  - PERINGATAN: label di catalog yang belum diklasifikasikan di file referensi
    (ditambahkan ke referensi, atau biarkan jika memang bukan indeks).

Pemakaian (dari root repositori):
  python3 scripts/check_catalog.py            # peringatan tidak menggagalkan
  python3 scripts/check_catalog.py --strict   # peringatan juga menggagalkan
"""
import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "data" / "finance"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    tags = json.loads((ROOT / "idx_catalog_tags.json").read_text(encoding="utf-8"))["tags"]
    stocks = json.loads((ROOT / "idx_stocks.json").read_text(encoding="utf-8"))["stocks"]

    dupes = [t for t, n in Counter(x["tag"].strip().upper() for x in tags).items() if n > 1]
    if dupes:
        print("GAGAL: label ganda di idx_catalog_tags.json:", ", ".join(sorted(dupes)))
        sys.exit(1)

    known = {x["tag"].strip().upper() for x in tags}
    unknown: dict[str, list[str]] = {}
    for s in stocks:
        for c in s.get("catalog", []):
            if c.strip().upper() not in known:
                unknown.setdefault(c.strip(), []).append(s["code"])

    if unknown:
        print(f"PERINGATAN: {len(unknown)} label belum diklasifikasikan:")
        for tag, codes in sorted(unknown.items()):
            print(f"  - {tag!r} (dipakai: {', '.join(codes)})")
        sys.exit(1 if args.strict else 0)
    print("OK: semua label catalog sudah diklasifikasikan.")


if __name__ == "__main__":
    main()