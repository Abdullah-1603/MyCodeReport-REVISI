import tempfile
import unittest
from pathlib import Path

from analyzer import pindai_direktori
from reporter import buat_teks_laporan, simpan_laporan

class TestReporter(unittest.TestCase):
    def test_laporan_memuat_ringkasan(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "contoh.py").write_text("def halo():\n    pass\n", encoding="utf-8")
            laporan, statistik, kesalahan = pindai_direktori(folder)
            teks = buat_teks_laporan(laporan, statistik, kesalahan)
            self.assertIn("contoh.py", teks)
            self.assertIn("Total fungsi", teks)
            self.assertIn("Total TODO", teks)
            self.assertIn("Total FIXME", teks)

    def test_simpan_laporan_membuat_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            tujuan = Path(folder) / "folder_baru" / "hasil.txt"
            simpan_laporan("uji laporan\n", tujuan)
            self.assertTrue(tujuan.exists())
            self.assertEqual(tujuan.read_text(encoding="utf-8"), "uji laporan\n")

    def test_laporan_kosong(self):
        teks = buat_teks_laporan([], {}, [])
        self.assertIn("Tidak ditemukan file Python", teks)

    def test_laporan_menampilkan_detail_penanda(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "catatan.py").write_text("# TODO: contoh\\n", encoding="utf-8")
            laporan, statistik, kesalahan = pindai_direktori(folder)
            teks = buat_teks_laporan(laporan, statistik, kesalahan)
            self.assertIn("TODO baris 1", teks)
            self.assertIn("Pekerjaan tertunda", teks)


if __name__ == "__main__":
    unittest.main()
