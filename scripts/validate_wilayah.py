#!/usr/bin/env python3
"""Validasi struktur dan konsistensi data wilayah administratif.

Pemakaian:
    python scripts/validate_wilayah.py [path/ke/file.json] [--gaps]

Kode keluar 0 jika tidak ada ERROR, 1 jika ada ERROR.
WARN tidak menggagalkan validasi, tetapi perlu dicek manual.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

DEFAULT_PATH = (
    Path(__file__).resolve().parent.parent
    / "data" / "kode_desa_kelurahan_kemendagri_2022" / "jatim_wilayah.json"
)
JENIS_DIGIT = {"Kelurahan": "1", "Desa": "2"}
RE_KAB = re.compile(r"^\d{2}\.\d{2}$")
RE_KEC = re.compile(r"^\d{2}\.\d{2}\.\d{2}$")
RE_DESA = re.compile(r"^\d{2}\.\d{2}\.\d{2}\.[12]\d{3}$")


def check_name(name, where, warn):
    """Periksa anomali penulisan nama. Mengembalikan False jika nama kosong."""
    if not isinstance(name, str) or not name.strip():
        return False
    if name != name.strip() or "  " in name:
        warn(f"{where}: spasi berlebih pada {name!r}")
    if re.search(r"[a-z][A-Z]", name):
        warn(f"{where}: huruf kapital di tengah kata pada {name!r} (kurang spasi / salah ketik?)")
    if re.search(r"\s[-\u2013]\s", name):
        warn(f"{where}: spasi di sekitar tanda hubung pada {name!r}")
    return True


def validate(data, gaps=False):
    errors, warnings = [], []
    err, warn = errors.append, warnings.append
    codes = Counter()
    stats = Counter()

    prov = data.get("kode_provinsi")
    if not isinstance(prov, str) or not re.fullmatch(r"\d{2}", prov or ""):
        err(f"kode_provinsi tidak valid: {prov!r}")
    check_name(data.get("nama_provinsi"), "provinsi", warn) or err("nama_provinsi kosong")

    for kab in data.get("kabupaten_kota", []):
        kk = kab.get("kode_kabkota", "")
        stats["kabkota"] += 1
        codes[kk] += 1
        if not RE_KAB.match(kk) or not kk.startswith(f"{prov}."):
            err(f"kab/kota {kk!r}: kode tidak valid atau prefix bukan {prov}")
        check_name(kab.get("nama_kabkota"), f"kab/kota {kk}", warn) or err(f"kab/kota {kk}: nama kosong")

        kec_names = Counter()
        for kec in kab.get("kecamatan", []):
            kc = kec.get("kode_kecamatan", "")
            nk = kec.get("nama_kecamatan")
            stats["kecamatan"] += 1
            codes[kc] += 1
            if not RE_KEC.match(kc) or not kc.startswith(f"{kk}."):
                err(f"kecamatan {kc!r} ({nk}): kode tidak valid atau prefix bukan {kk}")
            if check_name(nk, f"kecamatan {kc}", warn):
                kec_names[nk] += 1
            else:
                err(f"kecamatan {kc}: nama kosong")

            desa_names = Counter()
            seq = []
            for d in kec.get("desa_kelurahan", []):
                dc = d.get("kode_wilayah", "")
                nd = d.get("nama_desakel")
                jenis = d.get("jenis_wilayah")
                stats["desa_kelurahan"] += 1
                codes[dc] += 1
                if not RE_DESA.match(dc):
                    err(f"{dc!r} ({nd}): format kode_wilayah tidak valid")
                elif not dc.startswith(f"{kc}."):
                    err(f"{dc} ({nd}): prefix tidak cocok dengan kecamatan {kc} ({nk})")
                if jenis not in JENIS_DIGIT:
                    err(f"{dc} ({nd}): jenis_wilayah tidak valid: {jenis!r}")
                elif RE_DESA.match(dc) and dc.split(".")[-1][0] != JENIS_DIGIT[jenis]:
                    err(f"{dc} ({nd}): jenis_wilayah {jenis!r} tidak cocok dengan digit kode")
                if check_name(nd, dc, warn):
                    desa_names[nd] += 1
                else:
                    err(f"{dc}: nama kosong")
                if RE_DESA.match(dc):
                    last = dc.split(".")[-1]
                    seq.append(int(last[1:]))

            for name, n in desa_names.items():
                if n > 1:
                    warn(f"kecamatan {kc} ({nk}): nama desa/kelurahan ganda {name!r} x{n}")
            if gaps and seq:
                # NNN adalah satu urutan per kecamatan (kelurahan dan desa berbagi nomor)
                missing = sorted(set(range(1, max(seq) + 1)) - set(seq))
                if missing:
                    warn(f"kecamatan {kc} ({nk}): celah nomor urut, hilang {missing}")

        for name, n in kec_names.items():
            if n > 1:
                err(f"kab/kota {kk}: nama kecamatan ganda {name!r} x{n}")

    for code, n in codes.items():
        if n > 1:
            err(f"kode ganda: {code!r} muncul {n} kali")

    return errors, warnings, stats


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path", nargs="?", default=str(DEFAULT_PATH))
    ap.add_argument("--gaps", action="store_true", help="periksa celah nomor urut desa/kelurahan")
    args = ap.parse_args()

    try:
        data = json.loads(Path(args.path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        print(f"ERROR berkas tidak ditemukan: {args.path}")
        return 1
    except json.JSONDecodeError as e:
        print(f"ERROR sintaks JSON: {e}")
        return 1

    errors, warnings, stats = validate(data, gaps=args.gaps)
    for m in errors:
        print(f"ERROR {m}")
    for m in warnings:
        print(f"WARN  {m}")
    print(
        f"\n{stats['kabkota']} kab/kota, {stats['kecamatan']} kecamatan, "
        f"{stats['desa_kelurahan']} desa/kelurahan | "
        f"{len(errors)} error, {len(warnings)} peringatan"
    )
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())