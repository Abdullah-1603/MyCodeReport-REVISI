import ast
import hashlib
import io
import re
import tokenize
from pathlib import Path

from models import LaporanFile

TOKEN_NON_KODE = {
    tokenize.COMMENT,
    tokenize.NL,
    tokenize.NEWLINE,
    tokenize.INDENT,
    tokenize.DEDENT,
    tokenize.ENDMARKER,
    tokenize.ENCODING,
}


def hitung_fungsi(teks):
    try:
        pohon = ast.parse(teks)
    except SyntaxError:
        return 0

    return sum(
        isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        for node in ast.walk(pohon)
    )


def klasifikasi_baris(teks):
    baris = teks.splitlines()
    total = len(baris)
    kosong = {nomor for nomor, isi in enumerate(baris, start=1) if not isi.strip()}
    komentar = set()
    kode = set()

    try:
        tokens = tokenize.generate_tokens(io.StringIO(teks).readline)
        for token in tokens:
            nomor_baris = token.start[0]
            if token.type == tokenize.COMMENT:
                komentar.add(nomor_baris)
            elif token.type not in TOKEN_NON_KODE and token.string.strip():
                kode.add(nomor_baris)
    except (tokenize.TokenError, IndentationError):
        kode = {
            nomor for nomor, isi in enumerate(baris, start=1)
            if isi.strip() and not isi.lstrip().startswith("#")
        }
        komentar = {
            nomor for nomor, isi in enumerate(baris, start=1)
            if isi.strip().startswith("#")
        }

    komentar_saja = komentar - kode - kosong
    kode_aktif = set(range(1, total + 1)) - kosong - komentar_saja
    return len(kode_aktif), len(kosong), len(komentar_saja)



def analisis_penanda(teks):
    """Menghitung TODO/FIXME hanya pada token komentar, bukan string kode.

    Menghasilkan jumlah TODO, jumlah FIXME, dan detail lokasi setiap penanda.
    """
    jumlah_todo = 0
    jumlah_fixme = 0
    detail = []
    pola = re.compile(r"\b(TODO|FIXME)\b", re.IGNORECASE)

    try:
        tokens = tokenize.generate_tokens(io.StringIO(teks).readline)
        for token in tokens:
            if token.type != tokenize.COMMENT:
                continue
            for cocok in pola.finditer(token.string):
                jenis = cocok.group(1).upper()
                if jenis == "TODO":
                    jumlah_todo += 1
                else:
                    jumlah_fixme += 1
                detail.append({
                    "jenis": jenis,
                    "baris": token.start[0],
                    "komentar": token.string.strip(),
                })
    except (tokenize.TokenError, IndentationError):
        pass

    return jumlah_todo, jumlah_fixme, tuple(detail)


def buat_sidik_jari(teks):
    return hashlib.sha256(teks.encode("utf-8")).hexdigest()


def analisis_file(path_file, batas_panjang=100):
    path_file = Path(path_file)
    if not path_file.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {path_file}")
    if not path_file.is_file():
        raise ValueError(f"Path bukan file: {path_file}")
    if path_file.suffix.lower() != ".py":
        raise ValueError(f"File harus berekstensi .py: {path_file.name}")
    if batas_panjang < 1:
        raise ValueError("Batas panjang baris minimal 1 karakter.")

    data = path_file.read_bytes()
    teks = data.decode("utf-8-sig", errors="replace")
    baris = teks.splitlines()
    kode, kosong, komentar = klasifikasi_baris(teks)
    fungsi = hitung_fungsi(teks)
    todo, fixme, detail_penanda = analisis_penanda(teks)
    baris_panjang = sum(len(isi.expandtabs(8)) > batas_panjang for isi in baris)

    return LaporanFile(
        nama_file=str(path_file),
        jumlah_baris=len(baris),
        jumlah_baris_kode=kode,
        jumlah_baris_kosong=kosong,
        jumlah_baris_komentar=komentar,
        jumlah_fungsi=fungsi,
        jumlah_baris_panjang=baris_panjang,
        ukuran_byte=len(data),
        sidik_jari=buat_sidik_jari(teks),
        jumlah_todo=todo,
        jumlah_fixme=fixme,
        detail_penanda=detail_penanda,
    )


