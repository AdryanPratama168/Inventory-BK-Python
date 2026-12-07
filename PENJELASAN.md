# PENJELASAN KODE — untuk yang belum pernah ngoding

File ini menjelaskan `main.py` **dari nol**. Tidak perlu paham Python dulu.
Dibaca berurutan, dari atas ke bawah.

---

## Bagian 0 — Konsep dasar yang wajib tahu dulu

Sebelum masuk ke kode, ada 8 istilah. Ini semua yang kamu butuhkan.

| Istilah | Artinya | Analogi |
|---|---|---|
| **Variabel** | Nama untuk menyimpan sesuatu | Kotak berlabel |
| **Nilai / value** | Isi kotaknya | `"Elektronik"`, `12`, `True` |
| **Fungsi** | Blok kode yang bisa dipanggil berkali-kali | Resep masakan |
| **List** | Deretan nilai berurutan, ditulis `[...]` | Barisan antre |
| **Dictionary / dict** | Pasangan "kunci → nilai", ditulis `{...}` | Buku telepon: nama → nomor |
| **Class** | Cetakan untuk membuat objek | Cetakan kue |
| **Objek** | Hasil cetakan dari class | Kue yang sudah jadi |
| **Perulangan / loop** | Mengulang kode | `while` = ulangi terus |

Contoh singkat, biar kebayang:

```python
nama = "Kabel HDMI"          # variabel bernama 'nama', isinya teks
harga = 45000                # variabel bernama 'harga', isinya angka
barang = ["Kabel", "Mouse"]  # list: dua teks berurutan
stok = {"ELK-001": 12}       # dict: kunci "ELK-001" nilainya 12
```

Tiga tanda baca yang sering bikin bingung:

- `#` → komentar. Semua di kanan `#` diabaikan Python. Cuma catatan untuk manusia.
- `"..."` → teks (disebut **string**).
- `f"..."` → teks yang bisa disisipi variabel di dalam `{ }`.

```python
sku = "ELK-001"
print(f"SKU barang: {sku}")   # hasil: SKU barang: ELK-001
```

---

## Bagian 1 — 14 baris pertama: dokumen dan alat yang dipinjam

```python
"""Inventory BK — sistem inventory barang ..."""
```

Tiga tanda kutip di paling atas = **docstring**. Fungsinya sama seperti komentar,
tapi khusus menjelaskan "file ini isinya apa". Python mengabaikannya saat jalan.

```python
import sys
from dataclasses import dataclass, replace
```

`import` artinya "pinjam alat dari Python". Yang dipinjam di `main.py`:

- **`dataclass`, `replace`** → alat pembuat "cetakan data" (dijelaskan di Bagian 3).

File `selfcheck.py` punya import sendiri:

```python
from main import DUMMY_BARANG, Inventory
```

Artinya: "ambil `DUMMY_BARANG` dan `Inventory` dari file `main.py`". Jadi uji
memakai kode yang sama persis dengan aplikasi — kalau aplikasi rusak, uji ikut
menangkapnya.

---

## Bagian 2 — Data dummy: isi awal aplikasi

```python
DUMMY_KATEGORI = ["Elektronik", "Alat Tulis", "Makanan"]

DUMMY_BARANG = [
    ("ELK-001", "Kabel HDMI 2m", "Elektronik", 45_000, 12),
    ("ELK-002", "Mouse Wireless", "Elektronik", 120_000, 3),
    ...
]
```

**Ini kuncinya, baca pelan-pelan.**

`DUMMY_KATEGORI` adalah list berisi 3 teks — tiga kategori awal.

`DUMMY_BARANG` adalah list yang isinya **tuple**. Tuple = deretan nilai yang
tidak bisa diubah, ditulis `( ... )`. Setiap baris adalah satu barang, dengan
urutan tetap:

```
( SKU,     Nama,           Kategori,    Harga,  Stok )
( "ELK-001","Kabel HDMI 2m","Elektronik",45_000, 12  )
```

Jadi `45_000` itu sama dengan `45000` — garis bawah cuma pemisah biar mata
mudah membaca angka besar. Python mengabaikannya.

**Kenapa dinamai `DUMMY_`?** Karena ini cuma isi awal ("dummy" = data contoh).
Nanti saat program jalan dan kamu menambah barang, **list ini tidak berubah**.
Yang berubah adalah salinan di memori. Tutup program → balik ke data dummy ini.

---

## Bagian 3 — `@dataclass`: cetakan data

