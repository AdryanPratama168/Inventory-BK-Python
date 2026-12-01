"""Inventory BK — sistem inventory barang (kategori bisnis), satu file.

Jalankan : python3 main.py
Uji      : python3 main.py --check

Tanpa database. DUMMY_* di bawah hanya isi awal: saat start, isinya disalin
jadi objek Kategori/Barang di memori, dan CRUD mengubah salinan itu. Kode
dummy tidak pernah ikut berubah, jadi tutup program = data balik ke awal.
Butuh Python 3.9+.
"""

import sys
from dataclasses import dataclass, replace
from itertools import count

# --- data dummy awal: (sku, nama, kategori, harga, stok, stok_min) ---
DUMMY_KATEGORI = ["Elektronik", "Alat Tulis", "Makanan"]
DUMMY_BARANG = [
    ("ELK-001", "Kabel HDMI 2m", "Elektronik", 45_000, 12, 5),
    ("ELK-002", "Mouse Wireless", "Elektronik", 120_000, 3, 5),
    ("ATK-001", "Pulpen Gel Hitam", "Alat Tulis", 3_500, 100, 20),
    ("ATK-002", "Buku Tulis 58 Lembar", "Alat Tulis", 6_000, 8, 10),
    ("MKN-001", "Air Mineral 600ml", "Makanan", 3_000, 48, 24),
]


# ---------------------------------------------------------------- model
@dataclass(frozen=True)
class Kategori:
    id: int
    nama: str

    def __post_init__(self):
        if not self.nama.strip():
            raise ValueError("Nama kategori tidak boleh kosong")


@dataclass(frozen=True)
class Barang:
    id: int
    sku: str
    nama: str
    kategori_id: int
    harga: int
    stok: int
    stok_min: int

    def __post_init__(self):
        if not self.sku.strip() or not self.nama.strip():
            raise ValueError("SKU dan nama barang tidak boleh kosong")
        if min(self.harga, self.stok, self.stok_min) < 0:
            raise ValueError("Harga, stok, dan stok minimum harus >= 0")


