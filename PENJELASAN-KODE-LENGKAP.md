# Penjelasan Lengkap Kode — Inventory BK (Python)

Menjelaskan **seluruh isi `main.py` baris per baris** sesuai kode yang ada sekarang
(335 baris, commit `c796fb3`), lalu menjelaskan **4 perbaikan bug**.

Dibuat untuk persiapan pertanyaan dosen. Setiap angka di sini diverifikasi dengan
menjalankan kodenya, bukan diperkirakan.

- **Kode produksi:** `main.py` — 335 baris
- **Tes:** `test_inventory.py` — 13 tes, 117 baris
- **Commit perbaikan:** `c796fb3`
- **Perubahan:** 16 baris ditambah, 8 baris dihapus

Perintah verifikasi:

```bash
python3 -m unittest test_inventory -v
python3 selfcheck.py
python3 -c "from main import Inventory; print(Inventory().rekap_per_kategori())"
```

---

# BAGIAN 1 — Peta file: 335 baris dalam 8 blok

| Baris | Blok | Isi |
|-------|------|-----|
| 1 | import | `dataclass`, `replace` |
| 3–11 | data dummy | `DUMMY_KATEGORI`, `DUMMY_BARANG` |
| 14–36 | **model** | `Kategori`, `Barang` |
| 40–152 | **logika** | `class Inventory` (13 method) |
| 155–177 | tampilan | `rupiah`, `tabel`, `tampil_barang`, `tampil_kategori` |
| 180–196 | input | `tanya`, `tanya_angka`, `konfirmasi` |
| 199–269 | aksi menu | 10 fungsi `aksi_*` |
| 271–335 | menu | `SUBMENU`, `MENU_*`, `jalankan_menu`, `main` |

Pemisahnya komentar `# ---- nama ----`. Pemisahan ini bukan hiasan: ia membuat
aturan "logika bisnis hanya di `Inventory`" **bisa diperiksa** — semua
`raise ValueError` yang menyangkut aturan data ada di baris 40–152, tidak ada
satu pun di CLI.

---

# BAGIAN 2 — Baris 1: import

```python
from dataclasses import dataclass, replace
```

- `dataclass` → dekorator yang membuat `__init__`, `__repr__`, `__eq__` otomatis.
  Tanpa ini, `Kategori` butuh ~10 baris manual.
- `replace` → membuat **salinan** dataclass dengan beberapa field diganti.

`replace` adalah kunci seluruh desain file ini. Karena `Kategori` dan `Barang`
dibuat `frozen=True` (tidak bisa diubah), satu-satunya cara "mengubah" adalah
membuat objek baru dengan `replace`. Itu sebabnya bug 1 bisa diperbaiki hanya
dengan **mengurutkan ulang baris**, tanpa mekanisme transaksi atau rollback.

---

# BAGIAN 3 — Baris 3–11: data dummy

```python
DUMMY_KATEGORI = ["Elektronik", "Alat Tulis", "Makanan"]
DUMMY_BARANG = [
    ("ELK-001", "Kabel HDMI 2m", "Elektronik", 45_000, 12),
    ("ELK-002", "Mouse Wireless", "Elektronik", 120_000, 3),
    ("ATK-001", "Pulpen Gel Hitam", "Alat Tulis", 3_500, 100),
    ("ATK-002", "Buku Tulis 58 Lembar", "Alat Tulis", 6_000, 8),
    ("MKN-001", "Air Mineral 600ml", "Makanan", 3_000, 48),
]
```

Dua hal yang mungkin ditanya:

**1. Kenapa `45_000`, bukan `45000`?**
Python 3.6+ mengizinkan garis bawah sebagai pemisah ribuan. Nilainya **identik**
dengan `45000`. Ini penting untuk uang karena salah hitung nol sangat sulit
terlihat mata; pemisah membuatnya terbaca.

**2. Kenapa list of tuple, bukan list of `Barang`?**
Karena ini **bahan mentah** yang belum divalidasi. `Inventory.__init__`
memasukkannya lewat `tambah_barang` (baris 49), sehingga validasi tetap berjalan
di satu pintu. Kalau langsung `Barang(...)`, kita melewati pemeriksaan duplikat
SKU dan keberadaan kategori.

Data inilah yang dipakai semua tes. Angka riilnya (dihitung dari kode):

| Kategori | Jenis | Total stok | Total nilai |
|----------|-------|-----------|-------------|
| Elektronik | 2 | 15 | Rp900.000 |
| Alat Tulis | 2 | 108 | Rp398.000 |
| Makanan | 1 | 48 | Rp144.000 |
| **Total** | **5** | **171** | **Rp1.442.000** |

---

# BAGIAN 4 — Baris 14–21: `class Kategori`

```python
@dataclass(frozen=True)
class Kategori:
    nama: str

    def __post_init__(self):
        if not self.nama.strip():
            raise ValueError("Nama kategori tidak boleh kosong")
```

## Baris 15 — `@dataclass(frozen=True)`

`frozen=True` berarti setelah dibuat, field **tidak bisa** diubah:

```python
k = Kategori("Makanan")
k.nama = "Minuman"      # → FrozenInstanceError
```

Efek samping menguntungkan: objek jadi *hashable* (bisa jadi key dict/set).

**Kenapa dipilih?** Karena data yang immutable tidak bisa "setengah berubah".
Kalau validasi gagal di tengah jalan, tidak ada objek yang tertinggal dalam
keadaan tidak sah. Ini pondasi perbaikan bug 1.

## Baris 19–21 — `__post_init__`

Dipanggil **otomatis** oleh `__init__` buatan dataclass, setelah field diisi.

```python
if not self.nama.strip():          # "   ".strip() → "" → not "" → True
    raise ValueError(...)
```

Perhatikan urutan: `.strip()` **dulu**, baru `not`. Kalau ditulis
`if not self.nama.strip` (tanpa tanda kurung), itu memeriksa *method*-nya, bukan
hasilnya — bug klasik Python yang hasilnya selalu `False`.

**Ini penting untuk bug 1.** Karena `replace()` juga memanggil `__post_init__`
(objek baru = `__init__` baru), maka `replace(lama, nama="   ")` **melempar
ValueError di titik itu**. Jadi validasi nama kosong tidak perlu ditulis ulang
manual di `ubah_kategori` — objeknya sendiri yang menolak.

---

# BAGIAN 5 — Baris 24–36: `class Barang`

```python
@dataclass(frozen=True)
class Barang:
    sku: str
    nama: str
    kategori: str
    harga: int
    stok: int

    def __post_init__(self):
        if not self.sku.strip() or not self.nama.strip():
            raise ValueError("SKU dan nama barang tidak boleh kosong")
        if min(self.harga, self.stok) < 0:
            raise ValueError("Harga dan stok harus >= 0")
```

## Baris 26–30 — lima field

Urutannya **harus** `sku, nama, kategori, harga, stok` karena `DUMMY_BARANG`
adalah tuple dengan urutan itu, dan `tambah_barang` memanggilnya secara
posisional.

`kategori` bertipe `str`, **bukan** objek `Kategori`. Ini keputusan desain yang
pasti ditanya:

- **Alasan:** `Barang` disimpan sebagai record datar. Menyimpan objek `Kategori`
  akan membuat dua tempat yang harus disinkronkan setiap kali kategori di-rename.
- **Konsekuensi:** `ubah_kategori` **wajib** memperbarui `b.kategori` semua barang
  (baris 106–108). Kalau lupa, data jadi tidak konsisten.
- **Cara menutup risikonya:** hanya dua jalur yang boleh menulis `b.kategori` —
  `tambah_barang` (baris 129) dan `ubah_barang` (baris 141). Keduanya menormalkan
  ke `.nama` resmi.

## Baris 33 — `if not self.sku.strip() or not self.nama.strip():`

Dua field dicek dalam satu baris karena pesan errornya sama. `or` membuat Python
berhenti di kondisi pertama yang `True` (*short-circuit*) — hemat, dan tidak ada
efek samping karena `.strip()` tidak memutasi.

## Baris 35 — `if min(self.harga, self.stok) < 0:`

