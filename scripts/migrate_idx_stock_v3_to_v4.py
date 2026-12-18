#!/usr/bin/env python3
"""Konversi idx_stocks.json dari format v3 ke v4.

Perubahan v4: menambah field opsional `industry`, `sub_industry`, dan `underwriter`.
Tidak ada field yang dihapus atau diubah, jadi data lama tetap valid.

Yang dilakukan skrip ini, per saham:
  - field baru TIDAK diisi (nilainya tidak bisa ditebak; isi dari sumber);
  - urutan field dirapikan mengikuti skema (field tak dikenal tetap di akhir);
  - `schema_version` menjadi 4.

Pemakaian:
  python3 scripts/migrate_idx_stocks_v3_to_v4.py data/finance/idx_stocks.json            # ubah di tempat (cadangan: .v3.bak)
  python3 scripts/migrate_idx_stocks_v3_to_v4.py data/finance/idx_stocks.json --dry-run  # hanya tampilkan laporan
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

ORDER = ["code", "name", "short_name", "aliases", "isin", "exchange", "currency", "provider_symbols",
         "sector", "sub_sector", "industry", "sub_industry", "listing_board", "listing_date",
         "delisting_date", "address", "emails", "website", "catalog", "underwriter", "status",
         "verified_at", "sources", "updated_at"]
NEW_FIELDS = ["industry", "sub_industry", "underwriter"]


def convert(data: dict) -> list[str]:
    """Ubah `data` di tempat; kembalikan baris laporan."""
    version = data.get("schema_version")
    if version != 3:
        sys.exit(f"schema_version = {version!r}; skrip ini hanya untuk file versi 3.")

    report = []
    for stock in data.get("stocks", []):
        missing = [f for f in NEW_FIELDS if f not in stock]
        report.append(f'{stock.get("code", "?"):6} field baru belum diisi: {missing or "-"}')
        ordered = {k: stock[k] for k in ORDER if k in stock}
        ordered.update({k: v for k, v in stock.items() if k not in ordered})
        stock.clear()
        stock.update(ordered)

    data["schema_version"] = 4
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
        backup = args.path.with_suffix(args.path.suffix + ".v3.bak")
        shutil.copy2(args.path, backup)
        print(f"cadangan: {backup}")
    target.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"ditulis: {target}")


if __name__ == "__main__":
    main()