# ---------------------------------------------------------------- logika
class Inventory:
    """Sumber kebenaran data. Semua aturan bisnis ada di sini, bukan di CLI."""

    def __init__(self):
        self.kategori = {}  # id -> Kategori
        self.barang = {}    # id -> Barang
        self._id_kategori = count(1)
        self._id_barang = count(1)
        for nama in DUMMY_KATEGORI:
            self.tambah_kategori(nama)
        for sku, nama, kat, harga, stok, stok_min in DUMMY_BARANG:
            self.tambah_barang(sku, nama, self.kategori_id(kat), harga, stok, stok_min)

    # --- ambil data ---
    def kategori_by_id(self, kategori_id):
        if kategori_id not in self.kategori:
            raise ValueError(f"Kategori id {kategori_id} tidak ada")
        return self.kategori[kategori_id]

    def barang_by_id(self, barang_id):
        if barang_id not in self.barang:
            raise ValueError(f"Barang id {barang_id} tidak ada")
        return self.barang[barang_id]

    def kategori_id(self, nama):
        for k in self.kategori.values():
            if k.nama.casefold() == nama.strip().casefold():
                return k.id
        raise ValueError(f"Kategori '{nama}' tidak ada")

    def nama_kategori(self, kategori_id):
        k = self.kategori.get(kategori_id)
        return k.nama if k else "-"

    def cari_barang(self, kata=""):
        kata = kata.strip().casefold()
        return [b for b in self.barang.values()
                if kata in b.nama.casefold() or kata in b.sku.casefold()]

    def stok_menipis(self):
        return sorted((b for b in self.barang.values() if b.stok <= b.stok_min),
                      key=lambda b: b.stok - b.stok_min)

    def total_nilai(self):
        return sum(b.harga * b.stok for b in self.barang.values())

    # --- CRUD kategori ---
    def tambah_kategori(self, nama):
        nama = nama.strip()
        if any(k.nama.casefold() == nama.casefold() for k in self.kategori.values()):
            raise ValueError(f"Kategori '{nama}' sudah ada")
        k = Kategori(next(self._id_kategori), nama)
        self.kategori[k.id] = k
        return k

    def ubah_kategori(self, kategori_id, nama):
        lama = self.kategori_by_id(kategori_id)
        if any(k.id != lama.id and k.nama.casefold() == nama.strip().casefold()
               for k in self.kategori.values()):
            raise ValueError(f"Kategori '{nama}' sudah ada")
        self.kategori[kategori_id] = baru = replace(lama, nama=nama.strip())
        return baru

    def hapus_kategori(self, kategori_id):
        k = self.kategori_by_id(kategori_id)
        dipakai = [b.nama for b in self.barang.values() if b.kategori_id == k.id]
        if dipakai:
            contoh = ", ".join(dipakai[:3]) + ("..." if len(dipakai) > 3 else "")
            raise ValueError(f"Kategori '{k.nama}' masih dipakai "
                             f"{len(dipakai)} barang: {contoh}")
        del self.kategori[kategori_id]
        return k

    # --- CRUD barang ---
    def _cek_sku_unik(self, sku, kecuali=None):
        sku = sku.strip().casefold()
        if any(b.sku.casefold() == sku and b.id != kecuali for b in self.barang.values()):
            raise ValueError(f"SKU '{sku}' sudah dipakai barang lain")

    def tambah_barang(self, sku, nama, kategori_id, harga, stok=0, stok_min=0):
        self.kategori_by_id(kategori_id)
        self._cek_sku_unik(sku)
        b = Barang(next(self._id_barang), sku.strip(), nama.strip(),
                   kategori_id, harga, stok, stok_min)
        self.barang[b.id] = b
        return b

    def ubah_barang(self, barang_id, **perubahan):
        """ubah_barang(id, stok=2) — field yang tidak disebut tetap."""
        baru = replace(self.barang_by_id(barang_id), **perubahan)
        self.kategori_by_id(baru.kategori_id)
        self._cek_sku_unik(baru.sku, kecuali=barang_id)
        self.barang[barang_id] = baru
        return baru

    def hapus_barang(self, barang_id):
        b = self.barang_by_id(barang_id)
        del self.barang[barang_id]
        return b


# ---------------------------------------------------------------- tampilan
def rupiah(n):
    return "Rp" + f"{n:,}".replace(",", ".")


def tabel(header, rows):
    if not rows:
        return print("  (tidak ada data)")
    rows = [[str(v) for v in r] for r in rows]
    lebar = [max(map(len, kolom)) for kolom in zip(header, *rows)]
    for baris in (header, ["-" * w for w in lebar], *rows):
        print("  " + "  ".join(v.ljust(w) for v, w in zip(baris, lebar)))


def tampil_barang(inv, daftar=None):
    # pakai `is None`, bukan `or` -- list kosong harus tampil kosong, bukan semua
    sumber = inv.barang.values() if daftar is None else daftar
    tabel(("ID", "SKU", "Nama", "Kategori", "Harga", "Stok", "Min"),
          [(b.id, b.sku, b.nama, inv.nama_kategori(b.kategori_id),
            rupiah(b.harga), b.stok, b.stok_min) for b in sumber])


def tampil_kategori(inv):
    tabel(("ID", "Nama"), [(k.id, k.nama) for k in inv.kategori.values()])


# ---------------------------------------------------------------- input
def tanya(prompt, default=""):
    return input(prompt).strip() or default


def tanya_angka(prompt, default=None):
    while True:
        jawab = input(prompt).strip()
        if not jawab and default is not None:
            return default
        if jawab.isdigit():
            return int(jawab)
        print("  ! Masukkan angka bulat >= 0")


def konfirmasi(prompt):
    return input(f"{prompt} [y/n]: ").strip().lower() == "y"


def pilih_id(inv, tampilkan):
    tampilkan(inv)
    return tanya_angka("  ID: ")


# ---------------------------------------------------------------- aksi menu
def aksi_lihat(inv):
    tampil_barang(inv)


