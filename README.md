# Inventory BK — Sistem Inventory Barang

Tugas semester 1. Program CLI Python untuk mengelola data barang & kategori
toko, lengkap dengan CRUD dan laporan stok.

**Tanpa database** dan **satu file saja**. Semua data hidup di memori selama
program berjalan.

## Cara jalanin

```bash
python3 main.py            # jalankan program
python3 selfcheck.py       # uji logika CRUD
```

Butuh Python 3.9+, tanpa `pip install` apa pun (murni standard library).

## Data dummy

Data awal ada di bagian atas `main.py`:

```python
DUMMY_KATEGORI = ["Elektronik", "Alat Tulis", "Makanan"]
DUMMY_BARANG = [("ELK-001", "Kabel HDMI 2m", "Elektronik", 45_000, 12), ...]
```

Saat program start, dummy ini **disalin** jadi objek `Kategori`/`Barang` di
memori. Semua tambah/ubah/hapus hanya mengubah salinan itu — kode dummy tidak
pernah berubah. Tutup program, data kembali ke kondisi awal.

## Fitur

| Menu | Isi |
|---|---|
| 1. Lihat semua barang | tabel semua barang |
| 2. Cari barang | cari berdasarkan nama atau SKU |
| 3. Tambah barang | validasi SKU unik, kategori ada, angka ≥ 0 |
| 4. Ubah barang | dicari lewat SKU; kosongkan input = nilai lama dipertahankan |
| 5. Hapus barang | dicari lewat SKU, dengan konfirmasi y/n |
| 6. Kelola kategori | tambah / ubah / hapus kategori (lewat nama) |
| 7. Laporan | rekap per kategori (jenis, total stok, nilai stok) + total keseluruhan |

Aturan yang dijaga program:

- SKU unik dan tidak peka huruf besar/kecil — SKU adalah kunci barang
- Nama kategori unik dan tidak peka huruf besar/kecil — nama adalah kunci kategori
- Ganti nama kategori otomatis memperbarui kategori semua barang di dalamnya
- Kategori yang masih dipakai barang **tidak bisa dihapus**
- Harga dan stok harus bilangan bulat ≥ 0

## Kenapa tanpa nomor ID

Barang dikenali **SKU** dan kategori dikenali **nama**, jadi tidak ada nomor
urut di layar. Tidak ada nomor yang bolong setelah data dihapus, dan tidak ada
ID yang bergeser — nomor barang baru tidak akan "aneh" hanya karena ada data
yang pernah dihapus.

## Struktur file

```
main.py         # dataclass + data dummy + logika CRUD + menu CLI
selfcheck.py    # uji otomatis logika (import dari main.py)
PENJELASAN.md   # penjelasan kode baris per baris, untuk yang belum bisa ngoding
README.md
```

## Cara kode disusun

```
DUMMY_*        data awal
Kategori       dataclass frozen, validasi di __post_init__
Barang         dataclass frozen, validasi di __post_init__
Inventory      semua aturan bisnis (CRUD, cari, laporan)
aksi_*         satu fungsi per perintah menu
jalankan_menu  satu loop menu generik, dipakai menu utama & menu kategori
selfcheck()    di selfcheck.py: uji logika, jalankan python3 selfcheck.py
```

Model dibuat `frozen`, jadi setiap perubahan lewat `Inventory` memakai
`dataclasses.replace()` — tidak ada objek yang termutasi diam-diam dari CLI.

## Uji

```bash
python3 selfcheck.py
```

Output yang diharapkan: `OK: semua self-check lulus`
