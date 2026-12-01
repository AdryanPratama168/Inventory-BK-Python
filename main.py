"""Inventory BK - sistem inventory barang (kategori bisnis), satu file.

Jalankan     : python3 main.py
Uji logika   : python3 main.py --check

Tanpa database. Data dummy di bawah disalin ke objek Kategori/Barang saat
program start; CRUD mengubah salinan di memori, bukan kode dummy. Tutup
program, data kembali ke kondisi dummy awal.
"""

import sys
from dataclasses import dataclass


from dataclasses import dataclass


@dataclass
class Kategori:
    id: int
    nama: str


@dataclass
class Barang:
    id: int
    sku: str
    nama: str
    kategori_id: int
    harga: int
    stok: int
    stok_min: int


# --- data dummy awal (boleh diubah bebas, ini cuma isi awal) ---
DUMMY_KATEGORI = ["Elektronik", "Alat Tulis", "Makanan"]

# (sku, nama, nama_kategori, harga, stok, stok_min)
DUMMY_BARANG = [
    ("ELK-001", "Kabel HDMI 2m", "Elektronik", 45000, 12, 5),
    ("ELK-002", "Mouse Wireless", "Elektronik", 120000, 3, 5),
    ("ATK-001", "Pulpen Gel Hitam", "Alat Tulis", 3500, 100, 20),
    ("ATK-002", "Buku Tulis 58 Lembar", "Alat Tulis", 6000, 8, 10),
    ("MKN-001", "Air Mineral 600ml", "Makanan", 3000, 48, 24),
]


class Inventory:
    def __init__(self):
        self.kategori = [Kategori(i + 1, n) for i, n in enumerate(DUMMY_KATEGORI)]
        self.barang = []
        self._next_kategori = len(self.kategori) + 1
        self._next_barang = 1
        for sku, nama, kat, harga, stok, stok_min in DUMMY_BARANG:
            bid = self._next_barang
            self._next_barang += 1
            self.barang.append(
                Barang(bid, sku, nama, self._kategori_id(kat), harga, stok, stok_min)
            )

    # ---------- helper ----------
    def _kategori_id(self, nama):
        for k in self.kategori:
            if k.nama.lower() == nama.lower():
                return k.id
        raise ValueError(f"Kategori '{nama}' tidak ada")

    def nama_kategori(self, kategori_id):
        for k in self.kategori:
            if k.id == kategori_id:
                return k.nama
        return "-"

    def cari_kategori(self, kategori_id):
        for k in self.kategori:
            if k.id == kategori_id:
                return k
        raise ValueError(f"Kategori id {kategori_id} tidak ada")

    def cari_barang_id(self, barang_id):
        for b in self.barang:
            if b.id == barang_id:
                return b
        raise ValueError(f"Barang id {barang_id} tidak ada")

    # ---------- CRUD kategori ----------
    def tambah_kategori(self, nama):
        nama = (nama or "").strip()
        if not nama:
            raise ValueError("Nama kategori tidak boleh kosong")
        if any(k.nama.lower() == nama.lower() for k in self.kategori):
            raise ValueError(f"Kategori '{nama}' sudah ada")
        k = Kategori(self._next_kategori, nama)
        self._next_kategori += 1
        self.kategori.append(k)
        return k

    def ubah_kategori(self, kategori_id, nama):
        k = self.cari_kategori(kategori_id)
        nama = (nama or "").strip()
        if not nama:
            raise ValueError("Nama kategori tidak boleh kosong")
        if any(x.id != k.id and x.nama.lower() == nama.lower() for x in self.kategori):
            raise ValueError(f"Kategori '{nama}' sudah ada")
        k.nama = nama
        return k

    def hapus_kategori(self, kategori_id):
        k = self.cari_kategori(kategori_id)
        dipakai = [b.nama for b in self.barang if b.kategori_id == k.id]
        if dipakai:
            raise ValueError(
                f"Kategori '{k.nama}' masih dipakai {len(dipakai)} barang: "
                + ", ".join(dipakai[:3])
                + ("..." if len(dipakai) > 3 else "")
            )
        self.kategori.remove(k)
        return k

    # ---------- CRUD barang ----------
    def _cek_barang(self, sku, nama, kategori_id, harga, stok, stok_min, abaikan_id=None):
        sku = (sku or "").strip()
        nama = (nama or "").strip()
        if not sku or not nama:
            raise ValueError("SKU dan nama barang tidak boleh kosong")
        if any(b.sku.lower() == sku.lower() and b.id != abaikan_id for b in self.barang):
            raise ValueError(f"SKU '{sku}' sudah dipakai barang lain")
        self.cari_kategori(kategori_id)
        for label, v in (("Harga", harga), ("Stok", stok), ("Stok minimum", stok_min)):
            if not isinstance(v, int) or v < 0:
                raise ValueError(f"{label} harus bilangan bulat >= 0")
        return sku, nama

    def tambah_barang(self, sku, nama, kategori_id, harga, stok, stok_min):
        sku, nama = self._cek_barang(sku, nama, kategori_id, harga, stok, stok_min)
        b = Barang(self._next_barang, sku, nama, kategori_id, harga, stok, stok_min)
        self._next_barang += 1
        self.barang.append(b)
        return b

    def ubah_barang(self, barang_id, sku=None, nama=None, kategori_id=None,
                    harga=None, stok=None, stok_min=None):
        b = self.cari_barang_id(barang_id)
        sku = b.sku if sku is None else sku
        nama = b.nama if nama is None else nama
        kategori_id = b.kategori_id if kategori_id is None else kategori_id
        harga = b.harga if harga is None else harga
        stok = b.stok if stok is None else stok
        stok_min = b.stok_min if stok_min is None else stok_min
        sku, nama = self._cek_barang(sku, nama, kategori_id, harga, stok, stok_min,
                                     abaikan_id=b.id)
        b.sku, b.nama, b.kategori_id = sku, nama, kategori_id
        b.harga, b.stok, b.stok_min = harga, stok, stok_min
        return b

    def hapus_barang(self, barang_id):
        b = self.cari_barang_id(barang_id)
        self.barang.remove(b)
        return b

    def cari_barang(self, kata):
        kata = (kata or "").strip().lower()
        if not kata:
            return list(self.barang)
        return [b for b in self.barang if kata in b.nama.lower() or kata in b.sku.lower()]

    # ---------- laporan ----------
    def stok_menipis(self):
        return sorted(
            (b for b in self.barang if b.stok <= b.stok_min),
            key=lambda b: b.stok - b.stok_min,
        )

    def total_nilai(self):
        return sum(b.harga * b.stok for b in self.barang)