**Kenapa `min(...)`, bukan `self.harga < 0 or self.stok < 0`?**
Fungsinya identik, tetapi `min` lebih ringkas dan **tidak bisa lupa satu field**.
Kalau nanti ditambah field `berat`, pola `min(...)` cukup ditambah satu argumen,
sedangkan pola `or` menambah satu perbandingan yang mudah terlewat.

**Kenapa pesannya digabung "Harga dan stok"?** Karena satu `min` tidak
memberitahu mana yang negatif. Kalau dosen menanyakan ini, jawaban jujurnya:
pesan bisa lebih spesifik dengan dua `if` terpisah, tetapi kode ini memilih satu
pesan karena kedua field punya aturan yang sama (`>= 0`). Itu trade-off, bukan
kelalaian.

---

# BAGIAN 6 — Baris 40–49: `class Inventory` dan `__init__`

```python
class Inventory:
    """Sumber kebenaran data. Semua aturan bisnis ada di sini, bukan di CLI."""

    def __init__(self):
        self.kategori = {}  # nama.casefold() -> Kategori
        self.barang = {}    # sku.casefold()  -> Barang
        for nama in DUMMY_KATEGORI:
            self.tambah_kategori(nama)
        for sku, nama, kat, harga, stok in DUMMY_BARANG:
            self.tambah_barang(sku, nama, kat, harga, stok)
```

## Baris 44–45 — dua dict sebagai basis data

**Kenapa dict, bukan list?**
1. Pencarian O(1) berdasarkan kunci, bukan O(n) scan.
2. Tidak mungkin menyimpan dua kategori bernama sama (kunci unik) — aturan "nama
   kategori tidak boleh ganda" ditegakkan **oleh struktur data**, bukan hanya oleh
   pengecekan manual.

**Kenapa key-nya `casefold()`, bukan nama asli?**
Supaya `"Elektronik"`, `"elektronik"`, dan `"ELEKTRONIK"` menunjuk data yang
**sama**. Inilah yang membuat `kategori_by_nama("elektronik")` berhasil walaupun
tersimpan sebagai `"Elektronik"`.

Konsekuensinya: nama yang **ditampilkan** selalu diambil dari `k.nama`
(kapitalisasi asli saat dibuat), bukan dari key. **Key = alat cari, `nama` = data.**

Terbukti dari kode:

```bash
python3 -c "from main import Inventory; i=Inventory(); print(list(i.kategori.keys())); print([k.nama for k in i.kategori.values()])"
# ['elektronik', 'alat tulis', 'makanan']     ← key (casefold)
# ['Elektronik', 'Alat Tulis', 'Makanan']     ← nama (asli)
```

## Baris 46–49 — mengisi data lewat method sendiri

**Poin desain yang sering ditanya:** kenapa tidak langsung
`self.kategori["elektronik"] = Kategori("Elektronik")`?

Karena itu **melewati validasi**. Dengan memanggil method publiknya, data awal
melewati pemeriksaan yang sama dengan data yang dimasukkan pengguna:

- kategori ganda → ditolak (baris 88–89)
- SKU ganda → ditolak (baris 126–127)
- kategori barang tidak ada → ditolak (baris 125)

Kalau `DUMMY_BARANG` suatu saat salah tulis (mis. `"Elektronikk"`), program
**gagal saat start**, bukan menyimpan data rusak diam-diam. Ini prinsip
"gagal cepat" (*fail fast*).

---

# BAGIAN 7 — Baris 51–83: enam method baca

Blok ini **tidak memutasi apa pun**. Penting ditegaskan karena satu di antaranya
(`kategori_by_nama`) dipakai di perbaikan bug 1 dan bug 4.

## Baris 52–56 — `kategori_by_nama`

```python
def kategori_by_nama(self, nama):
    k = self.kategori.get(nama.strip().casefold())
    if not k:
        raise ValueError(f"Kategori '{nama}' tidak ada")
    return k
```

- `nama.strip().casefold()` → normalisasi input pengguna agar cocok dengan key.
- `.get()` → **tidak melempar** kalau tidak ada; mengembalikan `None`. Beda dengan
  `self.kategori[kunci]` yang akan `KeyError`.
- **Tidak memutasi apa pun** — inilah alasan fungsi ini aman dipanggil di awal
  `ubah_kategori` (bug 1) dan sebelum konfirmasi (bug 4).

## Baris 58–62 — `barang_by_sku`

```python
def barang_by_sku(self, sku):
    b = self.barang.get(sku.strip().casefold())
    if not b:
        raise ValueError(f"Barang dengan SKU '{sku}' tidak ada")
    return b
```

Polanya **identik** dengan `kategori_by_nama`. Kesamaan ini disengaja: satu pola
untuk "cari berdasarkan kunci, error kalau tidak ada", sehingga tidak ada fungsi
pencarian yang berperilaku berbeda.

## Baris 64–67 — `cari_barang`

```python
def cari_barang(self, kata=""):
    kata = kata.strip().casefold()
    return [b for b in self.barang.values()
            if kata in b.nama.casefold() or kata in b.sku.casefold()]
```

- **Substring** (`in`), bukan kecocokan persis. Jadi `"kabel"` menemukan
  `"Kabel HDMI 2m"`.
- **Dua field dicari:** nama **dan** SKU.
- `kata=""` → `"" in "apa pun"` selalu `True` → **semua barang** dikembalikan.
  Perilaku ini sengaja: hasil default `cari_barang()` adalah daftar penuh.

```bash
python3 -c "from main import Inventory; i=Inventory(); print(len(i.cari_barang('elk')), len(i.cari_barang('')))"
# 2 5
```

## Baris 69–70 — `total_nilai`

```python
def total_nilai(self):
    return sum(b.harga * b.stok for b in self.barang.values())
```

`harga × stok` = nilai persediaan. Generator expression dipakai (bukan list
comprehension) supaya tidak membuat list perantara.

## Baris 72–73 — `total_stok`

```python
def total_stok(self):
    return sum(b.stok for b in self.barang.values())
```

Pola sama, hanya menjumlah `stok`.

## Baris 75–83 — `rekap_per_kategori`

```python
def rekap_per_kategori(self):
    """[(nama_kategori, jumlah_jenis, total_stok, total_nilai), ...]"""
    rekap = {k.nama: [0, 0, 0] for k in self.kategori.values()}
    for b in self.barang.values():
        baris = rekap.setdefault(b.kategori, [0, 0, 0])
        baris[0] += 1
        baris[1] += b.stok
        baris[2] += b.harga * b.stok
    return [(nama, *angka) for nama, angka in rekap.items()]
```

**Method terpenting untuk bug 2.** Bedah per bagian:

### Baris 77 — key rekap adalah `k.nama`

```python
rekap = {k.nama: [0, 0, 0] for k in self.kategori.values()}
```

Key-nya **nama resmi** (`"Elektronik"`), **bukan** key dict yang sudah
di-casefold. Jadi semua kategori resmi sudah punya baris `[0, 0, 0]` meski belum
ada barangnya — itu sebabnya kategori kosong tetap muncul di laporan, dan itu
perilaku yang benar untuk laporan inventori.

### Baris 79 — `b.kategori` adalah teks pada record barang

```python
baris = rekap.setdefault(b.kategori, [0, 0, 0])
```

Kalau teks itu tidak cocok dengan key rekap, `setdefault` **membuat baris baru**.
Inilah mekanisme bug 2:

```
rekap = {"Elektronik": [...], "Alat Tulis": [...], "Makanan": [...]}
setdefault("elektronik", [0,0,0])   → KEY BARU → dict jadi 4 baris
```

**Kenapa `setdefault` tetap dipakai meski bisa "bocor" begitu?** Karena
`setdefault` juga berfungsi untuk data lama yang kategorinya sudah tidak ada di
`self.kategori`. Tanpa `setdefault`, kasus itu akan `KeyError`. Jadi `setdefault`
adalah jaring pengaman; **penjaminan agar tidak terjadi** ada di `ubah_barang`
(perbaikan bug 2).

### Baris 80–82 — tiga akumulator

```python
baris[0] += 1                  # jumlah jenis barang
baris[1] += b.stok             # total stok
baris[2] += b.harga * b.stok   # total nilai
```

