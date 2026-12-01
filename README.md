# Inventory BK — Sistem Inventory Barang

Tugas semester 1. Program CLI Python untuk mengelola data barang & kategori
toko, lengkap dengan CRUD dan laporan stok.

**Tanpa database** dan **satu file saja**. Semua data hidup di memori selama
program berjalan.

## Cara jalanin

```bash
python3 main.py            # jalankan program
python3 main.py --check    # uji logika CRUD
```

Butuh Python 3.9+, tanpa `pip install` apa pun (murni standard library).

## Data dummy

Data awal ada di bagian atas `main.py`:

```python
DUMMY_KATEGORI = ["Elektronik", "Alat Tulis", "Makanan"]
DUMMY_BARANG = [("ELK-001", "Kabel HDMI 2m", "Elektronik", 45_000, 12, 5), ...]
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
| 4. Ubah barang | kosongkan input = nilai lama dipertahankan |
| 5. Hapus barang | dengan konfirmasi y/n |
| 6. Kelola kategori | tambah / ubah / hapus kategori |
| 7. Laporan | stok menipis (stok ≤ stok min), jumlah jenis, total nilai stok |

Aturan yang dijaga program:

- SKU unik (tidak peka huruf besar/kecil)
- Nama kategori tidak boleh duplikat
- Kategori yang masih dipakai barang **tidak bisa dihapus**
- Harga, stok, stok minimum harus bilangan bulat ≥ 0

## Cara kode disusun

```
DUMMY_*        data awal
Kategori       dataclass frozen, validasi di __post_init__
Barang         dataclass frozen, validasi di __post_init__
Inventory      semua aturan bisnis (CRUD, cari, laporan)
aksi_*         satu fungsi per perintah menu
jalankan_menu  satu loop menu generik, dipakai menu utama & menu kategori
selfcheck()    uji logika, jalankan dengan --check
```

Model dibuat `frozen`, jadi setiap perubahan lewat `Inventory` memakai
`dataclasses.replace()` — tidak ada objek yang termutasi diam-diam dari CLI.

## Uji

```bash
python3 main.py --check
```

Output yang diharapkan: `OK: semua self-check lulus`