# ==========================================================
# Bagian CLI
# ==========================================================


#!/usr/bin/env python3
"""Inventory BK - program utama (CLI).

Jalankan:  python3 main.py
"""



# ---------- input helpers ----------
def tanya(prompt, default=None):
    raw = input(prompt).strip()
    if not raw:
        return default
    return raw


def tanya_int(prompt, default=None):
    while True:
        raw = input(prompt).strip()
        if not raw and default is not None:
            return default
        if raw.isdigit():
            return int(raw)
        print("  ! Masukkan angka bulat >= 0")


def tanya_id(prompt):
    while True:
        raw = input(prompt).strip()
        if raw.isdigit():
            return int(raw)
        print("  ! Masukkan nomor (angka)")


def konfirmasi(prompt):
    return input(prompt + " [y/n]: ").strip().lower() == "y"


def rupiah(n):
    return "Rp" + format(n, ",d").replace(",", ".")


# ---------- tampilan ----------
def tabel(header, rows):
    widths = [len(str(h)) for h in header]
    for r in rows:
        for i, v in enumerate(r):
            widths[i] = max(widths[i], len(str(v)))
    print("  " + "  ".join(str(h).ljust(widths[i]) for i, h in enumerate(header)))
    print("  " + "  ".join("-" * w for w in widths))
    for r in rows:
        print("  " + "  ".join(str(v).ljust(widths[i]) for i, v in enumerate(r)))


def baris_barang(inv, daftar):
    return [
        (b.id, b.sku, b.nama, inv.nama_kategori(b.kategori_id), rupiah(b.harga), b.stok, b.stok_min)
        for b in daftar
    ]


HEADER_BARANG = ("ID", "SKU", "Nama", "Kategori", "Harga", "Stok", "Min")


def tampil_barang(inv, daftar):
    if not daftar:
        print("  (tidak ada data)")
        return
    tabel(HEADER_BARANG, baris_barang(inv, daftar))


def pilih_kategori(inv):
    tabel(("ID", "Kategori"), [(k.id, k.nama) for k in inv.kategori])
    return tanya_id("  ID kategori: ")


def pilih_barang(inv):
    tampil_barang(inv, inv.barang)
    return tanya_id("  ID barang: ")


# ---------- menu barang ----------
def menu_lihat(inv):
    print("\n== Semua Barang ==")
    tampil_barang(inv, inv.barang)


def menu_cari(inv):
    kata = tanya("Kata kunci (nama/SKU): ", "")
    print()
    tampil_barang(inv, inv.cari_barang(kata))


