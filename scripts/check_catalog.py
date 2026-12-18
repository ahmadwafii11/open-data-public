#!/usr/bin/env python3
"""Periksa label `catalog` terhadap idx_catalog_tags.json.

  - GAGAL (exit 1): label ganda di file referensi (tanpa membedakan huruf besar/kecil),
    atau `kind` di luar daftar yang dikenal skema (index, sector, board, sub_sector,
    industry, sub_industry, feature, other).
  - PERINGATAN: label di catalog yang belum diklasifikasikan di file referensi
    (ditambahkan ke referensi, atau biarkan jika memang bukan indeks).
  - RINGKASAN: jumlah label per `kind` di file referensi.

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
KINDS = ["index", "sector", "board", "sub_sector", "industry", "sub_industry", "feature", "other"]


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

    bad = [(x["tag"], x.get("kind")) for x in tags if x.get("kind") not in KINDS]
    if bad:
        print("GAGAL: kind tidak dikenal di idx_catalog_tags.json:")
        for tag, kind in bad:
            print(f"  - {tag!r}: {kind!r}")
        print("  kind yang valid:", ", ".join(KINDS))
        sys.exit(1)

    per_kind = Counter(x["kind"] for x in tags)
    print("Label per kind:", ", ".join(f"{k}={per_kind[k]}" for k in KINDS if per_kind[k]))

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