Mengubah **isi list**, bukan mengganti list-nya — sah walaupun dict tidak diubah
strukturnya.

### Baris 83 — `*angka` membongkar list

```python
return [(nama, *angka) for nama, angka in rekap.items()]
```

`*angka` membongkar list 3 elemen menjadi 3 nilai → tuple 4 elemen:
`(nama, jenis, stok, nilai)`. Ini yang memudahkan CLI:

```python
for nama, jenis, stok, nilai in inv.rekap_per_kategori():
```

Hasil nyata (diverifikasi):

```
[('Elektronik', 2, 15, 900000),
 ('Alat Tulis', 2, 108, 398000),
 ('Makanan',   1, 48, 144000)]
```

---

# BAGIAN 8 — Baris 85–121: CRUD kategori

## Baris 86–92 — `tambah_kategori`

```python
def tambah_kategori(self, nama):
    nama = nama.strip()
    if nama.casefold() in self.kategori:
        raise ValueError(f"Kategori '{nama}' sudah ada")
    k = Kategori(nama)
    self.kategori[nama.casefold()] = k
    return k
```

### Baris 87 — `nama = nama.strip()` **menimpa** parameter

Hasil strip disimpan **balik** ke variabel `nama`, sehingga semua baris
berikutnya memakai nilai bersih. Pola konsisten di seluruh file: normalisasi
**sekali di awal fungsi**, bukan diulang di setiap pemakaian.

### Baris 88 — cek duplikat **sebelum** membuat objek

Urutannya penting: cek dulu (murah, hanya lookup dict), baru buat objek. Kalau
dibalik, kita membuat objek yang langsung dibuang.

Pemakaian **`casefold()`** di sini berarti `"Makanan"` dan `"makanan"` dianggap
duplikat — benar, karena kategori tidak boleh punya dua entri yang hanya beda
kapitalisasi.

### Baris 90 — `Kategori(nama)` bisa melempar

Kalau `nama` kosong (input `"   "` → `.strip()` → `""`), baris ini melempar
`ValueError` dari `__post_init__`. Jadi aturan "nama tidak boleh kosong"
**tidak ditulis** di sini — itu milik model. Contoh nyata aturan bisnis yang
tidak diduplikasi.

### Baris 91 — simpan: key casefold, nilai objek

```python
self.kategori[nama.casefold()] = k
```

Key `"makanan"`, nilai `Kategori(nama="Makanan")`. Nama asli tetap tersimpan di
dalam objek.

---

## Baris 94–109 — `ubah_kategori` **(DIPERBAIKI — BUG 1)**

```python
def ubah_kategori(self, nama_lama, nama_baru):
    """Ganti nama kategori sekaligus memperbarui semua barang di dalamnya."""
    lama = self.kategori_by_nama(nama_lama)                       # 96
    kunci_lama = lama.nama.casefold()                             # 97
    nama_baru = nama_baru.strip()                                 # 98
    kunci_baru = nama_baru.casefold()                             # 99
    if kunci_baru in self.kategori and kunci_baru != kunci_lama:  # 100
        raise ValueError(f"Kategori '{nama_baru}' sudah ada")      # 101
    baru = replace(lama, nama=nama_baru)  # memicu validasi nama kosong  # 102
    if kunci_baru != kunci_lama:                                  # 103
        del self.kategori[kunci_lama]                             # 104
    self.kategori[kunci_baru] = baru                              # 105
    for sku, b in self.barang.items():                            # 106
        if b.kategori.casefold() == kunci_lama:                   # 107
            self.barang[sku] = replace(b, kategori=baru.nama)      # 108
    return baru                                                   # 109
```

### Kode SEBELUM (baris 94–106 di commit `7f529c4`)

```python
def ubah_kategori(self, nama_lama, nama_baru):
    """Ganti nama kategori sekaligus memperbarui semua barang di dalamnya."""
    lama = self.kategori.pop(nama_lama.strip().casefold(), None)     # ← BUG
    if not lama:
        raise ValueError(f"Kategori '{nama_lama}' tidak ada")
    nama_baru = nama_baru.strip()
    if nama_baru.casefold() in self.kategori:
        raise ValueError(f"Kategori '{nama_baru}' sudah ada")
    self.kategori[nama_baru.casefold()] = baru = replace(lama, nama=nama_baru)
    for sku, b in self.barang.items():
        if b.kategori.casefold() == lama.nama.casefold():
            self.barang[sku] = replace(b, kategori=baru.nama)
    return baru
```

### Kenapa baris 96 adalah inti bug

`dict.pop(key)` punya **efek samping**: menghapus key dari dict **dan**
mengembalikan nilainya. Jadi di baris **pertama** fungsi, kategori lama sudah
lenyap.

```
baris 96  → pop()          → "makanan" HILANG dari self.kategori
baris 100 → raise error    → fungsi berhenti
```

Tidak ada satu baris pun di antaranya yang mengembalikan data. Saat error
dilempar, `self.kategori` sudah kehilangan `"makanan"` sementara
`self.barang["mkn-001"]` masih menyimpan `kategori="Makanan"` → **data tidak
konsisten**.

Terbukti dari jalannya kode lama:

```
AssertionError: 'makanan' not found in
{'elektronik': Kategori(nama='Elektronik'), 'alat tulis': Kategori(nama='Alat Tulis')}
```

Kategori `makanan` benar-benar hilang, bukan sekadar tidak bisa diakses.

### Baris 96 (baru) — ganti `pop()` dengan fungsi baca murni

`kategori_by_nama` memakai `dict.get` yang tidak memutasi, dan sudah punya pesan
error sendiri (`"Kategori '...' tidak ada"`). Dua baris lama (pop + `if not lama`)
menjadi satu baris.

Efek: kalau kategori tidak ada, error muncul **tanpa** menyentuh data.

### Baris 97 — `kunci_lama = lama.nama.casefold()`

Menyimpan key dict kategori lama sebelum apa pun berubah. Dipakai di tiga tempat:

| Baris | Kegunaan |
|-------|----------|
| 100 | membandingkan dengan kunci baru |
| 104 | key yang harus di-`del` |
| 107 | mencocokkan barang |

**Kenapa `lama.nama.casefold()`, bukan `nama_lama.strip().casefold()`?**
Karena key dict disimpan dari nilai **resmi** objek (`Kategori.nama`), bukan dari
input pengguna. Memakai input berarti bergantung pada bentuk penulisan; memakai
`lama.nama` berarti memakai nilai yang **benar-benar menjadi key**.

### Baris 98–99 — normalisasi nama baru

Versi lama menghitung `nama_baru.casefold()` **dua kali** (baris cek dan baris
simpan). Menyimpannya di variabel mencegah dua perhitungan itu menyimpang kalau
kode berubah nanti.

### Baris 100 — syarat "ganti kapitalisasi tetap boleh"

```python
if kunci_baru in self.kategori and kunci_baru != kunci_lama:
```

Baris paling halus. Tabel kebenarannya:

| Kasus | `in kategori` | `!= kunci_lama` | Hasil | Benar? |
|-------|---------------|-----------------|-------|--------|
| `"Makanan" → "Elektronik"` | True (milik orang lain) | True | ditolak | ✓ |
| `"Makanan" → "Makanan"` | True (dirinya) | False | boleh | ✓ |
| `"Makanan" → "makanan"` | True (dirinya) | False | boleh | ✓ |
| `"Makanan" → "Minuman"` | **False** | True | boleh | ✓ |

Tanpa `and kunci_baru != kunci_lama`, mengganti kapitalisasi akan **selalu
ditolak** dengan pesan "sudah ada" — padahal yang "ada" itu dirinya sendiri. Itu
bug kedua yang tersembunyi di balik bug pertama.

### Baris 102 — validasi terjadi di titik aman

```python
baru = replace(lama, nama=nama_baru)  # memicu validasi nama kosong
```

`replace()` membuat objek **baru** dan memanggil `__post_init__`. Kalau `nama_baru`
kosong (`"   "` → `.strip()` → `""`), `ValueError` dilempar **di baris ini** —
sebelum `del` di baris 104.