def aksi_cari(inv):
    tampil_barang(inv, inv.cari_barang(tanya("Kata kunci (nama/SKU): ")))


def aksi_tambah(inv):
    sku, nama = tanya("SKU: "), tanya("Nama: ")
    kategori_id = pilih_id(inv, tampil_kategori)
    harga = tanya_angka("Harga (Rp): ", 0)
    stok = tanya_angka("Stok: ", 0)
    stok_min = tanya_angka("Stok minimum: ", 0)
    b = inv.tambah_barang(sku, nama, kategori_id, harga, stok, stok_min)
    print(f"  OK: {b.nama} ({b.sku}) ditambahkan, ID {b.id}")


def aksi_ubah(inv):
    b = inv.barang_by_id(pilih_id(inv, tampil_barang))
    print("  (kosongkan = nilai tetap)")
    sku = tanya(f"  SKU [{b.sku}]: ", b.sku)
    nama = tanya(f"  Nama [{b.nama}]: ", b.nama)
    kategori_id = tanya_angka(
        f"  ID kategori [{b.kategori_id} - {inv.nama_kategori(b.kategori_id)}]: ",
        b.kategori_id)
    inv.ubah_barang(b.id, sku=sku, nama=nama, kategori_id=kategori_id,
                    harga=tanya_angka(f"  Harga [{b.harga}]: ", b.harga),
                    stok=tanya_angka(f"  Stok [{b.stok}]: ", b.stok),
                    stok_min=tanya_angka(f"  Stok min [{b.stok_min}]: ", b.stok_min))
    print("  OK: data barang diperbarui")


def aksi_hapus(inv):
    b = inv.barang_by_id(pilih_id(inv, tampil_barang))
    if konfirmasi(f"  Hapus {b.sku} - {b.nama}?"):
        inv.hapus_barang(b.id)
        print("  OK: barang dihapus")
    else:
        print("  Dibatalkan")


def aksi_kategori_tambah(inv):
    k = inv.tambah_kategori(tanya("  Nama kategori: "))
    print(f"  OK: kategori '{k.nama}' ditambahkan, ID {k.id}")


def aksi_kategori_ubah(inv):
    k = inv.kategori_by_id(tanya_angka("  ID kategori: "))
    nama = tanya(f"  Nama baru [{k.nama}]: ", k.nama)
    inv.ubah_kategori(k.id, nama)
    print("  OK: kategori diperbarui")


def aksi_kategori_hapus(inv):
    k = inv.kategori_by_id(tanya_angka("  ID kategori: "))
    if konfirmasi(f"  Hapus kategori '{k.nama}'?"):
        inv.hapus_kategori(k.id)
        print("  OK: kategori dihapus")
    else:
        print("  Dibatalkan")


def aksi_laporan(inv):
    print("  Stok menipis (stok <= stok minimum):")
    tampil_barang(inv, inv.stok_menipis())
    print(f"\n  Jumlah jenis barang : {len(inv.barang)}")
    print(f"  Total nilai stok    : {rupiah(inv.total_nilai())}")


# ---------------------------------------------------------------- menu
LANJUT = object()  # tanda: aksi sudah punya layarnya sendiri, jangan beri jeda


def aksi_kategori(inv):
    jalankan_menu("Kelola Kategori", MENU_KATEGORI, inv, tampil_kategori, jeda=False)
    return LANJUT


MENU_UTAMA = {
    "1": ("Lihat semua barang", aksi_lihat),
    "2": ("Cari barang", aksi_cari),
    "3": ("Tambah barang", aksi_tambah),
    "4": ("Ubah barang", aksi_ubah),
    "5": ("Hapus barang", aksi_hapus),
    "6": ("Kelola kategori", aksi_kategori),
    "7": ("Laporan", aksi_laporan),
}

MENU_KATEGORI = {
    "1": ("Tambah kategori", aksi_kategori_tambah),
    "2": ("Ubah kategori", aksi_kategori_ubah),
    "3": ("Hapus kategori", aksi_kategori_hapus),
}