```python
@dataclass(frozen=True)
class Kategori:
    nama: str

    def __post_init__(self):
        if not self.nama.strip():
            raise ValueError("Nama kategori tidak boleh kosong")
```

Bacanya begini:

**`class Kategori:`** → membuat cetakan bernama `Kategori`.

**`nama: str`** → cetakan ini punya satu isian bernama `nama`, isinya teks
(`str` = string).

**`@dataclass`** (baris di atas `class`) → dekorator. Anggap saja ini "mode
otomatis": Python akan membuatkan sendiri fungsi untuk mengisi data, membandingkan
dua objek, dan mencetaknya. Tanpa ini, kamu harus menulis ~10 baris manual.

**`frozen=True`** → datanya **beku**, tidak bisa diubah setelah dibuat. Kalau
kamu coba `kategori.nama = "lain"`, Python langsung error. Ini sengaja: supaya
perubahan data selalu lewat `Inventory` (Bagian 4), bukan diubah sembarangan.

**`__post_init__`** → fungsi khusus yang **otomatis dijalankan** setiap kali
objek baru dibuat. Namanya sudah ditentukan Python (dua garis bawah di depan
dan belakang), tidak boleh diganti.

Isinya:

```python
if not self.nama.strip():
    raise ValueError("Nama kategori tidak boleh kosong")
```

- `self` = "objek ini sendiri". `self.nama` = isian nama milik objek ini.
- `.strip()` = buang spasi di kiri-kanan. Jadi `"   "` jadi `""`.
- `if not ...` = "kalau kosong".
- `raise ValueError(...)` = **menghentikan proses dan melempar pesan error**.

Jadi: kalau kamu coba bikin kategori bernama spasi saja, program menolak.
Pesan errornya nanti ditangkap dan ditampilkan rapi (Bagian 8).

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

Sama polanya, tapi 5 isian. `int` = bilangan bulat.

`min(self.harga, self.stok)` = ambil angka terkecil dari keduanya.
Kalau yang terkecil saja negatif, berarti ada yang negatif → tolak.

**Perhatikan `kategori: str`.** Isinya **nama kategori**, bukan nomor. Ini
keputusan desain yang penting: barang tidak menyimpan "kategori nomor 3", tapi
menyimpan `"Makanan"` langsung. Jadi tidak ada nomor yang bisa bergeser.

---

## Bagian 4 — `class Inventory`: otak aplikasi

```python
class Inventory:
    def __init__(self):
        self.kategori = {}
        self.barang = {}
        for nama in DUMMY_KATEGORI:
            self.tambah_kategori(nama)
        for sku, nama, kat, harga, stok in DUMMY_BARANG:
            self.tambah_barang(sku, nama, kat, harga, stok)
```

**`__init__`** → fungsi yang otomatis jalan **sekali** saat objek dibuat.
Di sinilah isi awal dimasukkan.

**`self.kategori = {}`** → kotak kosong berbentuk dict. Nanti isinya:

```python
{"elektronik": Kategori("Elektronik"), "makanan": Kategori("Makanan"), ...}
```

**Kenapa kuncinya huruf kecil semua?** Supaya "Makanan", "makanan", "MAKANAN"
dianggap sama. Caranya dengan `.casefold()` (mirip `.lower()` tapi lebih benar
untuk semua bahasa). Dengan begitu `makanan` dan `Makanan` tidak bisa jadi dua
kategori berbeda.

`self.barang = {}` → sama, tapi kuncinya SKU:
`{"elk-001": Barang(...)}`.

**Loop pengisian:**

```python
for sku, nama, kat, harga, stok in DUMMY_BARANG:
    self.tambah_barang(sku, nama, kat, harga, stok)
```

`for ... in ...` = "untuk setiap item di dalam list, lakukan ini".

Karena isi `DUMMY_BARANG` adalah tuple 5 nilai, kita bisa membongkarnya langsung
jadi 5 variabel sekaligus. Jadi baris pertama tuple masuk ke `sku`, kedua ke
`nama`, dst. Ini disebut **unpacking**.

**Penting:** `self.tambah_barang(...)` dipanggil, bukan menulis langsung ke dict.
Artinya data dummy pun harus lolos validasi yang sama dengan data yang kamu
ketik sendiri. Tidak ada jalan pintas.

### Fungsi-fungsi pengambil data

```python
def kategori_by_nama(self, nama):
    k = self.kategori.get(nama.strip().casefold())
    if not k:
        raise ValueError(f"Kategori '{nama}' tidak ada")
    return k
```