Itulah sebabnya validasi nama kosong tidak ditulis manual: objeknya sendiri yang
menolak. Satu aturan, satu tempat.

**Posisi baris ini disengaja**: sebelum `del`, bukan sesudah. Bisa diverifikasi
dengan melihat nomor barisnya. Perhatikan juga: `replace()` tidak menyentuh
`self.kategori` sama sekali — ia hanya mengembalikan objek baru yang belum
disimpan. Jadi kalau ia melempar, `self.kategori` **masih utuh**.

### Baris 103–104 — `del` dibungkus kondisi

Untuk `"makanan" → "Makanan"`, kunci tidak berubah → `del` **tidak** dijalankan.

Kalau `del` tanpa syarat, urutannya:

```
del self.kategori["makanan"]       → hilang sesaat
self.kategori["makanan"] = baru    → muncul lagi
```

Hasil akhir sama, tetapi ada momen data tidak ada. Kalau terjadi exception di
antaranya (mis. `KeyboardInterrupt`), datanya benar-benar hilang. Menghindari
`del` yang tidak perlu lebih aman.

Untuk `"Makanan" → "Minuman"`, `del` **harus** dijalankan — kalau tidak,
`self.kategori` punya dua key (`makanan` dan `minuman`) menunjuk objek berbeda,
padahal satu di antaranya sudah tidak sah.

### Baris 106–108 — loop memperbarui semua barang

**Kenapa harus loop?** Karena `Barang.kategori` bertipe `str` (Bagian 5), jadi
rename kategori tidak otomatis mengubah barang. Ini konsekuensi desain yang
dibayar di sini.

**Kenapa `replace(b, ...)`, bukan `b.kategori = ...`?** Karena `Barang`
`frozen=True`; assignment langsung akan `FrozenInstanceError`.

**Kenapa `self.barang[sku] = ...`, bukan `del` + insert?** Karena key `sku` tidak
berubah. Mengganti nilai di key yang sama adalah operasi paling minimal dan tidak
berisiko menghilangkan barang.

**Kenapa `kunci_lama` di baris 107, bukan `lama.nama.casefold()`?** Nilainya
identik. Memakai `kunci_lama` menghindari perhitungan ulang di dalam loop dan
menegaskan pembandingnya sama dengan key yang dipakai baris 104.

### Mengapa kegagalan tidak meninggalkan jejak (jawaban kunci untuk dosen)

Setiap `raise` terjadi **sebelum** baris yang mengubah state:

| Baris | Bisa raise? | State sudah berubah? |
|-------|-------------|----------------------|
| 96 | Ya (kategori tidak ada) | Belum — `get` tidak memutasi |
| 100–101 | Ya (nama bentrok) | Belum — hanya membaca |
| 102 | Ya (nama kosong) | Belum — objek baru, belum disimpan |
| 104 ke atas | – | **Di sini baru mulai berubah** |

Itulah definisi operasi atomik di level fungsi. Tidak perlu try/except/rollback.

---

## Baris 111–121 — `hapus_kategori`

```python
def hapus_kategori(self, nama):
    k = self.kategori.get(nama.strip().casefold())
    if not k:
        raise ValueError(f"Kategori '{nama}' tidak ada")
    dipakai = [b for b in self.barang.values()
               if b.kategori.casefold() == k.nama.casefold()]
    if dipakai:
        contoh = ", ".join(b.sku for b in dipakai[:3])
        raise ValueError(f"Kategori '{k.nama}' masih dipakai "
                         f"{len(dipakai)} barang: {contoh}")
    return self.kategori.pop(k.nama.casefold())
```

### Baris 112 — `get` manual, bukan `kategori_by_nama`

Kenapa tidak memakai `kategori_by_nama` seperti `ubah_kategori`? Karena di sini
dibutuhkan **key** untuk `pop` di baris 121, dan `k.nama.casefold()` memberi key
itu. Keduanya sah; perbedaan gaya ini warisan kode lama yang **tidak diubah**
karena perbaikan harus seminimal mungkin.

### Baris 115–116 — aturan "kategori terpakai tidak boleh dihapus"

Kalau dilanggar, barang akan menunjuk kategori yang tidak ada — data yatim
(*orphan*).

### Baris 118–120 — pesan error yang bisa ditindaklanjuti

- `len(dipakai)` → jumlah total, supaya pengguna tahu skalanya.
- `dipakai[:3]` → hanya 3 contoh pertama. Kalau 100 barang, pesan tidak
  membanjiri layar. Keputusan UX yang disengaja.
- Pesan menyebut **SKU**, karena itu identifier yang bisa langsung dipakai
  pengguna untuk mencari barangnya.

### Baris 121 — `pop` di sini **aman**

Karena: (1) semua pengecekan sudah lewat, tidak ada `raise` setelah baris ini;
(2) ini memang operasi hapus, jadi efek sampingnya adalah tujuannya.

Bandingkan dengan bug 1, di mana `pop` dipakai di **awal** fungsi sebelum
validasi. Konteks yang berbeda membuat `pop` benar di sini dan salah di sana —
poin bagus kalau ditanya "kenapa `pop` tidak dihapus semua".

---

# BAGIAN 9 — Baris 123–152: CRUD barang

## Baris 124–131 — `tambah_barang`

```python
def tambah_barang(self, sku, nama, kategori, harga, stok=0):
    self.kategori_by_nama(kategori)                 # kategori harus ada
    if sku.strip().casefold() in self.barang:
        raise ValueError(f"SKU '{sku}' sudah dipakai barang lain")
    b = Barang(sku.strip(), nama.strip(),
               self.kategori_by_nama(kategori).nama, harga, stok)
    self.barang[b.sku.casefold()] = b
    return b
```

### Baris 125 — validasi kategori **lebih dulu**

Urutan validasi: kategori dulu, baru SKU. Kalau dibalik, pesan error bisa
menyesatkan (pengguna diberi tahu SKU bentrok padahal kategorinya juga salah).

**Catatan jujur yang mungkin ditanya:** `kategori_by_nama` dipanggil **dua kali**
(baris 125 dan 129). Bisa diringkas:

```python
k = self.kategori_by_nama(kategori)
...
b = Barang(sku.strip(), nama.strip(), k.nama, harga, stok)
```

Kode ini **tidak** diubah karena: (1) perbaikan harus seminimal mungkin dan bug
ini tidak dilaporkan; (2) biayanya satu lookup dict (mikrodetik), bukan query
database; (3) mengubahnya berarti menyentuh baris yang tidak bermasalah.

Kalau dosen menanyakan, jawab jujur: "itu duplikasi yang saya sadari dan sengaja
tidak saya sentuh karena di luar lingkup perbaikan." Mengakui lebih baik daripada
berpura-pura optimal.

### Baris 129 — kategori disimpan sebagai `.nama`

**Ini pola yang benar**, dan pola inilah yang dilanggar `ubah_barang` sebelum
perbaikan bug 2. Jadi bug 2 sebenarnya adalah ketidakkonsistenan: satu jalur
memakai `.nama`, jalur lain memakai teks mentah.

### Baris 130 — key dari objek, bukan parameter

```python
self.barang[b.sku.casefold()] = b
```

Memakai `b.sku` (sudah di-strip di baris 128), bukan `sku` mentah. Kalau memakai
`sku` mentah, input `" ELK-001 "` menghasilkan key berspasi sedangkan yang
tersimpan `"ELK-001"` → pencarian gagal.

---

## Baris 133–147 — `ubah_barang` **(DIPERBAIKI — BUG 2)**

```python
def ubah_barang(self, sku_lama, **perubahan):
    """ubah_barang("ELK-002", stok=2) — field yang tidak disebut tetap."""
    lama = self.barang_by_sku(sku_lama)                                       # 135
    if "sku" in perubahan:                                                    # 136
        perubahan["sku"] = perubahan["sku"].strip()                           # 137
    if "nama" in perubahan:                                                   # 138
        perubahan["nama"] = perubahan["nama"].strip()                         # 139
    baru = replace(lama, **perubahan)                                         # 140
    baru = replace(baru, kategori=self.kategori_by_nama(baru.kategori).nama)  # 141
    if baru.sku.casefold() != lama.sku.casefold():                            # 142
        if baru.sku.casefold() in self.barang:                                # 143
            raise ValueError(f"SKU '{baru.sku}' sudah dipakai barang lain")   # 144
        del self.barang[lama.sku.casefold()]                                  # 145
    self.barang[baru.sku.casefold()] = baru                                   # 146
    return baru                                                               # 147
```

