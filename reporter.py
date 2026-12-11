from pathlib import Path

from analyzer import kelompok_file_duplikat


def buat_teks_laporan(daftar_laporan, statistik, kesalahan=None, batas_baris=150):
    kesalahan = kesalahan or []
    hasil = [
        "========== LAPORAN MYCODEREPORT ==========",
        "Analisis file Python (.py)",
        "",
    ]

    if not daftar_laporan:
        hasil.append("Tidak ditemukan file Python yang dapat dianalisis.")
    else:
        hasil.append(
            f"{'No.':<4} {'Nama File':<30} {'Baris':>7} {'Kode':>7} "
            f"{'Fungsi':>7} {'Panjang':>8} {'TODO':>6} {'FIXME':>6}"
        )
        hasil.append("-" * 75)
        for nomor, item in enumerate(daftar_laporan, start=1):
            hasil.append(
                f"{nomor:<4} {item.nama_file:<30.30} {item.jumlah_baris:>7} "
                f"{item.jumlah_baris_kode:>7} {item.jumlah_fungsi:>7} "
                f"{item.jumlah_baris_panjang:>8} {item.jumlah_todo:>6} "
                f"{item.jumlah_fixme:>6}"
            )
            for penanda in item.detail_penanda:
                hasil.append(
                    f"     {penanda['jenis']} baris {penanda['baris']}: "
                    f"{penanda['komentar']}"
                )
            if item.jumlah_baris > batas_baris:
                hasil.append("     PERINGATAN: File terlalu besar!")

    total_file = len(statistik)
    total_baris = sum(data["baris"] for data in statistik.values())
    total_kode = sum(data["baris_kode"] for data in statistik.values())
    total_fungsi = sum(data["fungsi"] for data in statistik.values())
    total_ukuran = sum(data["ukuran_byte"] for data in statistik.values())
    total_todo = sum(data.get("todo", 0) for data in statistik.values())
    total_fixme = sum(data.get("fixme", 0) for data in statistik.values())

    hasil.extend([
        "",
        "RINGKASAN",
        f"Jumlah file Python : {total_file}",
        f"Total baris        : {total_baris}",
        f"Total baris kode   : {total_kode}",
        f"Total fungsi       : {total_fungsi}",
        f"Total ukuran       : {total_ukuran} byte",
        f"Total TODO         : {total_todo}",
        f"Total FIXME        : {total_fixme}",
        f"Pekerjaan tertunda : {total_todo + total_fixme}",
    ])

    duplikat = kelompok_file_duplikat(daftar_laporan)
    hasil.append(f"Kelompok file identik: {len(duplikat)}")
    for nomor, kelompok in enumerate(duplikat, start=1):
        hasil.append(f"  Duplikat {nomor}: {', '.join(kelompok)}")

    if kesalahan:
        hasil.extend(["", "FILE YANG TIDAK DAPAT DIPROSES"])
        hasil.extend(f"- {pesan}" for pesan in kesalahan)

    return "\n".join(hasil) + "\n"


def simpan_laporan(teks_laporan, lokasi_output):
    lokasi_output = Path(lokasi_output)
    lokasi_output.parent.mkdir(parents=True, exist_ok=True)

    with open(lokasi_output, "w", encoding="utf-8") as file:
        file.write(teks_laporan)

    return lokasi_output
