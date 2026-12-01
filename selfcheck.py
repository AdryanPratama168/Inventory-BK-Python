"""Self-check CRUD: python3 selfcheck.py"""

from inventory import Inventory

inv = Inventory()

# CRUD kategori
inv.tambah_kategori("Minuman")
assert any(k.nama == "Minuman" for k in inv.kategori)

try:
    inv.tambah_kategori("elektronik")  # duplikat beda huruf besar/kecil
    raise AssertionError("duplikat kategori harus ditolak")
except ValueError:
    pass

elektronik = next(k for k in inv.kategori if k.nama == "Elektronik")
try:
    inv.hapus_kategori(elektronik.id)  # masih dipakai barang
    raise AssertionError("hapus kategori terpakai harus ditolak")
except ValueError:
    pass

# CRUD barang: tambah -> cari -> ubah -> hapus
b = inv.tambah_barang("MIN-001", "Teh Botol", 4, 5000, 10, 5)
assert inv.cari_barang_id(b.id).nama == "Teh Botol"
assert any(x.id == b.id for x in inv.cari_barang("min-"))  # case-insensitive SKU

try:
    inv.tambah_barang("MIN-001", "Lain", 4, 1000, 1, 1)  # SKU duplikat
    raise AssertionError("SKU duplikat harus ditolak")
except ValueError:
    pass

try:
    inv.tambah_barang("X-1", "Negatif", 4, -1, 1, 1)  # harga negatif
    raise AssertionError("harga negatif harus ditolak")
except ValueError:
    pass

inv.ubah_barang(b.id, stok=2)
assert inv.cari_barang_id(b.id).stok == 2
assert b.id in [x.id for x in inv.stok_menipis()]  # stok 2 <= min 5

jumlah_awal = len(inv.barang)
inv.hapus_barang(b.id)
assert len(inv.barang) == jumlah_awal - 1

# hapus barang dari kategori, lalu kategori jadi boleh dihapus
inv.hapus_barang(inv.barang[0].id)
inv.hapus_barang(inv.barang[0].id)
inv.hapus_kategori(elektronik.id)
assert not any(k.id == elektronik.id for k in inv.kategori)

# total nilai = jumlah harga*stok
assert inv.total_nilai() == sum(x.harga * x.stok for x in inv.barang)

# dummy asli tidak ikut berubah
from inventory import DUMMY_BARANG
assert DUMMY_BARANG[0][0] == "ELK-001"

print("OK: semua self-check lulus")