### Kode SEBELUM (baris 130–139 di `7f529c4`)

```python
def ubah_barang(self, sku_lama, **perubahan):
    """ubah_barang("ELK-002", stok=2) — field yang tidak disebut tetap."""
    lama = self.barang_by_sku(sku_lama)
    baru = replace(lama, **perubahan)
    self.kategori_by_nama(baru.kategori)          # ← hasilnya DIBUANG
    if baru.sku.casefold() != lama.sku.casefold():
        if baru.sku.casefold() in self.barang:
            raise ValueError(f"SKU '{baru.sku}' sudah dipakai barang lain")
        del self.barang[lama.sku.casefold()]
    self.barang[baru.sku.casefold()] = baru
    return baru
```

### `**perubahan` — kenapa kwargs?

```python
def ubah_barang(self, sku_lama, **perubahan):
```

`**perubahan` menampung field apa pun yang disebut pemanggil sebagai dict:

```python
inv.ubah_barang("ELK-002", stok=2)
# perubahan = {"stok": 2}

inv.ubah_barang("ELK-001", sku="ELK-009", nama="Kabel Baru", kategori="elektronik")
# perubahan = {"sku": "ELK-009", "nama": "Kabel Baru", "kategori": "elektronik"}
```

Keuntungannya: pemanggil bisa mengubah **field apa pun tanpa** harus mengisi
semua field. Ini yang membuat `aksi_ubah` bisa menawarkan "kosongkan = nilai
tetap". `replace(lama, **perubahan)` menerima dict itu sebagai argumen bernama.

### Baris 136–139 — strip `sku` dan `nama` **(BARU)**

**Kenapa perlu?** `tambah_barang` sudah melakukan `.strip()` (baris 128), tetapi
`ubah_barang` tidak. Akibatnya barang yang diedit bisa punya spasi di awal/akhir.

Untuk SKU ini bukan sekadar kerapian: `barang_by_sku` melakukan
`.strip().casefold()` saat mencari, sedangkan nilai tersimpan berspasi → **barang
bisa gagal ditemukan** meski ada.

**Kenapa `if "sku" in perubahan` wajib?** Kalau field tidak ada di dict,
`perubahan["sku"]` akan `KeyError`. Cek ini juga menegaskan: hanya field yang
benar-benar diubah yang disentuh.

**Kenapa memodifikasi `perubahan` langsung?** Karena itu dict baru buatan fungsi
ini (dari `**kwargs`), tidak dipakai pemanggil setelahnya. Aman dan paling sedikit
baris.

**Kenapa `kategori` tidak di-strip di sini?** Karena kategori dinormalkan di
baris 141 lewat `kategori_by_nama` yang sudah melakukan `.strip().casefold()`
internal. Menambah strip di sini akan duplikasi.

### Baris 140 — `replace(lama, **perubahan)`

Membuat `Barang` baru dengan field yang disebut; field lain disalin otomatis.
Kalau `harga=-1` dikirim, `Barang.__post_init__` melempar `ValueError` **di sini**
— sebelum apa pun disimpan. Sama seperti bug 1: validasi sebelum mutasi.

### Baris 141 — inti perbaikan bug 2

```python
baru = replace(baru, kategori=self.kategori_by_nama(baru.kategori).nama)
```

Bandingkan:

| | Versi lama | Versi baru |
|---|---|---|
| Panggilan | `self.kategori_by_nama(baru.kategori)` | `self.kategori_by_nama(baru.kategori).nama` |
| Hasil dipakai? | **Tidak** (dibuang) | Ya → disimpan ke `baru.kategori` |
| Fungsi | validasi saja | validasi **+ penyeragaman** |

Masalahnya **bukan** "tidak ada validasi" — validasi sudah ada. Yang salah:
**hasil validasi dibuang**. Fungsi mengembalikan objek `Kategori` dengan nama
resmi (`"Elektronik"`), tetapi kode lama tetap menyimpan `baru.kategori` berisi
teks ketikan (`"elektronik"`).

Akibat nyata di `rekap_per_kategori` (baris 77 dan 79):

```python
rekap = {k.nama: [0, 0, 0] ...}              # key = "Elektronik"
baris = rekap.setdefault(b.kategori, ...)    # key = "elektronik" → BARIS BARU
```

Tiga kategori jadi **4 baris rekap**. Terbukti dari tes:

```python
def test_kategori_huruf_kecil_ikut_disearagamkan(self):
    b = self.inv.ubah_barang("ELK-001", kategori="elektronik")
    self.assertEqual(b.kategori, "Elektronik")               # ← dulu GAGAL
    self.assertEqual(len(self.inv.rekap_per_kategori()), 3)   # ← dulu 4
```

### Kenapa `replace` dipanggil dua kali (baris 140 dan 141)?

Karena `Barang` **frozen** — field tidak bisa diubah setelah dibuat. Untuk memakai
nama resmi kategori, kita harus tahu **apa isi `baru.kategori`**, dan itu baru
diketahui setelah objek pertama dibuat. Jadi dua langkah memang perlu.

Bisa ditulis satu `replace` saja:

```python
if "kategori" in perubahan:
    perubahan["kategori"] = self.kategori_by_nama(perubahan["kategori"]).nama
baru = replace(lama, **perubahan)
```

**Tetapi cara itu punya cacat:** kalau pengguna hanya mengubah stok (tidak
menyebut kategori), `baru.kategori` yang lama **tidak dinormalkan**. Data lama
yang mengandung `"elektronik"` akan tetap tidak seragam selamanya. Versi yang
dipakai selalu menormalkan, baik kategori diubah maupun tidak — jadi data lama
ikut rapi begitu diedit.

### Kenapa panggilan `kategori_by_nama` yang terpisah dihapus?

Karena baris 141 sudah memanggilnya. Memanggil dua kali berarti: (1) dua lookup
dict untuk hal yang sama; (2) **dua titik yang bisa lupa diubah** — inilah yang
sebenarnya terjadi pada bug 2 (validasi ada di satu titik, penyeragaman tidak ada
di titik itu). Satu panggilan = satu tempat yang menjamin validasi dan
penyeragaman selalu terjadi bersamaan.

### Baris 142–146 — logika SKU (tidak diubah)

Karena key dict `self.barang` adalah **`sku.casefold()`**, kalau SKU berubah maka
key lama harus dihapus. Kalau tidak, ada dua key menunjuk objek berbeda sementara
satu di antaranya tidak sah. Cek duplikat (baris 143) harus **sebelum** simpan
(baris 146), supaya tidak menimpa barang lain.

---

## Baris 149–152 — `hapus_barang`

```python
def hapus_barang(self, sku):
    b = self.barang_by_sku(sku)
    del self.barang[b.sku.casefold()]
    return b
```

`barang_by_sku` melempar kalau tidak ada → tidak perlu cek manual. `del` memakai
`b.sku.casefold()` (nilai tersimpan), bukan `sku` mentah. Mengembalikan objek
yang dihapus supaya CLI bisa menampilkan namanya.

---

# BAGIAN 10 — Baris 155–177: blok tampilan

Di sini **tidak ada aturan bisnis** — hanya format output.

## Baris 156–157 — `rupiah`

```python
def rupiah(n):
    return "Rp" + f"{n:,}".replace(",", ".")
```

Trik dua langkah: `f"{n:,}"` → `1,442,000` (gaya Inggris), lalu `.replace(",",
".")` → `1.442.000` (gaya Indonesia).

**Kenapa tidak `locale`?** Karena `locale` bergantung pada locale yang terpasang
di mesin; di komputer lain hasilnya bisa berbeda. Cara dua baris ini
**deterministik** di semua platform.

## Baris 160–166 — `tabel`

