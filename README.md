# MyCodeReport

MyCodeReport adalah aplikasi CLI berbasis Python untuk memindai direktori proyek dan membuat laporan statistik file Python (`.py`). Selain menghitung baris dan fungsi, aplikasi mengklasifikasikan baris kode, mendeteksi baris yang terlalu panjang, serta mencari file dengan isi identik.

Proyek ini dibuat untuk final project yang menggabungkan materi CLI, struktur data, sorting, OOP, penyimpanan file, Git dan unit testing, logika kondisi, vektor 2D, bahasa C, dan multithreading.

## Fitur

1. **CLI**: menerima lokasi direktori dan pilihan analisis melalui argumen terminal.
2. **Dictionary**: menyimpan statistik tiap file dengan key nama file relatif.
3. **Sorting**: mengurutkan laporan berdasarkan jumlah baris, fungsi, atau ukuran file.
4. **OOP**: `LaporanFile` pada `models.py` menjadi model data hasil analisis.
5. **Penyimpanan TXT**: membuat laporan dan menyimpannya ke folder tujuan.
6. **Git dan testing**: source code dipisah ke beberapa modul dan diuji dengan `unittest`.
7. **Peringatan**: memberi peringatan jika file melebihi 150 baris (dapat diubah).
8. **Vektor 2D**: menghitung jarak Euclidean berdasarkan pasangan [jumlah baris, jumlah fungsi].
9. **Program C**: `hello.c` dapat dikompilasi dengan GCC.
10. **Threading**: dua thread menjalankan tugas berbeda di `test_thread.py`.

## Pengembangan tambahan

Fitur berikut merupakan pengembangan di luar penghitungan dasar baris dan fungsi:

- **Klasifikasi baris**: memisahkan baris kode aktif, baris kosong, dan baris komentar saja. Komentar inline pada baris kode tetap dihitung sebagai baris kode.
- **Deteksi baris panjang**: menghitung baris yang melewati batas karakter yang ditentukan.
- **Deteksi file identik**: memakai hash SHA-256 untuk mengelompokkan file yang isinya sama.
- **Pelacak TODO/FIXME**: menghitung penanda pekerjaan pada token komentar, menampilkan lokasi baris, dan merangkum totalnya. Kata TODO/FIXME di dalam string tidak ikut dihitung.
- **Validasi input**: memeriksa direktori, ekstensi file, dan nilai batas analisis.
- **Pengecualian folder otomatis**: folder `.git`, `.venv`, `venv`, dan `__pycache__` tidak ikut dipindai.

## Struktur folder

```text
MyCodeReport/
├── main.py
├── analyzer.py
├── models.py
├── reporter.py
├── test_main.py
├── test_thread.py
├── hello.c
├── tests/
│   ├── __init__.py
│   ├── test_analyzer.py
│   └── test_reporter.py
├── laporan/
└── README.md
```

## Persyaratan

- Python 3.9 atau lebih baru.
- GCC untuk mengompilasi `hello.c`.
- Git untuk version control.
- Tidak membutuhkan package Python eksternal.

## Menjalankan aplikasi

```bash
python main.py
```

Memindai direktori tertentu:

```bash
python main.py path/ke/proyek
```

Mengurutkan berdasarkan jumlah fungsi:

```bash
python main.py . --sort fungsi
```

Mengubah batas baris panjang menjadi 80 karakter:

```bash
python main.py . --max-line-length 80
```

Mengubah ambang peringatan menjadi 200 baris:

```bash
python main.py . --warning-lines 200
```

Menghitung jarak dua file (nama mengikuti path relatif dari direktori yang dipindai):

```bash
python main.py . --distance main.py analyzer.py
```

## Menjalankan pengujian

```bash
python -m unittest discover -v
```

Pengujian mencakup klasifikasi baris, penghitungan fungsi, validasi file, batas baris panjang, pemindaian direktori, pengabaian folder cache, sorting, jarak vektor, hash, duplikasi, pelacakan TODO/FIXME (termasuk pengecualian string), dan penyimpanan laporan.

## Menjalankan multithreading

```bash
python test_thread.py
```

## Menjalankan program C

Kompilasi:

```bash
gcc hello.c -o hello.exe
```

Jalankan pada Windows PowerShell:

```powershell
.\hello.exe
```

Output yang diharapkan: `Hello from C!`

## Rumus jarak vektor

Setiap file direpresentasikan oleh vektor `A = [baris, fungsi]`. Jarak antara dua file dihitung menggunakan rumus Euclidean:

`d(A, B) = sqrt((A1 - B1)^2 + (A2 - B2)^2)`

## Alur analisis

1. CLI menerima direktori dan opsi.
2. `analyzer.py` memindai file `.py`, membaca isi, mengklasifikasikan baris, menghitung fungsi, mendeteksi baris panjang, dan membuat hash.
3. `models.py` menyimpan hasil tiap file sebagai objek `LaporanFile`.
4. `reporter.py` menyusun ringkasan dan menyimpan laporan teks.
5. Modul `tests/` menguji perilaku analisis dan pembuatan laporan.

## Panduan memahami kode

Baca [`PANDUAN_PEMAHAMAN.md`](PANDUAN_PEMAHAMAN.md) untuk mempelajari alur modul, algoritma, alasan desain, dan pertanyaan latihan presentasi.

## Catatan batasan

- Penghitungan fungsi memakai AST. File yang memiliki syntax error akan menghasilkan jumlah fungsi 0.
- Klasifikasi baris memakai tokenizer Python dan fallback sederhana jika tokenisasi gagal.
- Hash SHA-256 membandingkan kesamaan isi file, bukan kesamaan perilaku program.
- Jarak Euclidean adalah perbandingan dua metrik sederhana, bukan ukuran kualitas kode secara menyeluruh.