- `def` = membuat fungsi.
- `self` = objek Inventory ini (wajib ada di setiap fungsi dalam class).
- `nama` = yang dikirim pemanggil.
- `.get(kunci)` = cari di dict. Kalau tidak ada, hasilnya `None` (bukan error).
- `if not k:` = kalau hasilnya `None`/kosong → lempar error yang ramah.
- `return k` = kembalikan hasilnya ke pemanggil.

```python
def barang_by_sku(self, sku):
    b = self.barang.get(sku.strip().casefold())
    if not b:
        raise ValueError(f"Barang dengan SKU '{sku}' tidak ada")
    return b
```

Pola identik. Dua fungsi ini yang membuat aplikasi bisa mencari barang hanya
dengan SKU — tanpa nomor ID.

### Fungsi pencarian

```python
def cari_barang(self, kata=""):
    kata = kata.strip().casefold()
    return [b for b in self.barang.values()
            if kata in b.nama.casefold() or kata in b.sku.casefold()]
```

Baris `[ ... for b in ... if ... ]` disebut **list comprehension** — cara
singkat menulis loop yang menghasilkan list. Kalau ditulis panjang:

```python
hasil = []
for b in self.barang.values():
    if kata in b.nama.casefold() or kata in b.sku.casefold():
        hasil.append(b)
return hasil
```

Artinya: "untuk setiap barang, kalau kata kunci ada di nama ATAU di SKU, masukkan
ke hasil".

`.values()` = ambil semua isi dict tanpa kuncinya.

`kata` yang kosong (`""`) selalu "ada di dalam" teks apa pun, jadi input kosong
otomatis menampilkan semua barang. Itu perilaku yang diinginkan.

### Hitung total

```python
def total_nilai(self):
    return sum(b.harga * b.stok for b in self.barang.values())
```

`sum(...)` = jumlahkan semuanya. Isinya: untuk setiap barang, harga × stok,
lalu dijumlahkan semua. Inilah "total nilai persediaan".

### CRUD Kategori — Create

```python
def tambah_kategori(self, nama):
    nama = nama.strip()
    if nama.casefold() in self.kategori:
        raise ValueError(f"Kategori '{nama}' sudah ada")
    k = Kategori(nama)
    self.kategori[nama.casefold()] = k
    return k
```

Urutannya:
1. Buang spasi di kiri-kanan.
2. Kalau kuncinya sudah ada di dict → tolak (tidak boleh duplikat).
3. Buat objek `Kategori` (validasi otomatis jalan di sini).
4. Simpan ke dict dengan kunci huruf kecil.
5. Kembalikan objeknya ke pemanggil.

### CRUD Kategori — Update (yang paling rumit, tapi masuk akal)

```python
def ubah_kategori(self, nama_lama, nama_baru):
    lama = self.kategori.pop(nama_lama.strip().casefold(), None)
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

Baris per baris:

- `.pop(kunci, None)` = **ambil sekaligus hapus** dari dict. Kalau tidak ada,
  hasilnya `None` (tidak error, karena kita beri nilai cadangan `None`).
- `.pop()` di sini dipakai untuk mengambil data lama **sekaligus** mengosongkan
  slotnya, supaya nanti tidak bentrok saat kunci baru dipasang.
- `replace(lama, nama=nama_baru)` = **alat dari dataclass**: membuat objek baru
  yang sama persis, hanya `nama`-nya diganti. Objek lama tidak berubah (karena
  `frozen`). Ini cara resmi mengubah data beku.
- Simpan dengan kunci baru.
- **Loop terakhir itu wajib:** setiap barang yang kategorinya kategori lama,
  dibuatkan salinan baru dengan nama kategori baru.

Kenapa wajib? Karena barang menyimpan **nama** kategori. Kalau kategori
"Makanan" diganti jadi "Makanan Segar", tapi barang-barangnya masih menyimpan
teks "Makanan", data jadi tidak nyambung. Loop ini yang menyambungkannya.

Kalau kamu pakai nomor ID untuk kategori, loop ini tidak perlu. Tapi kamu harus
menerima risiko nomor bergeser. Dua pilihan, dua konsekuensi — ini yang tadi
kita diskusikan.

### CRUD Kategori — Delete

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

Ini aturan bisnisnya: **kategori tidak boleh dihapus kalau masih ada barangnya.**

- `dipakai` = daftar barang yang kategorinya = kategori ini.
- `dipakai[:3]` = ambil maksimal 3 pertama (biar pesan error tidak kepanjangan).
- `", ".join(...)` = gabungkan list teks jadi satu teks dipisah koma.
- `len(dipakai)` = jumlah barangnya.

Kalau tidak ada yang memakai, baru dihapus.

### CRUD Barang — Create

```python
def tambah_barang(self, sku, nama, kategori, harga, stok=0):
    self.kategori_by_nama(kategori)
    if sku.strip().casefold() in self.barang:
        raise ValueError(f"SKU '{sku}' sudah dipakai barang lain")
    b = Barang(sku.strip(), nama.strip(),
               self.kategori_by_nama(kategori).nama, harga, stok)
    self.barang[b.sku.casefold()] = b
    return b