```python
def tabel(header, rows):
    if not rows:
        return print("  (tidak ada data)")
    rows = [[str(v) for v in r] for r in rows]
    lebar = [max(map(len, kolom)) for kolom in zip(header, *rows)]
    for baris in (header, ["-" * w for w in lebar], *rows):
        print("  " + "  ".join(v.ljust(w) for v, w in zip(baris, lebar)))
```

Bagian paling padat, jadi biasa ditanya.

**Baris 163 — `str(v)` pada semua sel:** supaya `len()` bisa dipakai; `len(45000)`
akan `TypeError`.

**Baris 164 — `zip(header, *rows)`:** `zip` mengelompokkan **per kolom**.
`zip(("SKU","Nama"), ("A","B"), ("C","D"))` → `("SKU","A","C")`, `("Nama","B","D")`.
`*rows` membongkar list of list menjadi argumen terpisah — itulah kenapa bintang
satu dipakai. `max(map(len, kolom))` → lebar = panjang sel terpanjang di kolom itu.

**Baris 165 — `(header, ["-"*w ...], *rows)`:** urutan cetak judul → garis →
data. `.ljust(w)` membuat setiap sel rata kiri selebar kolomnya.

**Keterbatasan jujur:** lebar memakai `len()` karakter, bukan lebar piksel. Untuk
karakter lebar (emoji/CJK), kolom bisa tidak sejajar. Tidak diperbaiki karena data
inventori berisi ASCII.

## Baris 169–173 — `tampil_barang`

```python
def tampil_barang(inv, daftar=None):
    # pakai `is None`, bukan `or` -- list kosong harus tampil kosong, bukan semua
    sumber = inv.barang.values() if daftar is None else daftar
    tabel((...), [(b.sku, b.nama, b.kategori, rupiah(b.harga), b.stok) for b in sumber])
```

**Komentar di baris 170 menjelaskan bug yang pernah terjadi.** Kalau ditulis
`sumber = daftar or inv.barang.values()`, maka **list kosong** (`[]`) dianggap
falsy, sehingga hasil pencarian kosong akan menampilkan **semua barang** —
pengguna mencari "zzz", tidak ketemu, tapi layar menampilkan seluruh inventori.

`is None` membedakan dua keadaan:
- `daftar is None` → tidak ada filter → tampilkan semua;
- `daftar == []` → filter ada tapi hasilnya kosong → tampilkan "(tidak ada data)".

Ini contoh bug halus yang layak disebut kalau ditanya "bug paling menarik".

## Baris 176–177 — `tampil_kategori`

```python
def tampil_kategori(inv):
    tabel(("Kategori",), [(k.nama,) for k in inv.kategori.values()])
```

Perhatikan `(k.nama,)` — **koma di akhir wajib**. Tanpa koma, `(k.nama)` bukan
tuple melainkan ekspresi berkurung, dan `tabel` menerima string sehingga `zip`
mengiterasi per karakter.

---

# BAGIAN 11 — Baris 180–196: blok input

## Baris 181–182 — `tanya`

```python
def tanya(prompt, default=""):
    return input(prompt).strip() or default
```

`or` di sini **tepat** (berbeda dengan baris 170): kalau pengguna menekan Enter
(`""`), pakai `default`. `"" or "x"` → `"x"`.

Kenapa di sini `or` benar tapi di `tampil_barang` salah? Karena di sini yang
diperiksa **string kosong** (tidak informatif), sedangkan di sana **list kosong**
(informatif — artinya "tidak ada hasil").

## Baris 185–192 — `tanya_angka` **(DIPERBAIKI — BUG 3)**

```python
def tanya_angka(prompt, default=None):
    while True:
        jawab = input(prompt).strip()
        if not jawab and default is not None:
            return default
        if jawab.isascii() and jawab.isdigit():      # ← baris 190, diperbaiki
            return int(jawab)
        print("  ! Masukkan angka bulat >= 0")
```

### Kode SEBELUM (baris 183)

```python
if jawab.isdigit():
    return int(jawab)
```

### Kenapa `isdigit()` salah

`str.isdigit()` mengembalikan `True` untuk **digit non-ASCII** yang punya nilai
numerik:

| Karakter | Nama | `isdigit()` | `int()` |
|----------|------|-------------|---------|
| `"5"` | digit ASCII | True | 5 ✓ |
| `"²"` | superscript two (U+00B2) | **True** | **ValueError** |
| `"³"` | superscript three | True | ValueError |
| `"½"` | vulgar fraction | False | – |

Jadi `"²".isdigit()` → `True`, lalu `int("²")` melempar:

```
ValueError: invalid literal for int() with base 10: '²'
```

Karena tidak tertangkap, program **berhenti**. Loop `while True` tidak menolong:
exception terjadi **di dalam** loop, bukan mengulang.

### Kenapa `isascii() and isdigit()`, bukan `try/except`

| Pendekatan | Kelebihan | Kekurangan |
|-----------|-----------|------------|
| `isascii() and isdigit()` | satu baris, tanpa exception, niat jelas | tolak angka unicode (memang tidak diinginkan) |
| `try: int(jawab) except ValueError` | menerima semua bentuk | **menerima `"-5"`, `"+3"`, `"1_000"`** — melanggar aturan ">= 0" |

`int("-5")` berhasil, padahal stok negatif harus ditolak. `isascii()` membatasi ke
digit 0–9 murni, konsisten dengan pesan error yang sudah ada:
`"! Masukkan angka bulat >= 0"`.

### Baris 188 — `default is not None`

Bukan `if not jawab and default`, karena `default=0` adalah nilai sah: `if default`
akan menganggap `0` sebagai "tidak ada default". Bug klasik nilai falsy di Python.

### Bukti tes

```python
def test_menolak_superscript_dua_lalu_minta_ulang(self):
    with patch("builtins.input", side_effect=["\u00b2", "5"]):   # "²" lalu "5"
        hasil = main.tanya_angka("Angka: ")
    self.assertEqual(hasil, 5)     # ← dulu ValueError, program berhenti
```

## Baris 195–196 — `konfirmasi`

```python
def konfirmasi(prompt):
    return input(f"{prompt} [y/n]: ").strip().lower() == "y"
```

`.lower()` (bukan `.casefold()`) karena hanya butuh `Y`/`y`. Hanya `"y"` yang
dianggap ya — `"yes"` ditolak. Batasan yang disengaja: prompt-nya `[y/n]`.

---

# BAGIAN 12 — Baris 199–269: aksi menu (CLI)

**Aturan yang dijaga:** semua fungsi di blok ini hanya
**tanya → panggil method Inventory → cetak**. Tidak ada aturan data di sini.

| Baris | Fungsi | Catatan |
|-------|--------|---------|
| 200–201 | `aksi_lihat` | `daftar=None` → tampilkan semua |
| 204–205 | `aksi_cari` | pencarian di `Inventory.cari_barang` |
| 208–215 | `aksi_tambah` | kategori ditampilkan **sebelum** ditanya |
| 218–227 | `aksi_ubah` | nilai lama jadi default → Enter = tidak berubah |
| 230–236 | `aksi_hapus` | `barang_by_sku` dipanggil **sebelum** konfirmasi |
| 239–241 | `aksi_kategori_tambah` | validasi di `tambah_kategori` |
| 244–248 | `aksi_kategori_ubah` | validasi di `ubah_kategori` |
| 251–258 | `aksi_kategori_hapus` | **DIPERBAIKI — BUG 4** |
| 261–268 | `aksi_laporan` | semua angka dari method Inventory |

## Baris 208–215 — `aksi_tambah`

```python
sku, nama = tanya("SKU: "), tanya("Nama: ")
tampil_kategori(inv)
kategori = tanya("Kategori: ")
harga = tanya_angka("Harga (Rp): ", 0)
stok = tanya_angka("Stok: ", 0)
b = inv.tambah_barang(sku, nama, kategori, harga, stok)
```

Kategori ditampilkan **sebelum** ditanya, supaya pengguna tahu pilihan yang sah.
Validasi (kategori ada? SKU bentrok?) semuanya di `tambah_barang`.

## Baris 218–227 — `aksi_ubah`

Pola "kosongkan = nilai tetap" diwujudkan oleh `default` di `tanya` — nilai lama
dipakai sebagai default, sehingga Enter berarti "jangan ubah".

