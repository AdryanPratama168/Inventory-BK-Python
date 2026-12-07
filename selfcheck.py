"""Uji otomatis logika Inventory BK.

Jalankan: python3 selfcheck.py

Menguji aturan bisnis tanpa membuka menu: validasi, kunci SKU/nama, dan
perhitungan laporan. Tidak mengubah DUMMY_* di main.py.
"""

from main import DUMMY_BARANG, Inventory


def selfcheck():
    inv = Inventory()

    def _cek(gagal, fn, *args, **kw):
        try:
            fn(*args, **kw)
        except ValueError:
            return
        raise AssertionError(gagal)

    # kategori
    minuman = inv.tambah_kategori("Minuman")
    _cek("kategori duplikat harus ditolak", inv.tambah_kategori, "elektronik")
    _cek("hapus kategori terpakai harus ditolak", inv.hapus_kategori, "Elektronik")
    _cek("nama kategori kosong harus ditolak", inv.tambah_kategori, "  ")

    # barang
    b = inv.tambah_barang("MIN-001", "Teh Botol", minuman.nama, 5_000, 10)
    assert inv.barang_by_sku("MIN-001").nama == "Teh Botol"
    assert b in inv.cari_barang("min-")          # cari SKU tidak peka huruf
    assert b in inv.cari_barang("TEH")           # cari nama tidak peka huruf
    _cek("SKU duplikat harus ditolak",
         inv.tambah_barang, "MIN-001", "Lain", "Minuman", 1_000)
    _cek("harga negatif harus ditolak",
         inv.tambah_barang, "X-1", "Negatif", "Minuman", -1)
    _cek("kategori tidak ada harus ditolak",
         inv.tambah_barang, "X-2", "Y", "Ngawur", 1)

    # ubah sebagian field, field lain tetap
    ubah = inv.ubah_barang("MIN-001", stok=0)
    assert (ubah.stok, ubah.nama, ubah.harga) == (0, "Teh Botol", 5_000)
    _cek("ubah ke SKU yang dipakai barang lain harus ditolak",
         inv.ubah_barang, "MIN-001", sku="ELK-001")

    # ganti SKU ikut memindahkan kunci
    inv.ubah_barang("MIN-001", sku="MIN-002")
    assert inv.barang_by_sku("MIN-002").sku == "MIN-002"
    _cek("SKU lama harus hilang", inv.barang_by_sku, "MIN-001")

    # rename kategori memperbarui barang di dalamnya
    inv.ubah_kategori("Minuman", "Minuman Kemasan")
    assert inv.barang_by_sku("MIN-002").kategori == "Minuman Kemasan"

    # hapus
    jumlah = len(inv.barang)
    inv.hapus_barang("MIN-002")
    assert len(inv.barang) == jumlah - 1
    _cek("hapus barang yang tidak ada harus ditolak", inv.hapus_barang, "XXX")
    inv.ubah_kategori("Minuman Kemasan", "Minuman")
    inv.hapus_kategori("Minuman")                # sekarang sudah kosong
    assert not any(k.nama == "Minuman" for k in inv.kategori.values())

    # cari: kata acak harus kosong, bukan semua data
    assert inv.cari_barang("zzzqqq") == []
    assert inv.cari_barang("") == list(inv.barang.values())
    assert inv.cari_barang("   ") == list(inv.barang.values())

    # hitungan & laporan
    assert inv.total_nilai() == sum(x.harga * x.stok for x in inv.barang.values())
    assert inv.total_stok() == sum(x.stok for x in inv.barang.values())
    rekap = inv.rekap_per_kategori()
    assert sum(r[1] for r in rekap) == len(inv.barang)     # jenis
    assert sum(r[2] for r in rekap) == inv.total_stok()    # stok
    assert sum(r[3] for r in rekap) == inv.total_nilai()   # nilai
    assert len(rekap) == len(inv.kategori)                 # kategori kosong ikut

    # sumber dummy utuh
    assert DUMMY_BARANG[0][0] == "ELK-001"


if __name__ == "__main__":
    selfcheck()
    print("OK: semua self-check lulus")
