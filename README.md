# Open Data Public

Kumpulan dataset terbuka (open data) yang dikelola secara publik. Saat ini isinya:

- **Data keuangan pasar modal Indonesia**, yang juga menjadi sumber data awal untuk aplikasi desktop **Orbit Finance**: metadata saham, klasifikasi label katalog, dan aksi korporasi.
- **Kode wilayah desa/kelurahan Provinsi Jawa Timur** berdasarkan Kepmendagri No. 100.1.1-6117 Tahun 2022.

> **Status: dalam pengembangan.** Cakupan data masih terbatas dan belum semua record diverifikasi terhadap sumber resminya. Baca bagian [Kualitas data](#kualitas-data) sebelum memakainya.

## Daftar isi

- [Dataset](#dataset)
- [Struktur repositori](#struktur-repositori)
- [Format data: `idx_stocks.json`](#format-data-idx_stocksjson)
- [Format data: `idx_corporate_actions.json`](#format-data-idx_corporate_actionsjson)
- [Format data: `jatim_wilayah.json`](#format-data-jatim_wilayahjson)
- [Cara memakai](#cara-memakai)
- [Validasi](#validasi)
- [Kualitas data](#kualitas-data)
- [Kontribusi](#kontribusi)
- [Lisensi](#lisensi)
- [Disclaimer](#disclaimer)

## Dataset

| Dataset | File | Isi | Skema |
|---|---|---|---|
| IDX Stocks | [`data/finance/idx_stocks.json`](data/finance/idx_stocks.json) | Metadata saham yang tercatat di Bursa Efek Indonesia (BEI/IDX) | [`schemas/idx_stocks.schema.json`](schemas/idx_stocks.schema.json) |
| IDX Catalog Tags | [`data/finance/idx_catalog_tags.json`](data/finance/idx_catalog_tags.json) | Klasifikasi label `catalog`: mana yang indeks, sektor, papan, sub-sektor, industri, sub-industri, atau fitur perdagangan | [`schemas/idx_catalog_tags.schema.json`](schemas/idx_catalog_tags.schema.json) |
| IDX Corporate Actions | [`data/finance/idx_corporate_actions.json`](data/finance/idx_corporate_actions.json) | Aksi korporasi saham: dividen tunai, stock split, reverse split, right issue, waran, saham bonus, tender offer, dan RUPS | [`schemas/idx_corporate_actions.schema.json`](schemas/idx_corporate_actions.schema.json) |
| Wilayah Jawa Timur (Kemendagri 2022) | [`data/kode_desa_kelurahan_kemendagri_2022/jatim_wilayah.json`](data/kode_desa_kelurahan_kemendagri_2022/jatim_wilayah.json) | Hierarki kabupaten/kota → kecamatan → desa/kelurahan Provinsi Jawa Timur, merujuk Keputusan Menteri Dalam Negeri No. 100.1.1-6117 Tahun 2022 | [`schemas/jatim_wilayah.schema.json`](schemas/jatim_wilayah.schema.json) |

Untuk `idx_stocks.json` dan `idx_corporate_actions.json`, jumlah record ada di field `total` di dalam file. Berkas `jatim_wilayah.json` tidak memakai field tersebut; hitung jumlahnya dengan [contoh jq](#cara-memakai).

## Struktur repositori

```
open-data-public/
├── README.md
├── LICENSE
├── data/
│   ├── finance/
│   │   ├── idx_stocks.json                    # dataset saham IDX
│   │   ├── idx_catalog_tags.json              # klasifikasi label catalog
│   │   └── idx_corporate_actions.json         # dataset aksi korporasi IDX
│   └── kode_desa_kelurahan_kemendagri_2022/
│       └── jatim_wilayah.json                 # dataset wilayah Jawa Timur
├── schemas/
│   ├── idx_stocks.schema.json                 # JSON Schema for data/finance/idx_stocks.json
│   ├── idx_catalog_tags.schema.json           # JSON Schema for data/finance/idx_catalog_tags.json
│   ├── idx_corporate_actions.schema.json      # JSON Schema for data/finance/idx_corporate_actions.json
│   └── jatim_wilayah.schema.json              # JSON Schema for kode_desa_kelurahan_kemendagri_2022/jatim_wilayah.json
└── scripts/
    ├── check_catalog.py                       # periksa label catalog yang belum diklasifikasikan
    ├── migrate_idx_stocks_v2_to_v3.py         # konversi file versi 2 ke versi 3
    ├── migrate_idx_stocks_v3_to_v4.py         # konversi file versi 3 ke versi 4
    └── validate_wilayah.py                    # pemeriksaan lintas-field untuk data wilayah
```

## Format data: `idx_stocks.json`

> **Cakupan saat ini:** 65 saham (64 di sektor Keuangan, 1 di sektor Energi). Perbarui bagian ini setiap menambah data.

### Struktur file

```json
{
  "$schema": "../../schemas/idx_stocks.schema.json",
  "schema_version": 4,
  "total": 65,
  "stocks": [ ... ]
}
```

| Field | Tipe | Keterangan |
|---|---|---|
| `$schema` | string | Lokasi JSON Schema. Membuat editor seperti VS Code memberi validasi dan autocomplete otomatis. |
| `schema_version` | integer | Versi format data. Naik hanya jika ada perubahan yang tidak kompatibel. Saat ini harus bernilai `4`. |
| `total` | integer | Jumlah record di `stocks` (pemeriksaan integritas). Skema hanya memastikan nilainya bilangan bulat ≥ 0; kecocokannya dengan jumlah record diperiksa [terpisah](#validasi). |
| `stocks` | array | Daftar saham. |

### Field per saham

Kolom **Wajib** menunjukkan field yang harus ada. Field opsional yang nilainya tidak diketahui **dihilangkan**, bukan diisi string kosong, `null`, atau array kosong. Skema tidak menolak array kosong maupun string kosong, jadi aturan ini bergantung pada kontributor. Field yang tidak tercantum di tabel ini **ditolak** oleh skema.

| Field | Tipe | Wajib | Keterangan | Contoh |
|---|---|:---:|---|---|
| `code` | string | ✅ | Kode saham di bursa: huruf besar dan/atau angka, 1–10 karakter. Harus unik. | `BBCA` |
| `name` | string | ✅ | Nama resmi perusahaan. | `PT Bank Central Asia Tbk` |
| `short_name` | string | | Nama pendek untuk tampilan. | `Bank Central Asia` |
| `aliases` | string[] | | Nama lain atau singkatan, berguna untuk pencarian. Tanpa duplikat. | `["BCA"]` |
| `exchange` | string | ✅ | Kode bursa. Di dataset ini selalu `IDX`. | `IDX` |
| `currency` | string | ✅ | Mata uang perdagangan (ISO 4217). Di dataset ini selalu `IDR`. | `IDR` |
| `isin` | string | | Kode ISIN 12 karakter: dua huruf, sembilan huruf/angka, satu angka. | |
| `provider_symbols` | object | | Pemetaan penyedia data → simbol di penyedia tersebut. Nama penyedia huruf kecil, angka, atau garis bawah. | `{"yahoo": "BBCA.JK"}` |
| `sector` | object | ✅ | Sektor: `code` (huruf besar, diawali `IDX`) dan `name`. Lihat [daftar sektor](#kode-sektor). | `{"code": "IDXFINANCE", "name": "Keuangan"}` |
| `sub_sector` | string | | Sub-sektor. | `Bank` |
| `industry` | string | | Industri. | `Bank` |
| `sub_industry` | string | | Sub-industri. | `Bank` |
| `listing_board` | string | | Papan pencatatan, ditulis seperti di sumber. Nilainya belum diseragamkan oleh skema. Nilai yang lazim: `Papan Utama`, `Papan Pengembangan`. | `Papan Utama` |
| `listing_date` | date | | Tanggal pencatatan perdana. | `2000-05-31` |
| `delisting_date` | date | ⚠️ | **Wajib** jika `status` = `delisted`. | |
| `address` | object | | `street`, `city`, `province`, `postal_code`, `country` (ISO 3166-1 alpha-2, dua huruf besar). Semua sub-field opsional. | |
| `emails` | string[] | | Alamat email kontak perusahaan, misalnya hubungan investor. Format dasar `nama@domain.tld`, tanpa duplikat. | `["investor_relations@bca.co.id"]` |
| `website` | string | | URL situs resmi, harus diawali `http://` atau `https://`. | `https://www.bca.co.id` |
| `catalog` | string[] | | Label katalog dari sumber, **apa adanya** (disalin dari IDX). Isinya campuran: sub-sektor, industri, papan, indeks, fitur perdagangan, dan label ESG. Tanpa duplikat. Ini **satu-satunya sumber keanggotaan indeks**; jenis tiap label didefinisikan di [`idx_catalog_tags.json`](#label-katalog-idx_catalog_tagsjson). | `["Bank", "LQ45", "IHSG"]` |
| `underwriter` | string[] | | Daftar *underwriter* (penjamin emisi efek): pihak (individu, perusahaan sekuritas, atau lembaga keuangan) yang menilai, menanggung, atau menjamin risiko finansial dalam transaksi. Di pasar modal Indonesia dikenal sebagai penjamin emisi efek. Tanpa duplikat. | `["PT. Bahana Securities"]` |
| `status` | string | ✅ | `active`, `suspended`, atau `delisted`. | `active` |
| `verified_at` | date | | Tanggal terakhir record dicocokkan dengan sumber resmi. **Ada = terverifikasi; tidak ada = belum diverifikasi.** | `2026-12-13` |
| `sources` | object[] | | Sumber data: `url` (wajib, `http`/`https`), `name`, `retrieved_at`. Sangat disarankan jika `verified_at` diisi. | |
| `updated_at` | date | ✅ | Tanggal terakhir record ini diubah. | `2026-12-13` |

**Catatan tentang keanggotaan indeks.** Indeks seperti LQ45, IDX30, dan IDX80 ditinjau secara berkala, sehingga isi `catalog` bisa kedaluwarsa. Anggap nilainya sebagai keadaan pada tanggal `updated_at`, bukan data historis.

### Konvensi

- Encoding **UTF-8**, indentasi 2 spasi.
- Tanggal memakai format ISO 8601: `YYYY-MM-DD`. Satu-satunya pengecualian adalah `tanggal peluncuran` di [`idx_catalog_tags.json`](#label-katalog-idx_catalog_tagsjson), yang memakai `DD-MM-YYYY`.
- Nama field memakai `snake_case`; kode (`code`, kode indeks, kode sektor) memakai huruf besar. Pengecualian: field `tanggal peluncuran` di `idx_catalog_tags.json` memakai spasi, sesuai skema.
- Record diurutkan berdasarkan `code`.
- `code` bersifat unik di seluruh berkas.

### Label katalog (`idx_catalog_tags.json`)

`catalog` menyimpan label apa adanya dari sumber, termasuk yang bukan indeks (mis. "Day Trade"). Untuk mengetahui jenis tiap label, ada satu file referensi yang mencatatnya **sekali saja**, tidak per saham:

```json
{
  "$schema": "../../schemas/idx_catalog_tags.schema.json",
  "schema_version": 3,
  "tags": [
    { "tag": "LQ45", "kind": "index" },
    { "tag": "IDXQ30", "kind": "index", "name": "Indeks Quality30 (IDXQ30)", "tanggal peluncuran": "10-08-2020" },
    { "tag": "Bank", "kind": "sub_sector" },
    { "tag": "Bank", "kind": "industry" },
    { "tag": "Day Trade", "kind": "feature" }
  ]
}
```

`schema_version` file ini (saat ini `3`) dihitung terpisah dari `idx_stocks.json` (saat ini `4`).

Setiap item di `tags` memiliki field berikut (field lain ditolak oleh skema):

| Field | Wajib | Keterangan |
|---|:---:|---|
| `tag` | ✅ | Label persis seperti di sumber. Pencocokan tidak membedakan huruf besar/kecil. |
| `kind` | ✅ | Jenis label; lihat tabel di bawah. |
| `name` | | Nama tampilan. Jika dihilangkan, dipakai label itu sendiri. |
| `tanggal peluncuran` | | Tanggal peluncuran indeks, papan, atau fitur perdagangan, format `DD-MM-YYYY` (berbeda dari field tanggal lain yang memakai ISO 8601). Nama field ini mengandung spasi dan harus ditulis persis seperti itu. Dihilangkan jika tidak diketahui. |
| `description` | | Deskripsi panjang. Dihilangkan jika tidak ada. |

| `kind` | Arti |
|---|---|
| `index` | Indeks pasar. **Hanya jenis ini yang dianggap keanggotaan indeks.** |
| `sector` | Kode sektor (misalnya `IDXFINANCE`, `IDXENERGY`), sudah tercermin di field `sector`. |
| `board` | Papan pencatatan, sudah tercermin di `listing_board`. |
| `sub_sector` | Sub-sektor, sudah tercermin di `sub_sector`. |
| `industry` | Industri, sudah tercermin di `industry`. |
| `sub_industry` | Sub-industri, sudah tercermin di `sub_industry`. |
| `feature` | Fitur perdagangan (mis. `Day Trade`, `DES`, `Syariah`, `HSC`, `DBX`). |
| `other` | Tag lainnya (mis. `TRADINGLIMIT`). |

Aturan:

- Pencocokan label **tidak membedakan huruf besar/kecil** ("Investor33" = "INVESTOR33"). Kode indeks yang dihasilkan selalu huruf besar.
- **Satu label boleh punya lebih dari satu `kind`.** Contohnya `Bank` tercatat sebagai `sub_sector`, `industry`, dan `sub_industry`; `Batu Bara` sebagai `industry` dan `sub_industry`. Itu disengaja karena IDX memakai nama yang sama di beberapa tingkat klasifikasi. Yang tidak boleh adalah pasangan `tag` + `kind` yang sama muncul dua kali. Skema tidak bisa memeriksanya, jadi pemeriksaannya ada di [bagian validasi](#validasi). Keanggotaan indeks hanya dihitung dari entri ber-`kind` `index`.
- Label di `catalog` yang belum ada di file referensi tetap tersimpan, tetapi tidak dianggap indeks. Jalankan `python3 scripts/check_catalog.py` untuk melihat label mana yang belum diklasifikasikan.
- Klasifikasi dan nama tampilan dalam file ini **masih draf** dan perlu dicocokkan dengan sumber resmi IDX.

### Kode sektor

Kode sektor mengikuti penamaan indeks sektoral IDX. Daftar ini disusun dari pengetahuan umum dan **perlu dicocokkan dengan sumber resmi IDX** sebelum dijadikan acuan.

| Kode | Nama |
|---|---|
| `IDXENERGY` | Energi |
| `IDXBASIC` | Barang Baku |
| `IDXINDUST` | Perindustrian |
| `IDXNONCYC` | Barang Konsumen Primer |
| `IDXCYCLIC` | Barang Konsumen Non-Primer |
| `IDXHEALTH` | Kesehatan |
| `IDXFINANCE` | Keuangan |
| `IDXPROPERT` | Properti & Real Estat |
| `IDXTECHNO` | Teknologi |
| `IDXINFRA` | Infrastruktur |
| `IDXTRANS` | Transportasi & Logistik |

### Contoh record

Daftar `catalog` pada contoh ini dipersingkat; data aslinya lebih panjang.

```json
{
  "code": "BBCA",
  "name": "PT Bank Central Asia Tbk",
  "short_name": "Bank Central Asia",
  "aliases": ["BCA"],
  "exchange": "IDX",
  "currency": "IDR",
  "provider_symbols": { "yahoo": "BBCA.JK" },
  "sector": { "code": "IDXFINANCE", "name": "Keuangan" },
  "sub_sector": "Bank",
  "industry": "Bank",
  "sub_industry": "Bank",
  "listing_board": "Papan Utama",
  "listing_date": "2000-05-31",
  "address": {
    "street": "Menara BCA, Grand Indonesia, Jl. M.H. Thamrin No. 1",
    "city": "Jakarta Pusat",
    "province": "DKI Jakarta",
    "postal_code": "10310",
    "country": "ID"
  },
  "emails": ["investor_relations@bca.co.id"],
  "website": "https://www.bca.co.id",
  "catalog": ["Bank", "Day Trade", "Papan Utama", "IDXFINANCE", "LQ45", "IDX30", "IDX80", "IHSG"],
  "underwriter": ["PT. Danareksa Sekuritas", "PT. Bahana Securities"],
  "status": "active",
  "verified_at": "2026-12-13",
  "updated_at": "2026-12-13"
}
```

### Riwayat versi format

| Versi | Perubahan |
|---|---|
| 4 | Menambah field opsional `industry`, `sub_industry`, dan `underwriter`. Tidak ada field yang dihapus atau diubah. |
| 3 | Field `indices` dihapus: keanggotaan indeks kini hanya ditulis di `catalog` dan diklasifikasikan lewat `idx_catalog_tags.json`. Kode `COMPOSITE` menjadi `IHSG` (ejaan IDX). |
| 2 | Field `verified` (boolean) dihapus dan digantikan `verified_at` (tanggal). `email` (string) menjadi `emails` (array). Ditambahkan `catalog`. |
| 1 | Versi awal. |

`idx_catalog_tags.json` punya penomoran versi sendiri (saat ini `3`). Penambahan nilai `kind` (`industry` dan `sub_industry`) serta izin satu label punya beberapa `kind` bersifat kompatibel, jadi versinya tidak naik.

Memakai versi 3? Jalankan `python3 scripts/migrate_idx_stocks_v3_to_v4.py data/finance/idx_stocks.json` (cadangan `.v3.bak` dibuat otomatis; tambahkan `--dry-run` untuk hanya melihat laporan). Skrip hanya menaikkan `schema_version` ke `4` dan merapikan urutan field; field baru tidak diisi karena bersifat opsional. Mengubah `schema_version` secara manual juga cukup.

Memakai versi 2? Jalankan `python3 scripts/migrate_idx_stocks_v2_to_v3.py data/finance/idx_stocks.json` (cadangan dibuat otomatis; tambahkan `--dry-run` untuk hanya melihat laporan), lalu lanjutkan seperti pada versi 3 di atas.

Memakai versi 1? Ganti `"verified": true` menjadi `"verified_at": "<tanggal verifikasi>"`, hapus `"verified": false`, ubah `email` menjadi array `emails`, lalu naikkan `schema_version` ke 2 dan lanjutkan ke versi 3 dan 4 seperti di atas.

## Format data: `idx_corporate_actions.json`

Aksi korporasi saham IDX dalam satu berkas datar: satu record = satu aksi untuk satu saham. Delapan jenis aksi didukung: dividen tunai, stock split, reverse split, right issue, waran, saham bonus, tender offer, dan RUPS.

> **Cakupan saat ini:** contoh satu record per jenis (8 record), disalin dari tampilan aplikasi pihak ketiga dan **belum diverifikasi** terhadap pengumuman resmi. Perbarui bagian ini setiap menambah data.

### Struktur file

```json
{
  "$schema": "../../schemas/idx_corporate_actions.schema.json",
  "schema_version": 2,
  "total": 8,
  "actions": [ ... ]
}
```

| Field | Tipe | Wajib | Keterangan |
|---|---|:---:|---|
| `$schema` | string | | Lokasi JSON Schema, untuk validasi otomatis di editor. |
| `schema_version` | integer | ✅ | Versi format data. Saat ini harus bernilai `2`. |
| `total` | integer | | Jumlah record di `actions` (pemeriksaan integritas). Tidak diwajibkan skema; jika ada, kecocokannya diperiksa [terpisah](#validasi). |
| `actions` | array | ✅ | Daftar aksi korporasi. |

### Jenis aksi (`type`)

| `type` | Arti |
|---|---|
| `dividend` | Dividen tunai. |
| `stock_split` | Pemecahan saham (`ratio_new` > `ratio_old`). |
| `reverse_split` | Penggabungan saham (`ratio_new` < `ratio_old`). |
| `right_issue` | Penerbitan saham baru lewat HMETD (hak memesan efek terlebih dahulu). |
| `warrant` | Waran. |
| `bonus` | Saham bonus. |
| `tender_offer` | Penawaran tender. |
| `rups` | Rapat umum pemegang saham. |

### Field

Field di bawah ini hanya boleh dipakai pada jenis aksi yang tercantum. Memakai field di luar daftar jenisnya **ditolak** oleh skema (misalnya `amount` pada `stock_split`, atau `ratio_old` pada `dividend`). Field opsional yang tidak diketahui **dihilangkan**.

**Field umum (semua jenis)**

| Field | Tipe | Wajib | Keterangan |
|---|---|:---:|---|
| `code` | string | ✅ | Kode saham, 1–10 karakter huruf besar/angka. Harus ada di `idx_stocks.json` (diperiksa terpisah). |
| `type` | string | ✅ | Salah satu dari [delapan jenis](#jenis-aksi-type) di atas. |
| `verified_at` | date | | Tanggal terakhir record dicocokkan dengan sumber resmi. Tidak ada = belum diverifikasi. |
| `sources` | object[] | | Sumber data: `url` (wajib, `http`/`https`), `name`, `retrieved_at`. |
| `note` | string | | Catatan bebas, misalnya bagian data yang belum lengkap. |

**Field per jenis**

| Field | Tipe | Dipakai pada | Keterangan |
|---|---|---|---|
| `amount` | number > 0 | `dividend` | Dividen per saham sesuai yang diumumkan saat itu. **Jangan** disesuaikan untuk split yang terjadi sesudahnya. |
| `currency` | string | `dividend` | Kode mata uang tiga huruf; jika dihilangkan dianggap `IDR`. |
| `ratio_old` | integer ≥ 1 | `stock_split`, `reverse_split`, `bonus`, `right_issue` | Jumlah saham lama. Lihat [konvensi rasio](#konvensi-rasio-dan-faktor). |
| `ratio_new` | integer ≥ 1 | `stock_split`, `reverse_split`, `bonus`, `right_issue` | Jumlah saham baru: hasil split, saham bonus, atau HMETD. |
| `factor` | number > 0 | `stock_split`, `reverse_split`, `bonus`, `right_issue` | Pengali jumlah saham untuk penyesuaian harga. Kosong = dihitung dari rasio. |
| `price` | number > 0 | `right_issue`, `warrant`, `tender_offer` | `right_issue`: harga tebus per saham baru; `warrant`: harga pelaksanaan; `tender_offer`: harga penawaran. |
| `target_shares` | integer ≥ 1 | `tender_offer` | Jumlah saham yang ditawarkan untuk dibeli. |
| `target_percentage` | number (0, 100] | `tender_offer` | Persentase dari saham beredar. |
| `offer_start_date` | date | `tender_offer` | Awal masa penawaran. |
| `offer_end_date` | date | `tender_offer` | Akhir masa penawaran. Tidak boleh sebelum `offer_start_date`. |
| `meeting_date` | date | `rups` | Tanggal pelaksanaan rapat. |
| `meeting_time` | string | `rups` | Jam pelaksanaan, 24 jam `HH:MM`. |
| `timezone` | string | `rups` | `WIB`, `WITA`, atau `WIT`; zona waktu `meeting_time`. Kosong = `WIB`. |
| `eligible_date` | date | `rups` | Tanggal pencatatan pemegang saham yang berhak hadir dan memberi suara. |
| `venue` | string | `rups` | Alamat lengkap tempat pelaksanaan. |
| `agenda_summary` | string | `rups` | Ringkasan mata acara. |
| `cum_date` | date | `dividend`, `stock_split`, `reverse_split`, `bonus`, `right_issue` | Hari terakhir saham masih memberi hak (cum date). Harus sebelum `ex_date`. |
| `ex_date` | date | `dividend`, `stock_split`, `reverse_split`, `bonus`, `right_issue` | Hari pertama saham diperdagangkan tanpa hak (ex date). |
| `recording_date` | date | `dividend`, `stock_split`, `reverse_split`, `bonus`, `right_issue` | Tanggal pencatatan pemegang saham. Tidak boleh sebelum `ex_date`. |
| `payment_date` | date | `dividend`, `bonus`, `tender_offer` | Tanggal pembayaran atau distribusi. Tidak boleh sebelum `recording_date`. |
| `trading_start_date` | date | `right_issue`, `warrant` | Awal perdagangan sertifikat HMETD atau waran. |
| `trading_end_date` | date | `right_issue`, `warrant` | Akhir perdagangan. Tidak boleh sebelum `trading_start_date`. |
| `exercise_start_date` | date | `warrant` | Awal waran bisa dikonversi atau ditebus. |
| `exercise_end_date` | date | `warrant` | Batas akhir pelaksanaan. Tidak boleh sebelum `exercise_start_date`. |

**Field wajib per jenis**

| `type` | Wajib (selain `code` dan `type`) |
|---|---|
| `dividend` | `amount`, `ex_date` |
| `stock_split`, `reverse_split` | `ratio_old`, `ratio_new`, `ex_date` |
| `bonus` | `ratio_old`, `ratio_new`, `ex_date` |
| `right_issue` | `ratio_old`, `ratio_new`, `price`, `ex_date` |
| `warrant` | `price`, dan salah satu dari `exercise_start_date` atau `trading_start_date` |
| `tender_offer` | `price`, `offer_start_date` |
| `rups` | `meeting_date` |

Tanggal acuan sebuah aksi (dipakai aplikasi untuk mengurutkan dan mencegah duplikat) adalah tanggal pertama yang terisi dari urutan: `ex_date`, `meeting_date`, `offer_start_date`, `exercise_start_date`, `trading_start_date`.

### Konvensi rasio dan faktor

Rasio ditulis **`ratio_old : ratio_new`**, sama seperti di Stockbit.

| Aksi | Contoh | `ratio_old` | `ratio_new` | `factor` |
|---|---|:---:|:---:|---|
| Stock split | 1 : 5 | 1 | 5 | `new / old` = 5 |
| Reverse split | 2 : 1 | 2 | 1 | `new / old` = 0,5 |
| Right issue | 627 : 1000 | 627 | 1000 | `(old + new) / old` = 2,5949 |
| Saham bonus | 6 : 1 | 6 | 1 | `(old + new) / old` = 1,1667 |

`factor` adalah pengali jumlah saham yang dipakai untuk menyesuaikan harga historis. Boleh dihilangkan; penerima data bisa menghitungnya dari rasio.

### Contoh record

```json
{
  "code": "BBCA",
  "type": "dividend",
  "amount": 35,
  "currency": "IDR",
  "cum_date": "2026-11-27",
  "ex_date": "2026-11-30",
  "recording_date": "2026-12-01",
  "payment_date": "2026-12-16"
}
```

```json
{
  "code": "PACK",
  "type": "right_issue",
  "ratio_old": 627,
  "ratio_new": 1000,
  "factor": 2.5949,
  "price": 150,
  "cum_date": "2027-02-17",
  "ex_date": "2027-02-18",
  "recording_date": "2027-02-19",
  "trading_start_date": "2027-02-23",
  "trading_end_date": "2027-03-01"
}
```

```json
{
  "code": "PACK",
  "type": "rups",
  "meeting_date": "2026-12-16",
  "meeting_time": "10:00",
  "timezone": "WIB",
  "eligible_date": "2026-11-03",
  "venue": "Ruang Kulintang Ascott Sudirman Jakarta, Ciputra World 2, Jalan Prof. Dr. Satrio Kav. 11, RT 4 / RW 3, Kuningan, Karet",
  "note": "Alamat venue terpotong di sumber (tangkapan layar); lengkapi dari pengumuman resmi."
}
```

Contoh lengkap kedelapan jenis ada di berkas data itu sendiri.

### Konvensi

- Encoding **UTF-8**, indentasi 2 spasi.
- Tanggal memakai format ISO 8601: `YYYY-MM-DD`.
- Satu record satu aksi. Aksi yang sama dari sumber berbeda ditulis sebagai satu record; jangan menduplikasi.
- Nilai uang (`amount`, `price`) ditulis apa adanya saat pengumuman, tanpa penyesuaian split susulan.

### Riwayat versi format

| Versi | Perubahan |
|---|---|
| 2 | Nama jenis diselaraskan dengan database: `cash_dividend` → `dividend`, `rights_issue` → `right_issue`, `bonus_shares` → `bonus`; `stock_dividend` dihapus. Ditambahkan `reverse_split`, `warrant`, `tender_offer`, dan `rups`. `exercise_price` menjadi `price`. Ditambahkan field `factor`, data tender offer, RUPS, serta tanggal perdagangan dan pelaksanaan. `ratio_old` dan `ratio_new` menjadi integer. `ex_date` tidak lagi wajib untuk semua jenis. Field wajib dan field yang boleh muncul kini ditentukan per jenis. |
| 1 | Versi awal. |

## Format data: `jatim_wilayah.json`

Hierarki wilayah administratif Provinsi Jawa Timur dalam satu berkas, tiga tingkat: kabupaten/kota → kecamatan → desa/kelurahan.

### Struktur file

```json
{
  "kode_provinsi": "35",
  "nama_provinsi": "JAWA TIMUR",
  "kabupaten_kota": [
    {
      "kode_kabkota": "35.01",
      "nama_kabkota": "KABUPATEN PACITAN",
      "kecamatan": [
        {
          "kode_kecamatan": "35.01.01",
          "nama_kecamatan": "Donorojo",
          "desa_kelurahan": [
            {
              "kode_wilayah": "35.01.01.2001",
              "jenis_wilayah": "Desa",
              "nama_desakel": "Widoro"
            }
          ]
        }
      ]
    }
  ]
}
```

Berkas ini boleh memakai field `$schema` di tingkat teratas (misalnya `"$schema": "../../schemas/jatim_wilayah.schema.json"`) agar editor memvalidasi otomatis. Field ini opsional dan belum ada di berkas saat ini.

### Field

Semua field wajib dan tidak ada field lain yang diizinkan.

| Tingkat | Field | Keterangan | Contoh |
|---|---|---|---|
| Provinsi | `kode_provinsi` | Selalu `"35"`. | `35` |
| Provinsi | `nama_provinsi` | Selalu `"JAWA TIMUR"`. | `JAWA TIMUR` |
| Kab/kota | `kode_kabkota` | `PP.KK`: provinsi + kabupaten/kota. | `35.01` |
| Kab/kota | `nama_kabkota` | Huruf besar, diawali `KABUPATEN` atau `KOTA`. | `KABUPATEN PACITAN` |
| Kecamatan | `kode_kecamatan` | `PP.KK.CC`: ditambah kecamatan. | `35.01.01` |
| Kecamatan | `nama_kecamatan` | Nama kecamatan. | `Donorojo` |
| Desa/kelurahan | `kode_wilayah` | `PP.KK.CC.JNNN`, lihat di bawah. | `35.01.01.2001` |
| Desa/kelurahan | `jenis_wilayah` | `Desa` atau `Kelurahan`. | `Desa` |
| Desa/kelurahan | `nama_desakel` | Nama desa atau kelurahan. | `Widoro` |

**Kode desa/kelurahan** (`PP.KK.CC.JNNN`):

- `J` = `1` untuk **Kelurahan**, `2` untuk **Desa**. Harus cocok dengan `jenis_wilayah`.
- `NNN` = nomor urut di dalam kecamatan. Desa dan kelurahan berbagi **satu** urutan, sehingga satu kecamatan bisa berisi `2001` sampai `2016`, lalu `1017` dan `1018`.
- Nomor urut boleh punya celah (misalnya karena pemekaran). Celah hanya diberi peringatan, bukan error.

### Konvensi

- Semua kode disimpan sebagai **string** agar nol di depan tidak hilang.
- Encoding **UTF-8**, indentasi 2 spasi.
- Nama kabupaten/kota ditulis huruf besar; nama kecamatan dan desa/kelurahan ditulis huruf kapital di awal tiap kata.
- Nama tidak boleh punya spasi di awal/akhir, spasi ganda, atau spasi di sekitar tanda hubung (tulis `Oro-oro`, bukan `Oro - oro`).
- Kabupaten/kota dan kecamatan diurutkan berdasarkan kode. Urutan desa/kelurahan di dalam kecamatan belum seragam (sebagian menurut `NNN`, sebagian mengelompokkan kelurahan lebih dulu), sehingga jangan mengandalkan urutan array.

## Cara memakai

**curl**

```bash
curl -O https://raw.githubusercontent.com/ahmadwafii11/open-data-public/main/data/finance/idx_stocks.json
curl -O https://raw.githubusercontent.com/ahmadwafii11/open-data-public/main/data/finance/idx_catalog_tags.json
curl -O https://raw.githubusercontent.com/ahmadwafii11/open-data-public/main/data/finance/idx_corporate_actions.json
curl -O https://raw.githubusercontent.com/ahmadwafii11/open-data-public/main/data/kode_desa_kelurahan_kemendagri_2022/jatim_wilayah.json
```

**Python**

```python
import json, urllib.request

BASE = "https://raw.githubusercontent.com/ahmadwafii11/open-data-public/main/data/finance/"

def load(name):
    with urllib.request.urlopen(BASE + name) as resp:
        return json.load(resp)

stocks = load("idx_stocks.json")["stocks"]
for s in stocks:
    print(s["code"], s.get("short_name", s["name"]))

# hanya saham yang sudah terverifikasi (punya verified_at)
terverifikasi = [s for s in stocks if "verified_at" in s]

# keanggotaan indeks: label catalog yang berjenis "index"
tags = load("idx_catalog_tags.json")["tags"]
indeks = {t["tag"].upper() for t in tags if t["kind"] == "index"}
bbca = next(s for s in stocks if s["code"] == "BBCA")
print([l for l in bbca["catalog"] if l.upper() in indeks])

# aksi korporasi: semua dividen BBCA
actions = load("idx_corporate_actions.json")["actions"]
print([a for a in actions if a["code"] == "BBCA" and a["type"] == "dividend"])
```

Data wilayah:

```python
import json

with open("data/kode_desa_kelurahan_kemendagri_2022/jatim_wilayah.json", encoding="utf-8") as f:
    wilayah = json.load(f)

for kab in wilayah["kabupaten_kota"]:
    print(kab["kode_kabkota"], kab["nama_kabkota"], len(kab["kecamatan"]), "kecamatan")
```

**JavaScript**

```js
const url =
  "https://raw.githubusercontent.com/ahmadwafii11/open-data-public/main/data/finance/idx_stocks.json";
const { stocks } = await (await fetch(url)).json();
console.log(stocks.map((s) => s.code));
```

**jq**

```bash
# saham: kode dan papan pencatatan
jq -r '.stocks[] | "\(.code)\t\(.listing_board // "-")"' data/finance/idx_stocks.json

# aksi korporasi: jumlah per jenis
jq -r '.actions | group_by(.type)[] | "\(.[0].type)\t\(length)"' data/finance/idx_corporate_actions.json

# data wilayah
F=data/kode_desa_kelurahan_kemendagri_2022/jatim_wilayah.json

# daftar kabupaten/kota
jq -r '.kabupaten_kota[] | "\(.kode_kabkota)\t\(.nama_kabkota)"' "$F"

# jumlah seluruh desa/kelurahan
jq '[.kabupaten_kota[].kecamatan[].desa_kelurahan[]] | length' "$F"
```

Untuk pemakaian rutin, sebaiknya **unduh sekali lalu simpan lokal**, atau kunci ke tag/commit tertentu, bukan mengambil dari `main` setiap kali.

## Validasi

Setiap perubahan pada data sebaiknya lolos validasi terhadap JSON Schema:

```bash
pip install check-jsonschema

check-jsonschema --schemafile schemas/idx_stocks.schema.json \
  data/finance/idx_stocks.json

check-jsonschema --schemafile schemas/idx_catalog_tags.schema.json \
  data/finance/idx_catalog_tags.json

check-jsonschema --schemafile schemas/idx_corporate_actions.schema.json \
  data/finance/idx_corporate_actions.json

check-jsonschema --schemafile schemas/jatim_wilayah.schema.json \
  data/kode_desa_kelurahan_kemendagri_2022/jatim_wilayah.json

python3 scripts/validate_wilayah.py --gaps   # prefix kode, kode ganda, nama ganda, celah nomor urut
python3 scripts/check_catalog.py             # label catalog yang belum diklasifikasikan
```

Skema `idx_stocks` menolak, antara lain: field yang tidak dikenal atau salah ketik nama field (termasuk field versi lama: `verified`, `email`, `indices`), `schema_version` selain `4`, kode saham huruf kecil, format tanggal selain `YYYY-MM-DD`, ISIN atau alamat email dengan format salah, URL yang tidak diawali `http(s)://`, nilai ganda di `aliases`, `emails`, `catalog`, atau `underwriter`, dan `status: delisted` tanpa `delisting_date`.

Skema `idx_catalog_tags` menolak, antara lain: `kind` di luar daftar (`index`, `sector`, `board`, `sub_sector`, `industry`, `sub_industry`, `feature`, `other`), `tanggal peluncuran` yang bukan `DD-MM-YYYY`, field yang tidak dikenal, dan `schema_version` selain `3`.

Skema `idx_corporate_actions` menolak, antara lain: `type` di luar delapan jenis, field wajib yang hilang untuk jenisnya, field yang bukan milik jenisnya (misalnya `amount` pada `stock_split`, atau `ratio_old` pada `dividend`), rasio yang bukan bilangan bulat positif, `meeting_time` yang bukan `HH:MM`, `timezone` selain `WIB`/`WITA`/`WIT`, `target_percentage` di atas 100, dan `schema_version` selain `2`.

Skema **tidak** bisa memeriksa hal yang melibatkan banyak record atau membandingkan satu field dengan field lain. Periksa dengan `jq` (masing-masing harus mencetak `true`):

```bash
F=data/finance/idx_stocks.json
jq '.total == (.stocks | length)' "$F"                    # total sesuai jumlah record
jq '[.stocks[].code] == ([.stocks[].code] | sort)' "$F"   # record terurut menurut code
jq '[.stocks[].code] | length == (unique | length)' "$F"  # kode saham unik

T=data/finance/idx_catalog_tags.json
jq '[.tags[] | [(.tag | ascii_upcase), .kind]] | length == (unique | length)' "$T"   # pasangan tag + kind unik

A=data/finance/idx_corporate_actions.json
jq 'if has("total") then .total == (.actions | length) else true end' "$A"            # total sesuai jumlah record
jq '[.actions[] | select(.type == "stock_split") | .ratio_new > .ratio_old] | all' "$A"     # split: saham bertambah
jq '[.actions[] | select(.type == "reverse_split") | .ratio_new < .ratio_old] | all' "$A"   # reverse split: saham berkurang
jq --slurpfile s data/finance/idx_stocks.json \
  '[.actions[].code] - [$s[0].stocks[].code] | length == 0' "$A"                      # setiap code ada di idx_stocks.json
```

Pemeriksaan lain pada aksi korporasi yang **belum** diotomatisasi dan perlu dicek manual: urutan tanggal (`cum_date` < `ex_date` ≤ `recording_date` ≤ `payment_date`; `trading_start_date` ≤ `trading_end_date`; `exercise_start_date` ≤ `exercise_end_date`; `offer_start_date` ≤ `offer_end_date`).

Skema `jatim_wilayah` menolak, antara lain: salah ketik nama field, kode yang bukan string atau formatnya salah, `jenis_wilayah` selain `Desa`/`Kelurahan`, `jenis_wilayah` yang tidak cocok dengan digit `J` pada kode, nama kosong, serta nama dengan spasi ganda atau spasi di sekitar tanda hubung.

JSON Schema tidak bisa membandingkan satu field dengan field lain di tingkat berbeda, jadi data wilayah juga perlu diperiksa dengan `scripts/validate_wilayah.py` (hanya butuh Python 3; perintahnya ada di blok di atas). Tanpa argumen, skrip memeriksa berkas data wilayah bawaan. Opsi `--gaps` menambah pemeriksaan celah nomor urut, dan path berkas lain bisa diberikan sebagai argumen pertama.

Skrip ini memeriksa: sintaks JSON, prefix kode harus sama dengan kode induknya, kode ganda, nama kecamatan ganda dalam satu kabupaten, nama desa/kelurahan ganda dalam satu kecamatan, dan anomali penulisan nama. Kode keluar `1` jika ada `ERROR`. `WARN` (termasuk celah nomor urut) tidak menggagalkan validasi, tetapi perlu dicek manual.

Skema dan skrip saling melengkapi: skema menangkap kesalahan bentuk dan format (misalnya kode bukan string atau `jenis_wilayah` tidak sah), sedangkan skrip menangkap ketidakkonsistenan antar-record (misalnya desa yang berkode kecamatan lain atau kecamatan yang tercatat dua kali). Jalankan keduanya.

## Kualitas data

- Data **dikumpulkan dan dirawat secara manual**, bukan feed resmi dari bursa maupun pemerintah.
- Untuk `idx_stocks.json`, sebuah record dianggap terverifikasi hanya jika punya `verified_at`, yaitu tanggal record dicocokkan dengan sumber resmi. Tanpa `verified_at`, anggap data belum diverifikasi. Mencantumkan `sources` sangat disarankan agar verifikasi bisa ditelusuri, tetapi skema belum mewajibkannya, dan saat ini belum ada record yang mencantumkannya.
- Sumber utama `idx_stocks.json`: _(isi dengan sumber yang dipakai, misalnya situs resmi bursa dan situs relasi investor perusahaan)_.
- `idx_stocks.json` berisi **metadata statis**. Harga, volume, dan laporan keuangan tidak termasuk.
- Keanggotaan indeks dan status saham dapat berubah sewaktu-waktu. Beberapa saham berstatus `suspended`; periksa field `status`.
- Beberapa label `catalog` belum diklasifikasikan di `idx_catalog_tags.json` dan karena itu tidak dianggap indeks. Jalankan `python3 scripts/check_catalog.py` untuk daftar terbarunya.
- Klasifikasi di `idx_catalog_tags.json` adalah **draf** dan perlu dicocokkan dengan sumber resmi IDX.
- `idx_corporate_actions.json` saat ini hanya berisi **contoh**, satu record per jenis aksi, disalin dari tampilan aplikasi pihak ketiga dan belum dicocokkan dengan pengumuman resmi. Jangan dipakai sebagai dasar keputusan. Beberapa nilai merupakan asumsi (misalnya zona waktu `WIB` pada RUPS) atau tidak lengkap (alamat venue yang terpotong); lihat field `note` pada record terkait.
- `jatim_wilayah.json` **belum lengkap** (lihat [cakupan](#format-data-jatim_wilayahjson)) dan **belum diverifikasi penuh** terhadap dokumen sumbernya. Lolos validasi artinya struktur dan konsistensi kodenya benar, **bukan** bahwa isinya pasti sama dengan dokumen Kemendagri.
- Pada data wilayah, beberapa kecamatan punya celah nomor urut. Celah bisa wajar, tetapi bisa juga berarti ada desa/kelurahan yang belum tercatat. Jalankan `scripts/validate_wilayah.py --gaps` untuk daftar terbarunya.
- Kode kecamatan di berkas ini sebaiknya dicocokkan dengan lampiran Kepmendagri sebelum dipakai sebagai acuan resmi.

Menemukan data yang salah? Buka [issue](../../issues) dengan menyebut kode (kode saham atau kode wilayah) dan sumber koreksinya.

## Kontribusi

Kontribusi sangat diterima, baik berupa penambahan data baru maupun koreksi.

**Saham IDX**

1. Fork repositori ini dan buat branch baru.
2. Ubah atau tambahkan record di `data/finance/idx_stocks.json`, urut berdasarkan `code`.
3. Perbarui `total` jika jumlah record berubah, dan `updated_at` pada record yang diubah.
4. Salin `catalog` dari sumber **apa adanya**. Jika `check_catalog.py` melaporkan label baru, tambahkan ke `idx_catalog_tags.json` dengan `kind` yang tepat (ragu? pakai `other`).
5. Jalankan [validasi](#validasi) sampai lolos, termasuk pemeriksaan `jq` (total, urutan, kode unik, pasangan tag + kind unik).
6. Buka Pull Request dan sertakan tautan sumber untuk setiap perubahan.

**Aksi korporasi IDX**

1. Fork repositori ini dan buat branch baru.
2. Tambahkan record di `data/finance/idx_corporate_actions.json`. Pakai `code` yang sudah ada di `idx_stocks.json`, dan isi hanya field yang berlaku untuk `type`-nya.
3. Tulis rasio sebagai `ratio_old : ratio_new` (lihat [konvensi rasio](#konvensi-rasio-dan-faktor)) dan nilai uang apa adanya saat diumumkan.
4. Perbarui `total` jika jumlah record berubah.
5. Jalankan [validasi](#validasi) sampai lolos, termasuk pemeriksaan arah rasio, `code`, dan urutan tanggal.
6. Buka Pull Request dan sertakan tautan pengumuman resmi (IDX atau perusahaan) untuk setiap perubahan.

**Wilayah Jawa Timur**

1. Fork repositori ini dan buat branch baru.
2. Ubah atau tambahkan data di `data/kode_desa_kelurahan_kemendagri_2022/jatim_wilayah.json`. Pertahankan urutan kabupaten/kota dan kecamatan berdasarkan kode, serta indentasi 2 spasi.
3. Jalankan validasi skema **dan** `python3 scripts/validate_wilayah.py --gaps` sampai tidak ada `ERROR`.
4. Jika menambah kabupaten/kota, perbarui bagian "Cakupan saat ini".
5. Buka Pull Request dan sertakan rujukan dokumen sumber (nomor lampiran atau halaman) untuk setiap perubahan.

Aturan penting untuk saham dan aksi korporasi: isi `verified_at` **hanya** jika kamu sudah mencocokkan record dengan sumber resmi pada tanggal itu, dan cantumkan `sources`-nya. Jika belum, hilangkan `verified_at`. Untuk data wilayah, jangan menebak kode atau nama; jika ragu, tandai di issue.

## Lisensi

Data dalam repositori ini dilisensikan di bawah [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Kamu bebas menyalin, membagikan, dan mengadaptasi data ini, termasuk untuk keperluan komersial, selama mencantumkan atribusi kepada `open-data-public`.

Untuk data wilayah, lisensi ini berlaku pada kompilasi, penataan, dan koreksi di repositori ini. Dokumen sumber (Kepmendagri) tetap tunduk pada ketentuannya sendiri.

Lihat berkas [`LICENSE`](LICENSE) untuk teks lengkapnya. Skrip di `scripts/` dapat diberi lisensi terpisah (misalnya MIT) bila diperlukan.

## Disclaimer

Data ini disediakan **apa adanya**, tanpa jaminan keakuratan, kelengkapan, atau kemutakhiran. Informasi di sini **bukan nasihat investasi, keuangan, maupun hukum**, dan **bukan data resmi pemerintah**. Untuk keperluan hukum atau administratif, rujuk Kementerian Dalam Negeri; untuk keputusan keuangan, rujuk sumber resmi bursa dan perusahaan. Proyek ini tidak berafiliasi dengan Bursa Efek Indonesia, Kementerian Dalam Negeri, maupun perusahaan mana pun yang tercantum.