```

`stok=0` artinya: kalau pemanggil tidak mengirim stok, otomatis dianggap 0.
Ini **nilai bawaan** (default).

Tiga penjagaan:
1. Kategori harus ada (baris 1).
2. SKU belum dipakai.
3. Objek `Barang` dibuat → validasi harga/stok ≥ 0 dan nama tidak kosong
   otomatis jalan.

### CRUD Barang — Update

```python
def ubah_barang(self, sku_lama, **perubahan):
    lama = self.barang_by_sku(sku_lama)
    baru = replace(lama, **perubahan)
    self.kategori_by_nama(baru.kategori)
    if baru.sku.casefold() != lama.sku.casefold():
        if baru.sku.casefold() in self.barang:
            raise ValueError(f"SKU '{baru.sku}' sudah dipakai barang lain")
        del self.barang[lama.sku.casefold()]
    self.barang[baru.sku.casefold()] = baru
    return baru
```

**`**perubahan`** = menerima jumlah argumen berapa pun sebagai dict. Jadi kamu
bisa panggil:

```python
ubah_barang("ELK-002", stok=2)                       # ubah stok saja
ubah_barang("ELK-002", nama="Mouse", harga=90000)    # ubah dua hal
```

`replace(lama, **perubahan)` = buat salinan dengan field yang disebut saja yang
diganti, sisanya tetap. Inilah sebabnya pemanggil tidak perlu mengirim semua
field.

`del self.barang[...]` = hapus dari dict. Ini hanya jalan kalau **SKU diganti**,
supaya tidak ada dua entri (kunci lama dan kunci baru) untuk barang yang sama.

### CRUD Barang — Delete

```python
def hapus_barang(self, sku):
    b = self.barang_by_sku(sku)
    del self.barang[b.sku.casefold()]
    return b
```

Cari dulu (supaya SKU yang tidak ada menghasilkan error yang jelas, bukan
`KeyError` yang membingungkan), baru hapus.

---

## Bagian 5 — Tampilan: mengubah data jadi tabel rapi

```python
def rupiah(n):
    return "Rp" + f"{n:,}".replace(",", ".")
```

- `f"{n:,}"` = angka dengan pemisah ribuan gaya Inggris: `45000` → `45,000`.
- `.replace(",", ".")` = ganti koma jadi titik: `45,000` → `45.000`.
- Depan diberi `"Rp"` → `Rp45.000`.

```python
def tabel(header, rows):
    if not rows:
        return print("  (tidak ada data)")
    rows = [[str(v) for v in r] for r in rows]
    lebar = [max(map(len, kolom)) for kolom in zip(header, *rows)]
    for baris in (header, ["-" * w for w in lebar], *rows):
        print("  " + "  ".join(v.ljust(w) for v, w in zip(baris, lebar)))
```

Ini yang bikin kolom rata. Tiga langkah:

1. **`if not rows`** → kalau tidak ada data, cetak "(tidak ada data)" dan berhenti.
   `return` di sini penting: fungsinya berhenti, tidak lanjut ke bawah.
2. **`str(v)`** → semua nilai diubah jadi teks, karena teks bisa diukur panjangnya.
3. **`lebar`** → cari lebar kolom. `zip(header, *rows)` = gabungkan header dengan
   setiap baris per kolom, jadi kita dapat "kolom 1 isinya apa saja", "kolom 2
   isinya apa saja", dst. `map(len, ...)` = ukur panjang tiap isi. `max(...)` =
   ambil yang terpanjang. Hasilnya: lebar kolom = isi terpanjang di kolom itu.
4. **Cetak 3 lapis:** judul kolom, garis `-------`, lalu semua baris data.
   `v.ljust(w)` = tempel teks ke kiri, tambah spasi di kanan sampai selebar `w`.
   `"  ".join(...)` = gabungkan dengan dua spasi sebagai pemisah.

Kalau bingung, cukup tahu satu hal: **fungsi ini menerima judul kolom + isi
baris, lalu mencetak tabel yang rata.** Detailnya tidak perlu dihafal.

```python
def tampil_barang(inv, daftar=None):
    sumber = inv.barang.values() if daftar is None else daftar
    tabel(("SKU", "Nama", "Kategori", "Harga", "Stok"),
          [(b.sku, b.nama, b.kategori, rupiah(b.harga), b.stok) for b in sumber])
