import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from main import buat_parser, jalankan
from models import LaporanFile


class TestAlurUtama(unittest.TestCase):
    def test_parser_memiliki_nilai_default(self):
        args = buat_parser().parse_args([])
        self.assertEqual(args.direktori, ".")
        self.assertEqual(args.sort, "baris")
        self.assertEqual(args.warning_lines, 150)

    def test_model_laporan_membentuk_vektor(self):
        data = LaporanFile("contoh.py", 12, 8, 2, 2, 1, 0, 120, "abc")
        self.assertEqual(data.vektor, (12, 1))
        self.assertIn("contoh.py", data.ringkasan())

    def test_cli_menyimpan_hasil(self):
        with tempfile.TemporaryDirectory() as folder:
            akar = Path(folder) / "sumber"
            akar.mkdir()
            (akar / "app.py").write_text("def mulai():\n    pass\n", encoding="utf-8")
            tujuan = Path(folder) / "hasil" / "laporan.txt"
            args = buat_parser().parse_args([
                str(akar), "--output", str(tujuan)
            ])
            tampilan = io.StringIO()
            with contextlib.redirect_stdout(tampilan):
                kode_keluar = jalankan(args)
            self.assertEqual(kode_keluar, 0)
            self.assertTrue(tujuan.exists())
            self.assertIn("app.py", tujuan.read_text(encoding="utf-8"))
            self.assertIn("Jumlah file Python", tampilan.getvalue())

    def test_opsi_sort_fungsi_mengubah_urutan(self):
        with tempfile.TemporaryDirectory() as folder:
            akar = Path(folder)
            (akar / "banyak_baris.py").write_text("x = 1\n" * 10, encoding="utf-8")
            (akar / "banyak_fungsi.py").write_text("def a(): pass\ndef b(): pass\n", encoding="utf-8")
            hasil = {}
            for mode in ("baris", "fungsi"):
                args = buat_parser().parse_args(
                    [str(akar), "--sort", mode, "--output", str(akar / "out" / f"{mode}.txt")]
                )
                tampilan = io.StringIO()
                with contextlib.redirect_stdout(tampilan):
                    jalankan(args)
                teks = tampilan.getvalue()
                hasil[mode] = teks.index("banyak_baris.py") < teks.index("banyak_fungsi.py")
            self.assertFalse(hasil["baris"])   
            self.assertTrue(hasil["fungsi"])  

    def test_peringatan_file_terlalu_besar(self):
        with tempfile.TemporaryDirectory() as folder:
            akar = Path(folder)
            (akar / "besar.py").write_text("x = 1\n" * 200, encoding="utf-8")
            args = buat_parser().parse_args([str(akar), "--output", str(akar / "o.txt")])
            tampilan = io.StringIO()
            with contextlib.redirect_stdout(tampilan):
                jalankan(args)
            self.assertIn("PERINGATAN: File terlalu besar!", tampilan.getvalue())


if __name__ == "__main__":
    unittest.main()
