import argparse
import sys

from analyzer import hitung_jarak, pindai_direktori, urutkan_laporan
from reporter import buat_teks_laporan, simpan_laporan


def buat_parser():
    parser = argparse.ArgumentParser(
        prog="MyCodeReport",
        description="Memindai file Python dan membuat laporan statistik sederhana.",
    )
    parser.add_argument(
        "direktori", nargs="?", default=".",
        help="Direktori yang dipindai (default: folder saat ini).",
    )
    parser.add_argument(
        "--output", default="laporan/hasil_laporan.txt",
        help="Lokasi penyimpanan laporan TXT.",
    )
    parser.add_argument(
        "--sort", choices=("baris", "fungsi", "ukuran"), default="baris",
        help="Dasar pengurutan laporan.",
    )
    parser.add_argument(
        "--max-line-length", type=int, default=100,
        help="Batas karakter untuk mendeteksi baris panjang (default: 100).",
    )
    parser.add_argument(
        "--warning-lines", type=int, default=150,
        help="Ambang peringatan jumlah baris (default: 150).",
    )
    parser.add_argument(
        "--distance", nargs=2, metavar=("FILE_A", "FILE_B"),
        help="Hitung jarak vektor dua file berdasarkan path relatif.",
    )
    return parser



def jalankan(args):
    if args.max_line_length < 1 or args.warning_lines < 1:
        raise ValueError(
            "Batas panjang baris dan ambang peringatan harus lebih dari 0."
        )

    laporan, statistik, kesalahan = pindai_direktori(
        args.direktori,
        batas_panjang=args.max_line_length
    )

    laporan_terurut = urutkan_laporan(laporan, args.sort)

    teks = buat_teks_laporan(
        laporan_terurut,
        statistik,
        kesalahan,
        batas_baris=args.warning_lines
    )

    tambahan = []

    if args.distance:
        nama_a, nama_b = args.distance

        if nama_a not in statistik or nama_b not in statistik:
            tambahan.append(
                "Jarak tidak dihitung: salah satu nama file tidak ditemukan."
            )
        else:
            vektor_a = (
                statistik[nama_a]["baris"],
                statistik[nama_a]["fungsi"]
            )
            vektor_b = (
                statistik[nama_b]["baris"],
                statistik[nama_b]["fungsi"]
            )

            jarak = hitung_jarak(vektor_a, vektor_b)

            tambahan.append(
                f"Jarak Euclidean {nama_a} ke {nama_b}: {jarak:.2f}"
            )

    if tambahan:
        teks += "\nFITUR TAMBAHAN\n"
        teks += "\n".join(tambahan) + "\n"

    tujuan = simpan_laporan(teks, args.output)

    print(teks, end="")
    print(f"\nLaporan disimpan: {tujuan}")

    return 0



def main():
    args = buat_parser().parse_args()
    try:
        return jalankan(args)
    except (FileNotFoundError, NotADirectoryError, ValueError, OSError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