```

Ini penerjemah: objek `Barang` → baris tabel.

**Baris `sumber = ... if ... else ...`** adalah perbaikan bug yang penting.
Sebelumnya tertulis `daftar or inv.barang.values()`. Masalahnya: list kosong
`[]` dianggap "salah" oleh Python, jadi `[] or semua` menghasilkan **semua**.
Akibatnya, pencarian yang tidak menemukan apa pun malah menampilkan seluruh data.
Sekarang: hanya kalau `daftar` benar-benar `None` (tidak dikirim) kita tampilkan
semua. List kosong tetap kosong. Itulah kenapa `is None` dipakai, bukan `or`.

```python
def tampil_kategori(inv):
    tabel(("Kategori",), [(k.nama,) for k in inv.kategori.values()])
```

Tabel satu kolom. Perhatikan `(k.nama,)` — ada koma di dalam kurung. Koma itu
wajib, karena `("a")` hanyalah teks biasa, sedangkan `("a",)` adalah tuple berisi
satu item. Tanpa koma, kodenya error saat mencetak tabel.

---

## Bagian 6 — Input dari pengguna

```python
def tanya(prompt, default=""):
    return input(prompt).strip() or default
```

- `input("...")` = tampilkan teks, tunggu user mengetik, Enter, lalu ambil
  ketikannya sebagai teks.
- `.strip()` = buang spasi.
- `... or default` = kalau hasilnya kosong, pakai `default`. Di sini `or` **tepat**
  dipakai, karena teks kosong memang harus diganti nilai cadangan.

```python
def tanya_angka(prompt, default=None):
    while True:
        jawab = input(prompt).strip()
        if not jawab and default is not None:
            return default
        if jawab.isdigit():
            return int(jawab)
        print("  ! Masukkan angka bulat >= 0")
```

Ini **loop sampai benar**:

- `while True:` = ulangi terus, tanpa henti, sampai ada `return` yang keluar.
- Kalau kosong dan ada nilai bawaan → pakai nilai bawaan.
- `.isdigit()` = benar kalau semua karakter angka. Kalau benar, ubah jadi angka
  dengan `int()` dan kembalikan.
- Kalau tidak, cetak pesan dan **ulangi dari atas**.

Penting: `.isdigit()` dipakai supaya `"-5"` dan `"abc"` ditolak. Kalau langsung
`int(jawab)`, `"abc"` akan bikin program crash.

```python
def konfirmasi(prompt):
    return input(f"{prompt} [y/n]: ").strip().lower() == "y"
```

Hasil akhirnya `True` atau `False`. `== "y"` = perbandingan yang menghasilkan
benar/salah.

---

## Bagian 7 — `aksi_*`: satu fungsi untuk satu menu

Setiap menu punya satu fungsi. Isinya: tanya-tanya, panggil `Inventory`, cetak
hasil. **Tidak ada aturan bisnis di sini** — jadi kalau logika berubah, cukup
ubah `Inventory`, tampilan tidak ikut berantakan.

```python
def aksi_lihat(inv):
    tampil_barang(inv)
```

Menu 1. Selesai. Itu saja.

```python
def aksi_cari(inv):
    tampil_barang(inv, inv.cari_barang(tanya("Kata kunci (nama/SKU): ")))
```

Bacanya dari dalam ke luar:
1. `tanya(...)` → ambil kata kunci.
2. `inv.cari_barang(...)` → cari, hasilnya list barang.
3. `tampil_barang(inv, hasil)` → cetak hasilnya.

```python
def aksi_tambah(inv):
    sku, nama = tanya("SKU: "), tanya("Nama: ")
    tampil_kategori(inv)
    kategori = tanya("Kategori: ")
    harga = tanya_angka("Harga (Rp): ", 0)
    stok = tanya_angka("Stok: ", 0)
    b = inv.tambah_barang(sku, nama, kategori, harga, stok)
    print(f"  OK: {b.nama} ({b.sku}) ditambahkan")
