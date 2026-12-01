#!/usr/bin/env python3
"""Inventory BK - program utama (CLI).

Jalankan:  python3 main.py
"""

from inventory import Inventory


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


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nDibatalkan. Keluar.")
