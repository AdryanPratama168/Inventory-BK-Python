# Inventory BK — Sistem Inventory Barang

Tugas semester 1. Program CLI Python untuk mengelola data barang & kategori
toko, lengkap dengan CRUD dan laporan stok.

**Tanpa database.** Semua data hidup di memori selama program berjalan.

## Cara jalanin

```bash
python3 main.py
```

Tidak perlu `pip install` apa pun — murni Python standard library.

## Data dummy

Data awal didefinisikan di bagian atas `inventory.py`:

```python
DUMMY_KATEGORI = ["Elektronik", "Alat Tulis", "Makanan"]
DUMMY_BARANG = [("ELK-001", "Kabel HDMI 2m", "Elektronik", 45000, 12, 5), ...]
```

Saat program start, dummy ini **disalin** ke objek `Kategori`/`Barang`.
Semua tambah/ubah/hapus hanya mengubah salinan di memori — kode dummy tidak
pernah berubah. Tutup program, data kembali ke kondisi dummy awal.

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

## Struktur file

```
inventory.py   # dataclass Kategori & Barang, data dummy, logika CRUD + laporan
main.py        # menu terminal, input, validasi, tampilan tabel
selfcheck.py   # uji otomatis logika CRUD (python3 selfcheck.py)
```

## Uji

```bash
python3 selfcheck.py
```

Output yang diharapkan: `OK: semua self-check lulus`