```

`sku, nama = tanya(...), tanya(...)` = dua fungsi dipanggil, hasilnya langsung
dibagi ke dua variabel. Bisa juga ditulis dua baris terpisah.

Menu kategori ditampilkan dulu supaya user tahu nama kategori apa saja yang
tersedia — karena sekarang kategori dipilih lewat **nama**, bukan nomor.

```python
def aksi_ubah(inv):
    b = inv.barang_by_sku(tanya("SKU barang yang diubah: "))
    print(f"  Mengubah {b.sku} - {b.nama}  (kosongkan = nilai tetap)")
    sku = tanya(f"  SKU [{b.sku}]: ", b.sku)
    nama = tanya(f"  Nama [{b.nama}]: ", b.nama)
    kategori = tanya(f"  Kategori [{b.kategori}]: ", b.kategori)
    inv.ubah_barang(b.sku, sku=sku, nama=nama, kategori=kategori,
                    harga=tanya_angka(f"  Harga [{b.harga}]: ", b.harga),
                    stok=tanya_angka(f"  Stok [{b.stok}]: ", b.stok))
    print("  OK: data barang diperbarui")
```

Trik di sini: **nilai bawaan = nilai lama**. Contoh `tanya(f"SKU [{b.sku}]: ", b.sku)`.
Kalau user langsung Enter, hasilnya tetap `b.sku` — jadi tidak berubah.
Kalau user mengetik, nilainya diganti. Itulah kenapa tertulis "(kosongkan =
nilai tetap)".

```python
def aksi_hapus(inv):
    b = inv.barang_by_sku(tanya("SKU barang yang dihapus: "))
    if konfirmasi(f"  Hapus {b.sku} - {b.nama}?"):
        inv.hapus_barang(b.sku)
        print("  OK: barang dihapus")
    else:
        print("  Dibatalkan")
```

Selalu ada konfirmasi. Menghapus data tanpa konfirmasi itu berbahaya.

```python
def aksi_kategori_tambah(inv):
    k = inv.tambah_kategori(tanya("  Nama kategori: "))
    print(f"  OK: kategori '{k.nama}' ditambahkan")


def aksi_kategori_ubah(inv):
    nama = tanya("  Nama kategori yang diubah: ")
    baru = tanya("  Nama baru: ")
    inv.ubah_kategori(nama, baru)
    print("  OK: kategori diperbarui")


def aksi_kategori_hapus(inv):
    nama = tanya("  Nama kategori yang dihapus: ")
    if konfirmasi(f"  Hapus kategori '{nama}'?"):
        inv.hapus_kategori(nama)
        print("  OK: kategori dihapus")
    else:
        print("  Dibatalkan")
```

Tiga ini isi submenu "Kelola Kategori". Semuanya memakai **nama** kategori,
bukan nomor. Perubahan yang harus kamu tahu: `aksi_kategori_ubah` juga
memperbarui kategori semua barang di dalamnya — tapi itu sudah ditangani
`Inventory.ubah_kategori()`, jadi di sini tidak ada tambahan apa pun.

```python
SUBMENU = object()


def aksi_kategori(inv):
    jalankan_menu("Kelola Kategori", MENU_KATEGORI, inv, tampil_kategori)
    return SUBMENU
```

Menu 6 hanya memanggil menu lain, lalu mengembalikan tanda `SUBMENU`.

`object()` = membuat "benda penanda" yang unik. Tidak dipakai sebagai data, hanya
sebagai cap: "fungsi ini sudah punya tampilan sendiri". Di `jalankan_menu`, cap
itu dibaca (`is SUBMENU`) dan layar hasil dilewati. Tanpa cap ini, submenu akan
mendapat dua kali `0. Kembali` — satu dari dirinya, satu dari menu induk.

```python
def aksi_laporan(inv):
    print("\n  Rekap per kategori:")
    tabel(("Kategori", "Jenis", "Total Stok", "Nilai Stok"),
          [(nama, jenis, stok, rupiah(nilai))
           for nama, jenis, stok, nilai in inv.rekap_per_kategori()])
    print(f"\n  Jumlah jenis barang : {len(inv.barang)}")
    print(f"  Total stok          : {inv.total_stok()}")
    print(f"  Total nilai stok    : {rupiah(inv.total_nilai())}")
