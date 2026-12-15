#!/usr/bin/env python3
"""Konversi idx_stocks.json dari format v2 ke v3.

Perubahan v3: field `indices` dihapus. Keanggotaan indeks kini hanya ditulis di
`catalog`; jenis tiap label didefinisikan di idx_catalog_tags.json.

Yang dilakukan skrip ini, per saham:
  - kode di `indices` yang belum ada di `catalog` DITAMBAHKAN ke `catalog`
    (tanpa membedakan huruf besar/kecil), lalu `indices` dihapus;
  - kode lama `COMPOSITE` diganti `IHSG` (ejaan IDX);
  - `schema_version` menjadi 3.

Pemakaian:
  python3 scripts/migrate_idx_stocks_v2_to_v3.py data/finance/idx_stocks.json            # ubah di tempat (cadangan: .v2.bak)
  python3 scripts/migrate_idx_stocks_v2_to_v3.py data/finance/idx_stocks.json --dry-run  # hanya tampilkan laporan
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

RENAME = {"COMPOSITE": "IHSG"}
ORDER = ["code", "name", "short_name", "aliases", "isin", "exchange", "currency", "provider_symbols",
         "sector", "sub_sector", "listing_board", "listing_date", "delisting_date", "address", "emails",
         "website", "catalog", "status", "verified_at", "sources", "updated_at"]


def convert(data: dict) -> list[str]:
    """Ubah `data` di tempat; kembalikan baris laporan."""
    version = data.get("schema_version")
    if version != 2:
        sys.exit(f"schema_version = {version!r}; skrip ini hanya untuk file versi 2.")

    report = []
    for stock in data.get("stocks", []):
        old = stock.pop("indices", [])
        catalog = list(stock.get("catalog", []))
        have = {c.strip().upper() for c in catalog}
        added = []
        for code in old:
            code = RENAME.get(code.strip().upper(), code.strip())
            if code and code.upper() not in have:
                catalog.append(code)
                have.add(code.upper())
                added.append(code)
        if catalog:
            stock["catalog"] = catalog
        report.append(f'{stock.get("code", "?"):6} indices lama: {len(old):2} | ditambahkan ke catalog: {added or "-"}')
        # urutan field yang rapi; field tak dikenal tetap dipertahankan di akhir
        ordered = {k: stock[k] for k in ORDER if k in stock}
        ordered.update({k: v for k, v in stock.items() if k not in ordered})
        stock.clear()
        stock.update(ordered)

    data["schema_version"] = 3
    return report


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", type=Path)
    ap.add_argument("-o", "--output", type=Path, help="tulis ke file lain (default: ubah di tempat)")
    ap.add_argument("--dry-run", action="store_true", help="hanya tampilkan laporan, tidak menulis")
    args = ap.parse_args()

    data = json.loads(args.path.read_text(encoding="utf-8"))
    for line in convert(data):
        print(line)
    if args.dry_run:
        print("(dry-run: tidak ada file yang diubah)")
        return

    target = args.output or args.path
    if target == args.path:
        backup = args.path.with_suffix(args.path.suffix + ".v2.bak")
        shutil.copy2(args.path, backup)
        print(f"cadangan: {backup}")
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"ditulis: {target}")


if __name__ == "__main__":
    main()