## Baris 230–236 — `aksi_hapus`

`barang_by_sku` dipanggil **sebelum** konfirmasi — jadi pola yang sama dengan bug
4 sudah benar di sini sejak awal. Ini bukti tambahan bahwa bug 4 memang
ketidakkonsistenan, bukan salah paham konsep.

## Baris 251–258 — `aksi_kategori_hapus` **(DIPERBAIKI — BUG 4)**

```python
def aksi_kategori_hapus(inv):
    nama = tanya("  Nama kategori yang dihapus: ")
    inv.kategori_by_nama(nama)          # ← baris 253, BARU
    if konfirmasi(f"  Hapus kategori '{nama}'?"):
        inv.hapus_kategori(nama)
        print("  OK: kategori dihapus")
    else:
        print("  Dibatalkan")
```

### Kode SEBELUM

```python
def aksi_kategori_hapus(inv):
    nama = tanya("  Nama kategori yang dihapus: ")
    if konfirmasi(f"  Hapus kategori '{nama}'?"):
        inv.hapus_kategori(nama)
        print("  OK: kategori dihapus")
    else:
        print("  Dibatalkan")
```

### Masalahnya

```
  Nama kategori yang dihapus: Tidak Ada
  Hapus kategori 'Tidak Ada'? [y/n]: y      ← pengguna menjawab
  ! Kategori 'Tidak Ada' tidak ada          ← baru error
```

Bukan sekadar tampilan. Kalau pengguna menjawab `n`, program mencetak
`"Dibatalkan"` — memberi kesan operasi dibatalkan **oleh pengguna**, padahal
kategorinya **memang tidak pernah ada**. Dua keadaan berbeda dilaporkan sebagai
satu.

### Baris 253 — panggil validasi lebih dulu

`jalankan_menu` (baris 312–316) sudah menangkap `ValueError`, jadi error muncul
**sebelum** konfirmasi.

### Apakah ini melanggar "logika bisnis hanya di Inventory"?

**Tidak.** `kategori_by_nama` adalah **query baca murni**: tidak memutasi, tidak
punya aturan baru, hanya `dict.get` + `raise`. Yang ditambahkan di CLI adalah
**urutan pemanggilan**, bukan aturan.

Aturan "kategori tidak ada → error" tetap didefinisikan di class. CLI hanya
memanggilnya di titik yang benar. Urutan interaksi (kapan bertanya, kapan
memvalidasi) memang wilayah CLI — model data tidak tahu apa itu "konfirmasi".

### Kenapa tidak `hapus_kategori` yang dipanggil dua kali?

Karena `hapus_kategori` **memutasi** (baris 121: `self.kategori.pop(...)`).
Memanggilnya sebelum konfirmasi akan **benar-benar menghapus** kategori sebelum
pengguna menyetujui — lebih buruk daripada bug aslinya.

### Bukti tes

```python
def test_kategori_tidak_ada_error_tanpa_konfirmasi(self):
    with patch("builtins.input", return_value="Tidak Ada"), \
         patch("main.konfirmasi") as konfirmasi_mock:
        with self.assertRaises(ValueError):
            main.aksi_kategori_hapus(self.inv)
    konfirmasi_mock.assert_not_called()      # ← dulu: dipanggil
```

---

# BAGIAN 13 — Baris 271–335: menu

## Baris 272 — `SUBMENU = object()`

```python
SUBMENU = object()  # aksi yang punya loop sendiri: tidak butuh layar hasil
```

**Kenapa `object()`, bukan `True`/`"submenu"`?** Karena `object()` menghasilkan
objek **unik** yang tidak bisa dibandingkan dengan nilai lain secara tidak
sengaja. Kalau memakai `True`, aksi yang kebetulan mengembalikan `True` akan salah
dianggap submenu.

Dipakai di baris 313 dengan `is` (bukan `==`). `is` membandingkan **identitas
objek** — tepat untuk sentinel.

## Baris 280–294 — dua dict menu

**Kenapa dict, bukan if/elif?**
1. Menu dibangun dengan **loop** (baris 303), jadi menambah menu = satu baris data;
2. Pengecekan `pilihan in opsi` (baris 309) menjadi O(1);
3. Menu dan aksi tinggal di satu tempat.

Nilai tuple `(label, aksi)` memisahkan teks yang ditampilkan dari fungsi yang
dijalankan.

## Baris 297–319 — `jalankan_menu`

```python
def jalankan_menu(judul, opsi, inv, tampilan=None):
    """Menu penuh -> aksi -> layar hasil yang isinya cuma "0. Kembali" -> menu lagi."""
    while True:                                              # 299
        print(f"\n== {judul} ==")
        if tampilan:                                         # 301
            tampilan(inv)
        for kunci, (label, _) in opsi.items():               # 303
            print(f"  {kunci}. {label}")
        print("  0. Kembali")                                # 305
        pilihan = input("Pilih: ").strip()                   # 306
        if pilihan == "0":                                   # 307
            return
        if pilihan not in opsi:                              # 309
            print("  ! Pilihan tidak ada")
            continue                                         # 311
        try:                                                 # 312
            if opsi[pilihan][1](inv) is SUBMENU:             # 313
                continue
        except ValueError as e:                              # 315
            print(f"  ! {e}")                                # 316
        while input(...).strip() != "0":                     # 318
            print("  ! Masukkan 0 untuk kembali")            # 319
```

### Baris 315 — hanya `ValueError` yang ditangkap

Itu **disengaja**: `ValueError` adalah satu-satunya exception yang dipakai sebagai
sinyal aturan bisnis (`raise ValueError` di class). Bug tak terduga (`TypeError`,
`KeyError`) **tidak** ditangkap, sehingga tetap muncul sebagai traceback — lebih
baik terlihat saat pengembangan daripada disembunyikan. Menangkap `Exception` di
sini akan menyembunyikan bug.

### Baris 306 vs 318 — kenapa `input` di dua tempat?

Baris 318 adalah "layar hasil": setelah aksi selesai, layar hanya menampilkan
"0. Kembali". Ini membuat hasil aksi (mis. tabel barang) tidak langsung tertimpa
menu berikutnya. Submenu melewatinya lewat `continue` di baris 314.

### Baris 301–302 — `if tampilan:`
Submenu kategori menampilkan daftar kategori di atas menunya, sehingga pengguna
tahu nama apa yang ada tanpa harus keluar.

## Baris 322–335 — `main` dan guard

### `if __name__ == "__main__":`

Memastikan `main()` hanya jalan kalau file dieksekusi langsung. **Ini yang
memungkinkan `test_inventory.py` meng-import `main`** tanpa menjalankan menu —
tanpa guard ini, tes akan menggantung menunggu input. Poin bagus kalau ditanya
"kenapa tesnya bisa jalan tanpa muncul menu".

### `except (KeyboardInterrupt, EOFError)`

`KeyboardInterrupt` = Ctrl+C; `EOFError` = Ctrl+D / input habis. Keduanya
ditangkap supaya keluar dengan pesan sopan, bukan traceback panjang. Exception
lain **tidak** ditangkap — konsisten dengan baris 315.

---

# BAGIAN 14 — Rangkuman 4 bug

| # | Fungsi | Baris | Akar masalah | Perbaikan |
|---|--------|-------|--------------|-----------|
| 1 | `ubah_kategori` | 94–109 | `pop()` sebelum validasi → data hilang saat gagal | validasi dulu, mutasi kemudian; `del` dibungkus kondisi |
| 2 | `ubah_barang` | 133–147 | hasil `kategori_by_nama()` dibuang → teks mentah tersimpan | `.nama` disimpan; strip `sku`/`nama` |
| 3 | `tanya_angka` | 190 | `isdigit()` menerima `"²"` → `int()` crash | `isascii() and isdigit()` |
| 4 | `aksi_kategori_hapus` | 253 | konfirmasi sebelum cek kategori | `kategori_by_nama` dipanggil dulu |

## Diff lengkap (16 tambah, 8 hapus)