def menu_tambah(inv):
    print("\n== Tambah Barang ==")
    sku = tanya("SKU: ", "")
    nama = tanya("Nama: ", "")
    kategori_id = pilih_kategori(inv)
    harga = tanya_int("Harga (Rp): ", 0)
    stok = tanya_int("Stok: ", 0)
    stok_min = tanya_int("Stok minimum: ", 0)
    b = inv.tambah_barang(sku, nama, kategori_id, harga, stok, stok_min)
    print(f"  OK: {b.nama} ({b.sku}) ditambahkan, ID {b.id}")


def menu_ubah(inv):
    print("\n== Ubah Barang ==")
    if not inv.barang:
        print("  (belum ada barang)")
        return
    b = inv.cari_barang_id(pilih_barang(inv))
    print(f"  Mengubah: {b.sku} - {b.nama}  (kosongkan = tetap)")
    sku = tanya(f"  SKU [{b.sku}]: ", b.sku)
    nama = tanya(f"  Nama [{b.nama}]: ", b.nama)
    kat = tanya_int(f"  ID kategori [{b.kategori_id} - {inv.nama_kategori(b.kategori_id)}]: ", b.kategori_id)
    harga = tanya_int(f"  Harga [{b.harga}]: ", b.harga)
    stok = tanya_int(f"  Stok [{b.stok}]: ", b.stok)
    stok_min = tanya_int(f"  Stok minimum [{b.stok_min}]: ", b.stok_min)
    inv.ubah_barang(
        b.id,
        sku=sku,
        nama=nama,
        kategori_id=kat,
        harga=harga,
        stok=stok,
        stok_min=stok_min,
    )
    print("  OK: data barang diperbarui")


def menu_hapus(inv):
    print("\n== Hapus Barang ==")
    if not inv.barang:
        print("  (belum ada barang)")
        return
    b = inv.cari_barang_id(pilih_barang(inv))
    if konfirmasi(f"  Hapus {b.sku} - {b.nama}?"):
        inv.hapus_barang(b.id)
        print("  OK: barang dihapus")
    else:
        print("  Dibatalkan")


# ---------- menu kategori ----------
def menu_kategori(inv):
    while True:
        print("\n== Kategori ==")
        tabel(("ID", "Nama"), [(k.id, k.nama) for k in inv.kategori])
        print("  1. Tambah  2. Ubah  3. Hapus  0. Kembali")
        pilih = input("  Pilih: ").strip()
        try:
            if pilih == "1":
                k = inv.tambah_kategori(tanya("  Nama kategori: ", ""))
                print(f"  OK: kategori '{k.nama}' ditambahkan, ID {k.id}")
            elif pilih == "2":
                kid = tanya_id("  ID kategori: ")
                k = inv.cari_kategori(kid)
                nama = tanya(f"  Nama baru [{k.nama}]: ", k.nama)
                inv.ubah_kategori(kid, nama)
                print("  OK: kategori diperbarui")
            elif pilih == "3":
                kid = tanya_id("  ID kategori: ")
                k = inv.cari_kategori(kid)
                if konfirmasi(f"  Hapus kategori '{k.nama}'?"):
                    inv.hapus_kategori(kid)
                    print("  OK: kategori dihapus")
                else:
                    print("  Dibatalkan")
            elif pilih == "0":
                return
            else:
                print("  ! Pilihan tidak ada")
        except ValueError as e:
            print(f"  ! {e}")


# ---------- laporan ----------
def menu_laporan(inv):
    print("\n== Laporan ==")
    print("  Stok menipis (stok <= stok minimum):")
    tipis = inv.stok_menipis()
    if tipis:
        tampil_barang(inv, tipis)
    else:
        print("  (semua stok aman)")
    print(f"\n  Jumlah jenis barang : {len(inv.barang)}")
    print(f"  Total nilai stok    : {rupiah(inv.total_nilai())}")


# ---------- main ----------
MENU = {
    "1": ("Lihat semua barang", menu_lihat),
    "2": ("Cari barang", menu_cari),
    "3": ("Tambah barang", menu_tambah),
    "4": ("Ubah barang", menu_ubah),
    "5": ("Hapus barang", menu_hapus),
    "6": ("Kelola kategori", menu_kategori),
    "7": ("Laporan", menu_laporan),
}


def main():
    inv = Inventory()
    print("=" * 46)
    print("  SISTEM INVENTORY BARANG - Inventory BK")
    print("  (data hanya di memori, tutup = reset ke dummy)")
    print("=" * 46)
    while True:
        print("\nMenu:")
        for k, (label, _) in MENU.items():
            print(f"  {k}. {label}")
        print("  0. Keluar")
        pilih = input("Pilih: ").strip()
        if pilih == "0":
            print("Terima kasih.")
            return
        aksi = MENU.get(pilih)
        if not aksi:
            print("  ! Pilihan tidak ada")
            continue
        try:
            aksi[1](inv)
        except ValueError as e:
            print(f"  ! {e}")


def selfcheck():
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
