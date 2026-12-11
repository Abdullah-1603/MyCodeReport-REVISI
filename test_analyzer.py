import tempfile
import unittest
from pathlib import Path

from analyzer import (
    analisis_file,
    analisis_penanda,
    buat_sidik_jari,
    hitung_fungsi,
    hitung_jarak,
    klasifikasi_baris,
    kelompok_file_duplikat,
    pindai_direktori,
    urutkan_laporan,
)


class TestKlasifikasiBaris(unittest.TestCase):
    def test_memisahkan_kode_kosong_dan_komentar(self):
        sumber = "# komentar\n\nx = 10  # catatan\nprint(x)\n"
        self.assertEqual(klasifikasi_baris(sumber), (2, 1, 1))

    def test_file_kosong(self):
        self.assertEqual(klasifikasi_baris(""), (0, 0, 0))

    def test_hanya_spasi_dianggap_kosong(self):
        self.assertEqual(klasifikasi_baris("  \n\t\n"), (0, 2, 0))

    def test_syntax_error_tetap_dapat_dihitung(self):
        sumber = "# komentar\ndef salah(:\n    pass\n"
        kode, kosong, komentar = klasifikasi_baris(sumber)
        self.assertEqual((kode, kosong, komentar), (2, 0, 1))


class TestAnalisisPenanda(unittest.TestCase):
    def test_menghitung_todo_fixme_hanya_di_komentar(self):
        sumber = (
            "# TODO: lengkapi validasi\n"
            "pesan = 'FIXME bukan komentar'\n"
            "x = 1  # FIXME: perbaiki kondisi\n"
            "# TODO dan FIXME dalam satu komentar\n"
        )
        todo, fixme, detail = analisis_penanda(sumber)
        self.assertEqual((todo, fixme), (2, 2))
        self.assertEqual([item["baris"] for item in detail], [1, 3, 4, 4])

    def test_tidak_menemukan_penanda(self):
        self.assertEqual(analisis_penanda("print('halo')\n"), (0, 0, ()))


class TestAnalisisFile(unittest.TestCase):
    def test_menghitung_fungsi_dan_async(self):
        sumber = "def satu():\n    pass\nasync def dua():\n    pass\n"
        self.assertEqual(hitung_fungsi(sumber), 2)

    def test_syntax_error_menghasilkan_nol_fungsi(self):
        self.assertEqual(hitung_fungsi("def rusak(:\n pass"), 0)

    def test_mendeteksi_baris_panjang(self):
        with tempfile.TemporaryDirectory() as folder:
            file_py = Path(folder) / "panjang.py"
            file_py.write_text("x = '123456789'\ny = 1\n", encoding="utf-8")
            hasil = analisis_file(file_py, batas_panjang=8)
            self.assertEqual(hasil.jumlah_baris_panjang, 1)

    def test_menolak_ekstensi_selain_py(self):
        with tempfile.TemporaryDirectory() as folder:
            file_txt = Path(folder) / "catatan.txt"
            file_txt.write_text("halo", encoding="utf-8")
            with self.assertRaises(ValueError):
                analisis_file(file_txt)

    def test_menolak_batas_panjang_nol(self):
        with tempfile.TemporaryDirectory() as folder:
            file_py = Path(folder) / "a.py"
            file_py.write_text("pass", encoding="utf-8")
            with self.assertRaises(ValueError):
                analisis_file(file_py, batas_panjang=0)

    def test_file_tidak_ditemukan(self):
        with self.assertRaises(FileNotFoundError):
            analisis_file("file_yang_tidak_ada.py")

    def test_analisis_file_menyimpan_jumlah_todo_fixme(self):
        with tempfile.TemporaryDirectory() as folder:
            file_py = Path(folder) / "catatan.py"
            file_py.write_text("# TODO: a\\n# FIXME: b\\n", encoding="utf-8")
            hasil = analisis_file(file_py)
            self.assertEqual(hasil.jumlah_todo, 1)
            self.assertEqual(hasil.jumlah_fixme, 1)
            self.assertEqual(len(hasil.detail_penanda), 2)


class TestPemindaianDanAlgoritma(unittest.TestCase):
    def test_scan_menyimpan_statistik_dictionary(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "demo.py").write_text("def halo():\n    pass\n", encoding="utf-8")
            laporan, statistik, kesalahan = pindai_direktori(folder)
            self.assertEqual(len(laporan), 1)
            self.assertEqual(statistik["demo.py"]["fungsi"], 1)
            self.assertEqual(kesalahan, [])

    def test_scan_mengabaikan_folder_cache(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "__pycache__").mkdir()
            Path(folder, "__pycache__", "cache.py").write_text("pass", encoding="utf-8")
            Path(folder, "utama.py").write_text("pass", encoding="utf-8")
            laporan, _, _ = pindai_direktori(folder)
            self.assertEqual([item.nama_file for item in laporan], ["utama.py"])

    def test_direktori_tidak_ditemukan(self):
        with self.assertRaises(FileNotFoundError):
            pindai_direktori("folder_tidak_ada_98765")

    def test_path_file_bukan_direktori(self):
        with tempfile.TemporaryDirectory() as folder:
            file_py = Path(folder) / "a.py"
            file_py.write_text("pass", encoding="utf-8")
            with self.assertRaises(NotADirectoryError):
                pindai_direktori(file_py)

    def test_sorting_berdasarkan_fungsi(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "a.py").write_text("pass\n", encoding="utf-8")
            Path(folder, "b.py").write_text("def a():\n pass\ndef b():\n pass\n", encoding="utf-8")
            laporan, _, _ = pindai_direktori(folder)
            hasil = urutkan_laporan(laporan, "fungsi")
            self.assertEqual(hasil[0].nama_file, "a.py")

    def test_sorting_menolak_kolom_tidak_valid(self):
        with self.assertRaises(ValueError):
            urutkan_laporan([], "tanggal")

    def test_jarak_euclidean(self):
        self.assertAlmostEqual(hitung_jarak((3, 4), (0, 0)), 5.0)

    def test_jarak_menolak_vektor_bukan_2d(self):
        with self.assertRaises(ValueError):
            hitung_jarak((1, 2, 3), (1, 2))

    def test_jarak_menolak_data_nonangka(self):
        with self.assertRaises(TypeError):
            hitung_jarak((1, "dua"), (0, 0))

    def test_hash_sama_untuk_teks_sama(self):
        self.assertEqual(buat_sidik_jari("print(1)"), buat_sidik_jari("print(1)"))

    def test_deteksi_file_duplikat(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "satu.py").write_text("print('sama')\n", encoding="utf-8")
            Path(folder, "dua.py").write_text("print('sama')\n", encoding="utf-8")
            laporan, _, _ = pindai_direktori(folder)
            self.assertEqual(kelompok_file_duplikat(laporan), [["dua.py", "satu.py"]])

if __name__ == "__main__":
    unittest.main()