```diff
--- a/main.py
+++ b/main.py
@@ baris 94–109: ubah_kategori
-        lama = self.kategori.pop(nama_lama.strip().casefold(), None)
-        if not lama:
-            raise ValueError(f"Kategori '{nama_lama}' tidak ada")
+        lama = self.kategori_by_nama(nama_lama)
+        kunci_lama = lama.nama.casefold()
         nama_baru = nama_baru.strip()
-        if nama_baru.casefold() in self.kategori:
+        kunci_baru = nama_baru.casefold()
+        if kunci_baru in self.kategori and kunci_baru != kunci_lama:
             raise ValueError(f"Kategori '{nama_baru}' sudah ada")
-        self.kategori[nama_baru.casefold()] = baru = replace(lama, nama=nama_baru)
+        baru = replace(lama, nama=nama_baru)  # memicu validasi nama kosong
+        if kunci_baru != kunci_lama:
+            del self.kategori[kunci_lama]
+        self.kategori[kunci_baru] = baru
         for sku, b in self.barang.items():
-            if b.kategori.casefold() == lama.nama.casefold():
+            if b.kategori.casefold() == kunci_lama:
                 self.barang[sku] = replace(b, kategori=baru.nama)

@@ baris 133–147: ubah_barang
         lama = self.barang_by_sku(sku_lama)
+        if "sku" in perubahan:
+            perubahan["sku"] = perubahan["sku"].strip()
+        if "nama" in perubahan:
+            perubahan["nama"] = perubahan["nama"].strip()
         baru = replace(lama, **perubahan)
-        self.kategori_by_nama(baru.kategori)
+        baru = replace(baru, kategori=self.kategori_by_nama(baru.kategori).nama)

@@ baris 190: tanya_angka
-        if jawab.isdigit():
+        if jawab.isascii() and jawab.isdigit():

@@ baris 253: aksi_kategori_hapus
     nama = tanya("  Nama kategori yang dihapus: ")
+    inv.kategori_by_nama(nama)          # error "tidak ada" muncul sebelum konfirmasi
     if konfirmasi(f"  Hapus kategori '{nama}'?"):
```

---

# BAGIAN 15 — Pertanyaan dosen yang mungkin muncul

### "Di mana aturan bisnisnya, dan kenapa CLI tidak boleh punya?"

Aturan bisnis ada di **baris 40–152** (`class Inventory`). Semua `raise ValueError`
yang menyangkut data ada di situ. CLI (baris 199–269) hanya
tanya → panggil method → cetak.

Keuntungannya nyata: aturan yang sama otomatis berlaku untuk tes, untuk pemanggil
program lain, dan untuk versi web nanti. Kalau aturan ditaruh di CLI, logika itu
hilang begitu antarmuka berubah.

### "Kenapa `is not None` di baris 170 dan 188, bukan `or`?"

Karena `or` memperlakukan nilai falsy sebagai "tidak ada":

- baris 170: list kosong `[]` adalah hasil pencarian yang **sah** → dengan `or`,
  hasil kosong berubah jadi "tampilkan semua" (bug menyesatkan);
- baris 188: `default=0` adalah nilai sah → dengan `if default`, angka 0 dianggap
  "tidak ada default".

Contoh bug halus Python yang layak disebut.

### "Bagaimana membuktikan perbaikan benar, bukan kebetulan lulus?"

Tes dijalankan **dua kali** — terhadap kode lama dan kode baru:

```bash
# kode lama
mkdir -p /tmp/old && cd /root/Inventory-BK-Python
git show HEAD~1:main.py > /tmp/old/main.py
cp test_inventory.py /tmp/old/
cd /tmp/old && python3 -m unittest test_inventory
# FAILED (failures=5, errors=1)

# kode sekarang
cd /root/Inventory-BK-Python && python3 -m unittest test_inventory
# OK (13 tes)
```

Kalau tes hanya lulus di kode baru, kita tidak tahu apakah tes itu benar-benar
menguji bug. Sudah dijalankan, hasilnya sesuai.

### "Kenapa `frozen=True`?"

Supaya data tidak bisa berubah setengah jalan. Dengan frozen, satu-satunya cara
mengubah adalah `replace()` yang selalu membuat objek **baru** — jadi tidak ada
objek tertinggal dalam keadaan tidak sah. Ini yang membuat bug 1 bisa diperbaiki
hanya dengan mengurutkan baris, tanpa rollback.

### "Bedanya `casefold()` dan `lower()`?"

`lower()` hanya huruf besar→kecil. `casefold()` lebih agresif, dirancang untuk
perbandingan case-insensitive (`"ß".casefold()` → `"ss"`). Seluruh kode memakai
`casefold()` supaya konsisten.

### "Kenapa `Barang.kategori` bertipe `str`, bukan objek `Kategori`?"

Agar tidak ada dua sumber kebenaran yang perlu disinkronkan. Konsekuensinya:
`ubah_kategori` **wajib** memperbarui semua barang (baris 106–108). Risikonya
ditutup dengan aturan: hanya `tambah_barang` (129) dan `ubah_barang` (141) yang
boleh menulis `kategori`, dan keduanya menormalkan ke `.nama` resmi.

### "Kenapa `pop` dihapus di bug 1, tapi tetap dipakai di `hapus_kategori`?"

Karena konteksnya berbeda. Di bug 1, `pop` dipakai di **awal** fungsi sebelum
validasi, sehingga kegagalan validasi meninggalkan data yang sudah terhapus. Di
`hapus_kategori` (baris 121), `pop` adalah **operasi terakhir** setelah semua
pengecekan lolos — efek sampingnya memang tujuan fungsi itu.

### "Apakah ada bagian yang belum optimal?"

Ada, dan saya akui:

1. **`tambah_barang` memanggil `kategori_by_nama` dua kali** (baris 125 dan 129).
   Bisa diringkas dengan menyimpan hasilnya. Tidak diubah karena di luar lingkup
   perbaikan dan biayanya satu lookup dict.
2. **`hapus_kategori` memakai pola `get` manual** (baris 112) alih-alih
   `kategori_by_nama`. Keduanya sah; perbedaan ini warisan kode lama.
3. **`tabel` mengukur lebar dengan `len()` karakter**, bukan lebar piksel, jadi
   karakter lebar (emoji/CJK) membuat kolom tidak sejajar.
4. **Data hanya di memori** — tutup program = reset. Sudah dinyatakan di header
   aplikasi (baris 325), jadi itu batasan yang disengaja, bukan kelalaian.

Menyebut batasan sendiri lebih baik daripada ditanya.

---

# BAGIAN 16 — Lampiran: 13 tes

| # | Nama tes | Bug | Yang dibuktikan |
|---|----------|-----|-----------------|
| 1 | `test_nama_sudah_ada_gagal_tanpa_merusak_data` | 1 | data utuh saat nama bentrok |
| 2 | `test_nama_kosong_gagal_tanpa_merusak_data` | 1 | data utuh saat nama kosong |
| 3 | `test_ganti_huruf_besar_kecil_saja_boleh` | 1 | `Makanan`→`makanan` boleh |
| 4 | `test_ganti_ke_nama_baru_membawa_semua_barang` | 1 | semua barang ikut pindah |
| 5 | `test_kategori_tidak_ada_tetap_error` (UbahKategori) | 1 | tidak ada regresi |
| 6 | `test_kategori_huruf_kecil_ikut_disearagamkan` | 2 | rekap tetap 3 baris |
| 7 | `test_sku_dan_nama_dirapikan` | 2 | strip bekerja |
| 8 | `test_kategori_tidak_ada_tetap_error` (UbahBarang) | 2 | tidak ada regresi |
| 9 | `test_menolak_superscript_dua_lalu_minta_ulang` | 3 | `"²"` ditolak, minta ulang |
| 10 | `test_menerima_angka_biasa` | 3 | `"12"` diterima |
| 11 | `test_default_dipakai_saat_kosong` | 3 | default tetap jalan |
| 12 | `test_kategori_tidak_ada_error_tanpa_konfirmasi` | 4 | konfirmasi tidak dipanggil |
| 13 | `test_kategori_ada_meminta_konfirmasi` | 4 | perilaku normal tetap jalan |

Hasil: `Ran 13 tests in 0.005s — OK`