def jalankan_menu(judul, opsi, inv, tampilan=None, jeda=True):
    """Loop menu generik: tampil daftar, baca pilihan, jalankan aksinya.

    jeda=True berhenti di layar hasil dengan "0. Kembali" sebelum menu tampil
    lagi. Submenu memakai jeda=False karena daftarnya sudah tampil sendiri.
    """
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
            if opsi[pilihan][1](inv) is not LANJUT and jeda:
                input("  0. Kembali: ")
        except ValueError as e:
            print(f"  ! {e}")
            if jeda:
                input("  0. Kembali: ")


def main():
    print("=" * 46)
    print("  SISTEM INVENTORY BARANG - Inventory BK")
    print("  (data di memori, tutup program = reset ke dummy)")
    print("=" * 46)
    jalankan_menu("Menu", MENU_UTAMA, Inventory())
    print("Terima kasih.")


# ---------------------------------------------------------------- uji
def selfcheck():
    inv = Inventory()
    kategori_elektronik = inv.kategori_id("Elektronik")

    def _cek(gagal, fn, *args, **kw):
        try:
            fn(*args, **kw)
        except ValueError:
            return
        raise AssertionError(gagal)

    # kategori
    minuman = inv.tambah_kategori("Minuman")
    _cek("kategori duplikat harus ditolak", inv.tambah_kategori, "elektronik")
    _cek("hapus kategori terpakai harus ditolak",
         inv.hapus_kategori, kategori_elektronik)
    _cek("nama kategori kosong harus ditolak", inv.tambah_kategori, "  ")

    # barang
    b = inv.tambah_barang("MIN-001", "Teh Botol", minuman.id, 5_000, 10, 5)
    assert inv.barang_by_id(b.id).nama == "Teh Botol"
    assert b in inv.cari_barang("min-")          # cari SKU tidak peka huruf
    assert b in inv.cari_barang("TEH")           # cari nama tidak peka huruf
    _cek("SKU duplikat harus ditolak",
         inv.tambah_barang, "MIN-001", "Lain", minuman.id, 1_000)
    _cek("harga negatif harus ditolak",
         inv.tambah_barang, "X-1", "Negatif", minuman.id, -1)
    _cek("kategori tidak ada harus ditolak",
         inv.tambah_barang, "X-2", "Y", 999, 1)

    # ubah sebagian field, field lain tetap
    ubah = inv.ubah_barang(b.id, stok=2)
    assert (ubah.stok, ubah.nama, ubah.harga) == (2, "Teh Botol", 5_000)
    assert ubah in inv.stok_menipis()             # 2 <= 5
    _cek("ubah ke SKU yang dipakai barang lain harus ditolak",
         inv.ubah_barang, b.id, sku="ELK-001")

    # hapus
    jumlah = len(inv.barang)
    inv.hapus_barang(b.id)
    assert len(inv.barang) == jumlah - 1
    _cek("hapus barang yang tidak ada harus ditolak", inv.hapus_barang, 999)

    # kategori baru bisa dihapus setelah semua barangnya hilang
    for bid in [x.id for x in inv.barang.values() if x.kategori_id == minuman.id]:
        inv.hapus_barang(bid)
    inv.hapus_kategori(minuman.id)
    assert minuman.id not in inv.kategori

    # cari: kata acak harus kosong, bukan semua data
    assert inv.cari_barang("zzzqqq") == []
    assert inv.cari_barang("") == list(inv.barang.values())
    assert inv.cari_barang("   ") == list(inv.barang.values())

    # hitungan & sumber dummy utuh
    assert inv.total_nilai() == sum(x.harga * x.stok for x in inv.barang.values())
    assert DUMMY_BARANG[0][0] == "ELK-001"
    print("OK: semua self-check lulus")


if __name__ == "__main__":
    if "--check" in sys.argv:
        selfcheck()
    else:
        try:
            main()
        except (KeyboardInterrupt, EOFError):
            print("\nDibatalkan. Keluar.")
