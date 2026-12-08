"""Tes regresi untuk bug Inventory. Tanpa mengubah kode produksi.

Jalankan: python3 -m unittest test_inventory -v
"""

import unittest
from unittest.mock import patch

import main
from main import Inventory


class UbahKategoriTest(unittest.TestCase):
    """BUG 1: kategori lama dulu di-pop SEBELUM validasi, jadi hilang saat gagal."""

    def setUp(self):
        self.inv = Inventory()

    def test_nama_sudah_ada_gagal_tanpa_merusak_data(self):
        with self.assertRaises(ValueError):
            self.inv.ubah_kategori("Makanan", "Elektronik")
        # Kategori lama harus tetap ada.
        self.assertIn("makanan", self.inv.kategori)
        # Dan barangnya tidak berpindah kategori.
        self.assertEqual(self.inv.barang_by_sku("MKN-001").kategori, "Makanan")

    def test_nama_kosong_gagal_tanpa_merusak_data(self):
        with self.assertRaises(ValueError):
            self.inv.ubah_kategori("Makanan", "   ")
        self.assertIn("makanan", self.inv.kategori)
        self.assertEqual(self.inv.barang_by_sku("MKN-001").kategori, "Makanan")

    def test_ganti_huruf_besar_kecil_saja_boleh(self):
        baru = self.inv.ubah_kategori("Makanan", "makanan")
        self.assertEqual(baru.nama, "makanan")
        self.assertIn("makanan", self.inv.kategori)
        self.assertEqual(self.inv.barang_by_sku("MKN-001").kategori, "makanan")

    def test_ganti_ke_nama_baru_membawa_semua_barang(self):
        self.inv.tambah_barang("MKN-002", "Roti Tawar", "Makanan", 15_000, 4)
        baru = self.inv.ubah_kategori("Makanan", "Minuman")
        self.assertEqual(baru.nama, "Minuman")
        self.assertNotIn("makanan", self.inv.kategori)
        self.assertIn("minuman", self.inv.kategori)
        for sku in ("MKN-001", "MKN-002"):
            self.assertEqual(self.inv.barang_by_sku(sku).kategori, "Minuman")

    def test_kategori_tidak_ada_tetap_error(self):
        with self.assertRaises(ValueError):
            self.inv.ubah_kategori("Tidak Ada", "Apa Saja")
        self.assertEqual(len(self.inv.kategori), 3)


class UbahBarangTest(unittest.TestCase):
    """BUG 2: ubah_barang menyimpan teks kategori apa adanya."""

    def setUp(self):
        self.inv = Inventory()

    def test_kategori_huruf_kecil_ikut_disearagamkan(self):
        b = self.inv.ubah_barang("ELK-001", kategori="elektronik")
        self.assertEqual(b.kategori, "Elektronik")
        # Tidak ada baris kategori ganda di rekap.
        self.assertEqual(len(self.inv.rekap_per_kategori()), 3)
        self.assertNotIn("elektronik", [r[0] for r in self.inv.rekap_per_kategori()])

    def test_sku_dan_nama_dirapikan(self):
        b = self.inv.ubah_barang("ELK-001", sku="  ELK-009  ", nama="  Kabel Baru  ")
        self.assertEqual(b.sku, "ELK-009")
        self.assertEqual(b.nama, "Kabel Baru")
        self.assertIs(self.inv.barang_by_sku("ELK-009"), b)

    def test_kategori_tidak_ada_tetap_error(self):
        with self.assertRaises(ValueError):
            self.inv.ubah_barang("ELK-001", kategori="Tidak Ada")


class TanyaAngkaTest(unittest.TestCase):
    """BUG 3: isdigit() menerima '²' sehingga int() melempar ValueError."""

    def test_menolak_superscript_dua_lalu_minta_ulang(self):
        with patch("builtins.input", side_effect=["\u00b2", "5"]):
            hasil = main.tanya_angka("Angka: ")
        self.assertEqual(hasil, 5)

    def test_menerima_angka_biasa(self):
        with patch("builtins.input", return_value="12"):
            self.assertEqual(main.tanya_angka("Angka: "), 12)

    def test_default_dipakai_saat_kosong(self):
        with patch("builtins.input", return_value=""):
            self.assertEqual(main.tanya_angka("Angka: ", 7), 7)


class AksiKategoriHapusTest(unittest.TestCase):
    """BUG 4: konfirmasi diminta sebelum kategori dicek ada."""

    def setUp(self):
        self.inv = Inventory()

    def test_kategori_tidak_ada_error_tanpa_konfirmasi(self):
        with patch("builtins.input", return_value="Tidak Ada"), \
             patch("main.konfirmasi") as konfirmasi_mock:
            with self.assertRaises(ValueError):
                main.aksi_kategori_hapus(self.inv)
        konfirmasi_mock.assert_not_called()

    def test_kategori_ada_meminta_konfirmasi(self):
        self.inv.tambah_kategori("Kosong")
        with patch("builtins.input", return_value="Kosong"), \
             patch("main.konfirmasi", return_value=True) as konfirmasi_mock:
            main.aksi_kategori_hapus(self.inv)
        konfirmasi_mock.assert_called_once()


if __name__ == "__main__":
    unittest.main()