```

Tiga angka penutup: berapa jenis barang, berapa total stok (semua unit
dijumlahkan), dan berapa total nilainya. Rekap tabel di atasnya berasal dari
`Inventory.rekap_per_kategori()`, yang mengelompokkan barang per kategori dan
menjumlahkan jenis, stok, serta nilai di masing-masing kategori.

`rekap.setdefault(b.kategori, [0, 0, 0])` = ambil baris rekap untuk kategori ini;
kalau belum ada, buat baru dengan tiga angka nol. Karena rekap diisi dulu dengan
**semua** kategori (termasuk yang belum punya barang), kategori kosong tetap
muncul dengan angka 0 — bukan hilang dari laporan.

---

## Bagian 8 — Menu dan loop utama

```python
MENU_UTAMA = {
    "1": ("Lihat semua barang", aksi_lihat),
    "2": ("Cari barang", aksi_cari),
    ...
}
```

Ini **peta menu**. Kunci = tombol yang diketik (`"1"`), nilainya tuple berisi
(label, fungsi yang dijalankan).

Kenapa begini? Supaya menambah menu baru cukup menambah satu baris di sini.
Tidak perlu menulis `if pilihan == "8"` di mana-mana.

```python
def jalankan_menu(judul, opsi, inv, tampilan=None):
    while True:
        print(f"\n== {judul} ==")
        if tampilan:
            tampilan(inv)
        for kunci, (label, _) in opsi.items():
            print(f"  {kunci}. {label}")
        print("  0. Kembali")
        pilihan = input("Pilih: ").strip()
        if pilihan == "0":
            return
        if pilihan not in opsi:
            print("  ! Pilihan tidak ada")
            continue
        try:
            if opsi[pilihan][1](inv) is SUBMENU:
                continue
        except ValueError as e:
            print(f"  ! {e}")
        while input("\n== " + judul + " ==\n  0. Kembali\nPilih: ").strip() != "0":
            print("  ! Masukkan 0 untuk kembali")
```

Ini jantung tampilan. Alurnya:

1. Cetak `== Menu ==`, lalu (kalau ada) daftar kategori di submenu.
2. Cetak semua pilihan dari peta menu + `0. Kembali`.
3. Baca input.
4. `0` → `return`, keluar dari menu ini.
5. Tidak ada di peta → pesan "Pilihan tidak ada", ulangi.
6. `try:` jalankan fungsinya.
   - `try` = "coba lakukan ini; kalau error, tangani, jangan crash".
   - `except ValueError as e` = kalau error jenis `ValueError` (yang kita lempar
     sendiri di Bagian 4) muncul, tampilkan pesannya dengan `!` di depan.
   - Jadi pesan seperti "Kategori 'Makanan' masih dipakai 1 barang: MKN-001"
     keluar sebagai informasi rapi, bukan program mati.
7. `is SUBMENU` → tanda khusus untuk menu "Kelola kategori". Menu itu sudah punya
   loop sendiri, jadi tidak perlu layar hasil tambahan.
8. **Layar hasil** — baris terakhir:

```python
while input(...).strip() != "0":
    print("  ! Masukkan 0 untuk kembali")
```

Setelah aksi selesai, layar berhenti dan hanya menampilkan:

```
== Menu ==
  0. Kembali
Pilih: 
```

Selama yang diketik bukan `0`, program menolak dan bertanya lagi. Jadi kamu
tidak bisa "kembali" dengan angka 1 atau huruf. Daftar menu 1–7 juga tidak
dicetak di sini — hanya `0. Kembali`. Tekan `0` → menu penuh muncul lagi.

```python
def main():
    print("=" * 46)
    ...
    jalankan_menu("Menu", MENU_UTAMA, Inventory())
    print("Terima kasih.")
```

- `"=" * 46` = teks `=` diulang 46 kali. Itu garis pembatas.
- `Inventory()` = buat objek inventory (data dummy langsung dimuat).
- Setelah `jalankan_menu` selesai (user ketik `0` di menu utama), cetak salam
  penutup.

---

## Bagian 9 — Penutup file

```python
if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nDibatalkan. Keluar.")
```

`if __name__ == "__main__":` → "jalankan ini **hanya** kalau file ini dieksekusi
langsung (`python3 main.py`), bukan diimpor file lain". Pola standar Python.

`KeyboardInterrupt` = user menekan Ctrl+C.
`EOFError` = input tiba-tiba habis (stream ditutup).

Dua-duanya ditangkap supaya program keluar dengan kalimat sopan, bukan
tumpukan error merah yang menakutkan.

---

## Bagian 10 — `selfcheck.py`: uji otomatis

Uji ini **tidak ada di `main.py`** (supaya file aplikasi tetap ringkas), tapi di
file terpisah `selfcheck.py`. Karena itu uji bisa mengganggu aplikasi — kalau
kamu hapus `selfcheck.py`, program tetap jalan normal.

Isi `selfcheck.py` dimulai dengan meminjam isi `main.py`:

```python
from main import DUMMY_BARANG, Inventory
```

Lalu fungsi ujinya, bentuknya seperti ini:

```python
def selfcheck():
    inv = Inventory()
    def _cek(gagal, fn, *args, **kw):
        try:
            fn(*args, **kw)
        except ValueError:
            return
        raise AssertionError(gagal)