def pindai_direktori(direktori, batas_panjang=100, abaikan_direktori=None):
    akar = Path(direktori).expanduser().resolve()
    if not akar.exists():
        raise FileNotFoundError(f"Direktori tidak ditemukan: {direktori}")
    if not akar.is_dir():
        raise NotADirectoryError(f"Path bukan direktori: {direktori}")

    abaikan = set(abaikan_direktori or {".git", ".venv", "venv", "__pycache__"})
    laporan = []
    statistik = {}
    kesalahan = []

    for path_file in sorted(akar.rglob("*.py")):
        relatif = path_file.relative_to(akar)
        if any(bagian in abaikan for bagian in relatif.parts):
            continue
        try:
            hasil = analisis_file(path_file, batas_panjang)
            hasil = LaporanFile(
                nama_file=relatif.as_posix(),
                jumlah_baris=hasil.jumlah_baris,
                jumlah_baris_kode=hasil.jumlah_baris_kode,
                jumlah_baris_kosong=hasil.jumlah_baris_kosong,
                jumlah_baris_komentar=hasil.jumlah_baris_komentar,
                jumlah_fungsi=hasil.jumlah_fungsi,
                jumlah_baris_panjang=hasil.jumlah_baris_panjang,
                ukuran_byte=hasil.ukuran_byte,
                sidik_jari=hasil.sidik_jari,
                jumlah_todo=hasil.jumlah_todo,
                jumlah_fixme=hasil.jumlah_fixme,
                detail_penanda=hasil.detail_penanda,
            )
            laporan.append(hasil)
            statistik[hasil.nama_file] = {
                "baris": hasil.jumlah_baris,
                "baris_kode": hasil.jumlah_baris_kode,
                "baris_kosong": hasil.jumlah_baris_kosong,
                "baris_komentar": hasil.jumlah_baris_komentar,
                "fungsi": hasil.jumlah_fungsi,
                "baris_panjang": hasil.jumlah_baris_panjang,
                "ukuran_byte": hasil.ukuran_byte,
                "sha256": hasil.sidik_jari,
                "todo": hasil.jumlah_todo,
                "fixme": hasil.jumlah_fixme,
            }
        except (OSError, UnicodeError, ValueError) as error:
            kesalahan.append(f"{relatif.as_posix()}: {error}")

    return laporan, statistik, kesalahan


def kelompok_file_duplikat(daftar_laporan):
    kelompok = {}
    for item in daftar_laporan:
        kelompok.setdefault(item.sidik_jari, []).append(item.nama_file)
    return [nama for nama in kelompok.values() if len(nama) > 1]


def urutkan_laporan(daftar_laporan, berdasarkan="baris"):
    kunci = {
        "baris": lambda item: (item.jumlah_baris, item.nama_file.lower()),
        "fungsi": lambda item: (item.jumlah_fungsi, item.nama_file.lower()),
        "ukuran": lambda item: (item.ukuran_byte, item.nama_file.lower()),
    }
    if berdasarkan not in kunci:
        raise ValueError("Pilihan sorting harus: baris, fungsi, atau ukuran.")
    return sorted(daftar_laporan, key=kunci[berdasarkan])


def hitung_jarak(vektor_a, vektor_b):
    if len(vektor_a) != 2 or len(vektor_b) != 2:
        raise ValueError("Setiap vektor harus memiliki tepat dua nilai.")
    if any(not isinstance(nilai, (int, float)) for nilai in (*vektor_a, *vektor_b)):
        raise TypeError("Isi vektor harus berupa angka.")
    return ((vektor_a[0] - vektor_b[0]) ** 2 +
            (vektor_a[1] - vektor_b[1]) ** 2) ** 0.5
