import sys
from dataclasses import dataclass, replace

# --- data dummy awal: (sku, nama, kategori, harga, stok) ---
DUMMY_KATEGORI = ["Elektronik", "Alat Tulis", "Makanan"]
DUMMY_BARANG = [
    ("ELK-001", "Kabel HDMI 2m", "Elektronik", 45_000, 12),
    ("ELK-002", "Mouse Wireless", "Elektronik", 120_000, 3),
    ("ATK-001", "Pulpen Gel Hitam", "Alat Tulis", 3_500, 100),
    ("ATK-002", "Buku Tulis 58 Lembar", "Alat Tulis", 6_000, 8),
    ("MKN-001", "Air Mineral 600ml", "Makanan", 3_000, 48),
]


# ---------------------------------------------------------------- model
@dataclass(frozen=True)
class Kategori:
    nama: str

    def __post_init__(self):
        if not self.nama.strip():
            raise ValueError("Nama kategori tidak boleh kosong")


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


# ---------------------------------------------------------------- logika
class Inventory:
    """Sumber kebenaran data. Semua aturan bisnis ada di sini, bukan di CLI."""

    def __init__(self):
        self.kategori = {}  # nama.casefold() -> Kategori
        self.barang = {}    # sku.casefold()  -> Barang
        for nama in DUMMY_KATEGORI:
            self.tambah_kategori(nama)
        for sku, nama, kat, harga, stok in DUMMY_BARANG:
            self.tambah_barang(sku, nama, kat, harga, stok)

    # --- ambil data ---
    def kategori_by_nama(self, nama):
        k = self.kategori.get(nama.strip().casefold())
        if not k:
            raise ValueError(f"Kategori '{nama}' tidak ada")
        return k

    def barang_by_sku(self, sku):
        b = self.barang.get(sku.strip().casefold())
        if not b:
            raise ValueError(f"Barang dengan SKU '{sku}' tidak ada")
        return b

    def cari_barang(self, kata=""):
        kata = kata.strip().casefold()
        return [b for b in self.barang.values()
                if kata in b.nama.casefold() or kata in b.sku.casefold()]

    def total_nilai(self):
        return sum(b.harga * b.stok for b in self.barang.values())

    def total_stok(self):
        return sum(b.stok for b in self.barang.values())

    def rekap_per_kategori(self):
        """[(nama_kategori, jumlah_jenis, total_stok, total_nilai), ...]"""
        rekap = {k.nama: [0, 0, 0] for k in self.kategori.values()}
        for b in self.barang.values():
            baris = rekap.setdefault(b.kategori, [0, 0, 0])
            baris[0] += 1
            baris[1] += b.stok
            baris[2] += b.harga * b.stok
        return [(nama, *angka) for nama, angka in rekap.items()]

    # --- CRUD kategori ---
    def tambah_kategori(self, nama):
        nama = nama.strip()
        if nama.casefold() in self.kategori:
            raise ValueError(f"Kategori '{nama}' sudah ada")
        k = Kategori(nama)
        self.kategori[nama.casefold()] = k
        return k

    def ubah_kategori(self, nama_lama, nama_baru):
        """Ganti nama kategori sekaligus memperbarui semua barang di dalamnya."""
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

    # --- CRUD barang ---
    def tambah_barang(self, sku, nama, kategori, harga, stok=0):
        self.kategori_by_nama(kategori)                 # kategori harus ada
        if sku.strip().casefold() in self.barang:
            raise ValueError(f"SKU '{sku}' sudah dipakai barang lain")
        b = Barang(sku.strip(), nama.strip(),
                   self.kategori_by_nama(kategori).nama, harga, stok)
        self.barang[b.sku.casefold()] = b
        return b

    def ubah_barang(self, sku_lama, **perubahan):
        """ubah_barang("ELK-002", stok=2) — field yang tidak disebut tetap."""
        lama = self.barang_by_sku(sku_lama)
        baru = replace(lama, **perubahan)
        self.kategori_by_nama(baru.kategori)
        if baru.sku.casefold() != lama.sku.casefold():
            if baru.sku.casefold() in self.barang:
                raise ValueError(f"SKU '{baru.sku}' sudah dipakai barang lain")
            del self.barang[lama.sku.casefold()]
        self.barang[baru.sku.casefold()] = baru
        return baru

    def hapus_barang(self, sku):
        b = self.barang_by_sku(sku)
        del self.barang[b.sku.casefold()]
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
    tabel(("SKU", "Nama", "Kategori", "Harga", "Stok"),
          [(b.sku, b.nama, b.kategori, rupiah(b.harga), b.stok) for b in sumber])


def tampil_kategori(inv):
    tabel(("Kategori",), [(k.nama,) for k in inv.kategori.values()])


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


# ---------------------------------------------------------------- aksi menu
def aksi_lihat(inv):
    tampil_barang(inv)


def aksi_cari(inv):
    tampil_barang(inv, inv.cari_barang(tanya("Kata kunci (nama/SKU): ")))


def aksi_tambah(inv):
    sku, nama = tanya("SKU: "), tanya("Nama: ")
    tampil_kategori(inv)
    kategori = tanya("Kategori: ")
    harga = tanya_angka("Harga (Rp): ", 0)
    stok = tanya_angka("Stok: ", 0)
    b = inv.tambah_barang(sku, nama, kategori, harga, stok)
    print(f"  OK: {b.nama} ({b.sku}) ditambahkan")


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


def aksi_hapus(inv):
    b = inv.barang_by_sku(tanya("SKU barang yang dihapus: "))
    if konfirmasi(f"  Hapus {b.sku} - {b.nama}?"):
        inv.hapus_barang(b.sku)
        print("  OK: barang dihapus")
    else:
        print("  Dibatalkan")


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


def aksi_laporan(inv):
    print("\n  Rekap per kategori:")
    tabel(("Kategori", "Jenis", "Total Stok", "Nilai Stok"),
          [(nama, jenis, stok, rupiah(nilai))
           for nama, jenis, stok, nilai in inv.rekap_per_kategori()])
    print(f"\n  Jumlah jenis barang : {len(inv.barang)}")
    print(f"  Total stok          : {inv.total_stok()}")
    print(f"  Total nilai stok    : {rupiah(inv.total_nilai())}")


# ---------------------------------------------------------------- menu
SUBMENU = object()  # aksi yang punya loop sendiri: tidak butuh layar hasil


def aksi_kategori(inv):
    jalankan_menu("Kelola Kategori", MENU_KATEGORI, inv, tampil_kategori)
    return SUBMENU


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


def jalankan_menu(judul, opsi, inv, tampilan=None):
    """Menu penuh -> aksi -> layar hasil yang isinya cuma "0. Kembali" -> menu lagi."""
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
        # layar hasil: hanya menerima 0 untuk kembali
        while input("\n== " + judul + " ==\n  0. Kembali\nPilih: ").strip() != "0":
            print("  ! Masukkan 0 untuk kembali")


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

    # hitungan & sumber dummy utuh
    assert inv.total_nilai() == sum(x.harga * x.stok for x in inv.barang.values())
    assert inv.total_stok() == sum(x.stok for x in inv.barang.values())
    rekap = inv.rekap_per_kategori()
    assert sum(r[1] for r in rekap) == len(inv.barang)          # jenis
    assert sum(r[2] for r in rekap) == inv.total_stok()         # stok
    assert sum(r[3] for r in rekap) == inv.total_nilai()        # nilai
    assert len(rekap) == len(inv.kategori)                      # kategori kosong ikut tampil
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
