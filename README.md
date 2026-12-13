# Open Data Public

Kumpulan dataset terbuka (open data) yang dikelola secara publik. Saat ini isinya:

- **Data keuangan pasar modal Indonesia**, yang juga menjadi sumber data awal untuk aplikasi desktop **Orbit Finance**.
- **Kode wilayah desa/kelurahan Provinsi Jawa Timur** berdasarkan Kepmendagri No. 100.1.1-6117 Tahun 2022.

> **Status: dalam pengembangan.** Cakupan data masih terbatas dan belum semua record diverifikasi terhadap sumber resminya. Baca bagian [Kualitas data](#kualitas-data) sebelum memakainya.

## Daftar isi

- [Dataset](#dataset)
- [Struktur repositori](#struktur-repositori)
- [Format data: `idx_stocks.json`](#format-data-idx_stocksjson)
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
| Wilayah Jawa Timur (Kemendagri 2022) | [`data/kode_desa_kelurahan_kemendagri_2022/jatim_wilayah.json`](data/kode_desa_kelurahan_kemendagri_2022/jatim_wilayah.json) | Hierarki kabupaten/kota → kecamatan → desa/kelurahan Provinsi Jawa Timur, merujuk Keputusan Menteri Dalam Negeri No. 100.1.1-6117 Tahun 2022 | [`schemas/jatim_wilayah.schema.json`](schemas/jatim_wilayah.schema.json) |

Untuk `idx_stocks.json`, jumlah record ada di field `total` di dalam file. Berkas `jatim_wilayah.json` tidak memakai field tersebut; hitung jumlahnya dengan [contoh jq](#cara-memakai).

## Struktur repositori

```
open-data-public/
├── README.md
├── LICENSE
├── data/
│   ├── finance/
│   │   └── idx_stocks.json                    # dataset saham IDX
│   └── kode_desa_kelurahan_kemendagri_2022/
│       └── jatim_wilayah.json                 # dataset wilayah Jawa Timur
├── schemas/
│   ├── idx_stocks.schema.json                 # JSON Schema (draft 2020-12)
│   └── jatim_wilayah.schema.json              # JSON Schema (draft 2020-12)
└── scripts/
    └── validate_wilayah.py                    # pemeriksaan lintas-field untuk data wilayah
```

## Format data: `idx_stocks.json`

> **Cakupan saat ini:** 5 saham. Perbarui bagian ini setiap menambah data.

### Struktur file

```json
{
  "$schema": "../../schemas/idx_stocks.schema.json",
  "schema_version": 2,
  "total": 5,
  "stocks": [ ... ]
}
```

| Field | Tipe | Keterangan |
|---|---|---|
| `$schema` | string | Lokasi JSON Schema. Membuat editor seperti VS Code memberi validasi dan autocomplete otomatis. |
| `schema_version` | integer | Versi format data. Naik hanya jika ada perubahan yang tidak kompatibel. Saat ini harus bernilai `2`. |
| `total` | integer | Jumlah record di `stocks` (pemeriksaan integritas). Skema hanya memastikan nilainya bilangan bulat ≥ 0; kecocokannya dengan jumlah record diperiksa [terpisah](#validasi). |
| `stocks` | array | Daftar saham. |

### Field per saham

Kolom **Wajib** menunjukkan field yang harus ada. Field opsional yang nilainya tidak diketahui **dihilangkan**, bukan diisi string kosong, `null`, atau array kosong. Skema tidak menolak array kosong, jadi aturan ini bergantung pada kontributor. Field yang tidak tercantum di tabel ini **ditolak** oleh skema.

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
| `listing_board` | string | | Papan pencatatan, ditulis seperti di sumber. Nilainya belum diseragamkan oleh skema. | `Papan Utama` |
| `listing_date` | date | | Tanggal pencatatan perdana. | `2000-05-31` |
| `delisting_date` | date | ⚠️ | **Wajib** jika `status` = `delisted`. | |
| `address` | object | | `street`, `city`, `province`, `postal_code`, `country` (ISO 3166-1 alpha-2, dua huruf besar). Semua sub-field opsional. | |
| `emails` | string[] | | Alamat email kontak perusahaan, misalnya hubungan investor. Format dasar `nama@domain.tld`, tanpa duplikat. | `["investor_relations@bca.co.id"]` |
| `website` | string | | URL situs resmi, harus diawali `http://` atau `https://`. | `https://www.bca.co.id` |
| `indices` | string[] | | Kode indeks yang memuat saham ini (huruf besar/angka, tanpa duplikat). **Snapshot** pada `updated_at`, lihat catatan di bawah. | `["LQ45", "IDX30"]` |
| `catalog` | string[] | | Label katalog dari sumber, **apa adanya**. Isinya campuran: sub-sektor, papan, indeks, fitur perdagangan, dan label ESG. Tanpa duplikat. | `["Bank", "Day Trade", "LQ45"]` |
| `status` | string | ✅ | `active`, `suspended`, atau `delisted`. | `active` |
| `verified_at` | date | | Tanggal terakhir record dicocokkan dengan sumber resmi. **Ada = terverifikasi; tidak ada = belum diverifikasi.** | `2026-12-13` |
| `sources` | object[] | | Sumber data: `url` (wajib, `http`/`https`), `name`, `retrieved_at`. Sangat disarankan jika `verified_at` diisi. | |
| `updated_at` | date | ✅ | Tanggal terakhir record ini diubah. | `2026-12-13` |

**Catatan tentang `indices`.** Keanggotaan indeks seperti LQ45, IDX30, dan IDX80 ditinjau secara berkala, sehingga daftar ini bisa kedaluwarsa. Anggap nilainya sebagai keadaan pada tanggal `updated_at`, bukan data historis.

**Catatan tentang `catalog`.** Isi `catalog` disalin dari sumber tanpa dipilah, sehingga satu label bisa mengulang field lain (misalnya `Bank` pada `sub_sector` atau `Papan Utama` pada `listing_board`) dan label indeks di dalamnya juga merupakan snapshot. Untuk keanggotaan indeks yang terstruktur, gunakan `indices`. Untuk pencarian atau penyaringan yang andal, pakai field terstruktur, bukan `catalog`.

### Konvensi

- Encoding **UTF-8**, indentasi 2 spasi.
- Tanggal memakai format ISO 8601: `YYYY-MM-DD`.
- Nama field memakai `snake_case`; kode (`code`, kode indeks, kode sektor) memakai huruf besar.
- Record diurutkan berdasarkan `code`.
- `code` bersifat unik di seluruh berkas.

### Riwayat versi skema

| Versi | Perubahan |
|---|---|
| 2 (saat ini) | Menghapus field `verified`; status verifikasi kini ditentukan oleh ada-tidaknya `verified_at`. Menambah field `emails` dan `catalog`. |
| 1 | Versi awal. |

Berkas versi 1 tidak lolos skema versi 2. Cara migrasi: hapus `verified`, pertahankan `verified_at` hanya pada record yang sebelumnya `verified: true`, lalu ubah `schema_version` menjadi `2`.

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
  "catalog": ["Bank", "Day Trade", "Papan Utama", "IDXFINANCE", "IDX30", "LQ45", "IHSG"],
  "status": "active",
  "verified_at": "2026-12-13",
  "updated_at": "2026-12-13"
}
```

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
curl -O https://raw.githubusercontent.com/ahmadwafii11/open-data-public/main/data/kode_desa_kelurahan_kemendagri_2022/jatim_wilayah.json
```

**Python**

```python
import json, urllib.request

URL = "https://raw.githubusercontent.com/ahmadwafii11/open-data-public/main/data/finance/idx_stocks.json"
with urllib.request.urlopen(URL) as resp:
    data = json.load(resp)

for s in data["stocks"]:
    print(s["code"], s.get("short_name", s["name"]))

# hanya saham yang sudah terverifikasi (punya verified_at)
terverifikasi = [s for s in data["stocks"] if "verified_at" in s]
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

**jq** (data wilayah)

```bash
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

check-jsonschema --schemafile schemas/jatim_wilayah.schema.json \
  data/kode_desa_kelurahan_kemendagri_2022/jatim_wilayah.json
```

Skema `idx_stocks` menolak, antara lain: field yang tidak dikenal (termasuk `verified` dari versi 1) atau salah ketik nama field, `schema_version` selain `2`, kode saham huruf kecil, format tanggal selain `YYYY-MM-DD`, ISIN atau email dengan format salah, URL yang tidak diawali `http(s)://`, nilai ganda di `aliases`, `emails`, `indices`, atau `catalog`, dan `status: delisted` tanpa `delisting_date`.

Skema **tidak** bisa memeriksa hal yang melibatkan banyak record. Periksa dengan `jq` (masing-masing harus mencetak `true`):

```bash
F=data/finance/idx_stocks.json
jq '.total == (.stocks | length)' "$F"                    # total sesuai jumlah record
jq '[.stocks[].code] == ([.stocks[].code] | sort)' "$F"   # record terurut menurut code
jq '[.stocks[].code] | length == (unique | length)' "$F"  # kode saham unik
```

Skema `jatim_wilayah` menolak, antara lain: salah ketik nama field, kode yang bukan string atau formatnya salah, `jenis_wilayah` selain `Desa`/`Kelurahan`, `jenis_wilayah` yang tidak cocok dengan digit `J` pada kode, nama kosong, serta nama dengan spasi ganda atau spasi di sekitar tanda hubung.

JSON Schema tidak bisa membandingkan satu field dengan field lain di tingkat berbeda. Untuk data wilayah, jalankan juga skrip berikut (hanya butuh Python 3):

```bash
python scripts/validate_wilayah.py            # memeriksa berkas data wilayah bawaan
python scripts/validate_wilayah.py --gaps     # tambah pemeriksaan celah nomor urut
```

Skrip ini memeriksa: sintaks JSON, prefix kode harus sama dengan kode induknya, kode ganda, nama kecamatan ganda dalam satu kabupaten, nama desa/kelurahan ganda dalam satu kecamatan, dan anomali penulisan nama. Kode keluar `1` jika ada `ERROR`; `WARN` (termasuk celah nomor urut) perlu dicek manual.

## Kualitas data

- Data **dikumpulkan dan dirawat secara manual**, bukan feed resmi dari bursa maupun pemerintah.
- Untuk `idx_stocks.json`, sebuah record dianggap terverifikasi hanya jika punya `verified_at`, yaitu tanggal record dicocokkan dengan sumber resmi. Tanpa `verified_at`, anggap data belum diverifikasi. Mencantumkan `sources` sangat disarankan agar verifikasi bisa ditelusuri, tetapi skema belum mewajibkannya.
- Sumber utama `idx_stocks.json`: _(isi dengan sumber yang dipakai, misalnya situs resmi bursa dan situs relasi investor perusahaan)_.
- `idx_stocks.json` berisi **metadata statis**. Harga, volume, dan laporan keuangan tidak termasuk.
- Keanggotaan indeks dan status saham dapat berubah sewaktu-waktu.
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
4. Jalankan [validasi](#validasi) sampai lolos, termasuk tiga pemeriksaan `jq` (total, urutan, kode unik).
5. Buka Pull Request dan sertakan tautan sumber untuk setiap perubahan.

**Wilayah Jawa Timur**

1. Fork repositori ini dan buat branch baru.
2. Ubah atau tambahkan data di `data/kode_desa_kelurahan_kemendagri_2022/jatim_wilayah.json`. Pertahankan urutan kabupaten/kota dan kecamatan berdasarkan kode, serta indentasi 2 spasi.
3. Jalankan validasi skema **dan** `python scripts/validate_wilayah.py --gaps` sampai tidak ada `ERROR`.
4. Jika menambah kabupaten/kota, perbarui bagian "Cakupan saat ini".
5. Buka Pull Request dan sertakan rujukan dokumen sumber (nomor lampiran atau halaman) untuk setiap perubahan.

Aturan penting untuk saham: isi `verified_at` **hanya** jika kamu sudah mencocokkan record dengan sumber resmi, dan cantumkan `sources`-nya. Jika belum, hilangkan `verified_at`. Untuk data wilayah, jangan menebak kode atau nama; jika ragu, tandai di issue.

## Lisensi

Data dalam repositori ini dilisensikan di bawah [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Kamu bebas menyalin, membagikan, dan mengadaptasi data ini, termasuk untuk keperluan komersial, selama mencantumkan atribusi kepada `open-data-public`.

Untuk data wilayah, lisensi ini berlaku pada kompilasi, penataan, dan koreksi di repositori ini. Dokumen sumber (Kepmendagri) tetap tunduk pada ketentuannya sendiri.

Lihat berkas [`LICENSE`](LICENSE) untuk teks lengkapnya. Skrip di `scripts/` dapat diberi lisensi terpisah (misalnya MIT) bila diperlukan.

## Disclaimer

Data ini disediakan **apa adanya**, tanpa jaminan keakuratan, kelengkapan, atau kemutakhiran. Informasi di sini **bukan nasihat investasi, keuangan, maupun hukum**, dan **bukan data resmi pemerintah**. Untuk keperluan hukum atau administratif, rujuk Kementerian Dalam Negeri; untuk keputusan keuangan, rujuk sumber resmi bursa dan perusahaan. Proyek ini tidak berafiliasi dengan Bursa Efek Indonesia, Kementerian Dalam Negeri, maupun perusahaan mana pun yang tercantum.