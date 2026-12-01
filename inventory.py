"""Inventory BK - logika data.

Semua data hidup di memori selama program jalan. Dummy di bawah hanya
sumber awal: saat program start, isinya disalin ke objek Kategori/Barang,
dan CRUD mengubah salinan itu -- kode dummy tidak pernah ikut berubah.
Tutup program, data balik ke dummy. Tanpa database, tanpa file.
"""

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