```

`_cek(...)` = alat bantu: "jalankan fungsi ini, dan **harus** error. Kalau tidak
error, berarti ada yang salah → gagal."

`*args, **kw` = terima argumen apa pun lalu teruskan apa adanya.

```python
assert inv.barang_by_sku("MIN-001").nama == "Teh Botol"
```

`assert` = "pastikan ini benar. Kalau tidak benar, hentikan dan laporkan gagal."

Self-check menguji hal-hal yang mudah rusak tanpa disadari, misalnya:

- SKU duplikat harus ditolak
- harga negatif harus ditolak
- kategori yang masih dipakai tidak boleh dihapus
- ganti SKU harus memindahkan kunci di dict (kunci lama hilang)
- ganti nama kategori harus memperbarui kategori semua barangnya
- pencarian kata acak harus kosong, bukan menampilkan semua data
- data dummy asli tidak boleh ikut berubah

Cara jalankan:

```bash
python3 selfcheck.py
```

Kalau semua lulus, keluar: `OK: semua self-check lulus`. Kalau ada yang rusak,
program berhenti dengan pesan yang menyebut bagian mana yang gagal. Contoh nyata
— kalau validasi harga negatif dihapus dari `main.py`, hasilnya:

```
AssertionError: harga negatif harus ditolak
```

Nama pesannya langsung memberitahu aturan mana yang rusak.

---

## Ringkasan alur satu klik

Kamu mengetik `5` di menu utama:

```
input("Pilih: ")  →  "5"
        ↓
opsi["5"]  →  ("Hapus barang", aksi_hapus)
        ↓
aksi_hapus(inv)
        ↓
tanya("SKU barang yang dihapus: ")  →  "ELK-002"
        ↓
inv.barang_by_sku("ELK-002")  →  objek Barang
        ↓
konfirmasi(...)  →  True
        ↓
inv.hapus_barang("ELK-002")  →  dihapus dari dict
        ↓
print("OK: barang dihapus")
        ↓
layar hasil: "0. Kembali" / "Pilih: "
        ↓
ketik 0  →  menu penuh tampil lagi
```

---

## Tiga hal yang paling sering bikin pemula bingung

**1. `self` itu apa?**
`self` = "objek ini". Di dalam `class Inventory`, `self.barang` berarti "dict
barang milik inventory ini". Kalau ada dua inventory, masing-masing punya
`self.barang` sendiri.

**2. Kenapa `raise ValueError` bukan `print("error")`?**
Karena `print` cuma menulis, prosesnya jalan terus dengan data yang salah.
`raise` **menghentikan** operasi itu. Nanti ditangkap `except` di menu, ditampilkan
sebagai pesan. Jadi data tidak pernah tersimpan setengah jadi.

**3. Kenapa datanya hilang setelah program ditutup?**
Karena tidak ada database dan tidak ada file. Semua data hanya ada di RAM
selama program hidup. Ini memang permintaan tugas. Kalau nanti mau data
tersimpan, yang perlu ditambah hanya dua fungsi: simpan ke file saat keluar,
muat dari file saat start — logika CRUD tidak perlu diubah sama sekali.

---

## Bagian 11 — Kenapa uji dipisah ke file sendiri

`selfcheck()` sama sekali tidak dipakai saat aplikasi berjalan. Fungsi itu hanya
dijalankan kalau kamu memanggil `python3 selfcheck.py`. Konsekuensinya:

| Yang kamu hapus | Akibat |
|---|---|
| `selfcheck.py` | aplikasi jalan normal, uji hilang |
| fungsi `selfcheck()` di `main.py` (kalau masih satu file) | `python3 main.py --check` error `NameError` |

Itu sebabnya sekarang dipisah: `main.py` bersih dari urusan pengujian, sementara
uji tetap tersedia dan tetap menguji kode yang sama (karena mengimpor `Inventory`
dari `main.py`).
