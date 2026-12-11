# Panduan Memahami dan Mempertanggungjawabkan MyCodeReport

Dokumen ini membantu pemilik proyek memahami alasan pembagian modul, cara kerja algoritma, serta bukti pengujian. Bacalah dan coba ubah kode sendiri sebelum menjelaskan proyek kepada pengajar.

## 1. Alur program

1. `main.py` membaca argumen CLI, misalnya direktori, pilihan sorting, dan lokasi laporan.
2. `analyzer.py` mencari file `.py`, membaca kontennya, lalu menghitung metrik.
3. `models.py` menyimpan hasil analisis satu file dalam objek `LaporanFile`.
4. `reporter.py` menyusun ringkasan menjadi teks dan menyimpannya sebagai `.txt`.
5. Folder `tests/` menguji fungsi analisis dan pembuatan laporan secara otomatis.

## 2. Bagian penting yang perlu dipahami

### A. Menghitung jumlah fungsi dengan AST

Python menyediakan modul `ast` untuk membaca struktur sintaks program. `ast.parse(teks)` membentuk pohon sintaks. `ast.walk(pohon)` menelusuri node di dalam pohon. Program menghitung node `FunctionDef` dan `AsyncFunctionDef`, sehingga fungsi biasa dan asynchronous ikut dihitung. Jika sintaks file tidak valid, fungsi mengembalikan 0.

### B. Mengelompokkan baris dengan tokenizer

`tokenize.generate_tokens()` membaca token Python. Token seperti `COMMENT` menunjukkan komentar. Token seperti `NAME`, `NUMBER`, `STRING`, dan operator menunjukkan bagian kode. Baris kosong dihitung dengan memeriksa apakah isi baris hanya whitespace. Komentar inline pada baris yang juga memiliki kode tetap dianggap baris kode.

### C. Mendeteksi file identik dengan SHA-256

`hashlib.sha256(teks.encode('utf-8')).hexdigest()` menghasilkan sidik jari isi file. Jika dua file menghasilkan hash yang sama, program mengelompokkannya sebagai kandidat file identik. Hash ini membandingkan isi file, bukan apakah dua program memiliki perilaku yang sama.

### D. Menghitung jarak dua file

Setiap file diwakili oleh vektor `[jumlah_baris, jumlah_fungsi]`. Jarak dihitung dengan rumus Euclidean:

`d = sqrt((baris_A - baris_B)^2 + (fungsi_A - fungsi_B)^2)`

Contoh: A = [10, 2], B = [13, 6], maka jaraknya adalah `sqrt(3^2 + 4^2) = 5`.

### E. Mengurutkan laporan

Fungsi `urutkan_laporan()` menerima pilihan `baris`, `fungsi`, atau `ukuran`. Fungsi `sorted()` membuat list baru sehingga urutan list awal tidak diubah.


### F. Melacak TODO dan FIXME

Fungsi `analisis_penanda()` memakai `tokenize.generate_tokens()` untuk mengambil token bertipe `COMMENT`. Regex `\\b(TODO|FIXME)\\b` mencari penanda di dalam komentar tersebut. Karena pencarian dibatasi pada token komentar, teks seperti `pesan = "TODO nanti"` tidak dihitung. Setiap temuan menyimpan jenis penanda, nomor baris, dan isi komentar. Hasilnya disimpan pada `LaporanFile` dan ditampilkan oleh `reporter.py`.

## 3. Contoh perintah dan tujuan

| Perintah | Tujuan |
|---|---|
| `python main.py` | Memindai folder saat ini |
| `python main.py . --sort fungsi` | Mengurutkan dari jumlah fungsi paling sedikit |
| `python main.py . --max-line-length 80` | Menandai baris lebih dari 80 karakter |
| `python main.py . --warning-lines 200` | Mengubah ambang peringatan menjadi 200 baris |
| `python main.py . --distance main.py analyzer.py` | Menghitung jarak dua file |
| `python -m unittest discover -v` | Menjalankan seluruh pengujian |
| `python test_thread.py` | Menjalankan dua thread |

## 4. Bukti pengujian

Pengujian otomatis memeriksa:

- pemisahan baris kode, kosong, dan komentar;
- file kosong dan file dengan syntax error;
- jumlah fungsi biasa dan asynchronous;
- ekstensi file dan nilai batas yang tidak valid;
- direktori yang tidak ditemukan dan path yang bukan direktori;
- folder cache yang harus diabaikan;
- dictionary statistik dan sorting;
- jarak vektor dengan input valid maupun tidak valid;
- kesamaan hash dan pengelompokan file duplikat;
- penghitungan TODO/FIXME hanya pada komentar serta lokasi barisnya;
- pembuatan dan penyimpanan laporan;
- alur CLI utama.

Jalankan `python -m unittest discover -v`. Hasil yang diharapkan untuk versi proyek ini adalah seluruh 33 test berstatus `ok` dan diakhiri `OK`.

## 5. Latihan pengembangan mandiri

Agar benar-benar memahami dan mengembangkan proyek, pilih satu latihan berikut, implementasikan sendiri, lalu tambahkan unit test:

1. Tambahkan metrik jumlah kata `TODO` dan `FIXME` pada setiap file.
2. Tambahkan opsi `--top N` untuk menampilkan N file dengan jumlah baris terbanyak.
3. Tambahkan ekspor CSV menggunakan modul standar `csv`.

Sebelum mengubah kode, tulis dahulu contoh input dan output yang kamu harapkan. Setelah implementasi, buat test untuk kondisi normal, input kosong, dan input tidak valid. Catat perubahan yang kamu buat dan alasan desainnya di README.

## 6. Pertanyaan latihan presentasi

1. Mengapa jumlah fungsi dihitung menggunakan AST, bukan mencari teks `def` biasa?
2. Apa perbedaan baris kosong, komentar saja, dan baris kode dengan komentar inline?
3. Mengapa hash SHA-256 digunakan untuk menemukan file dengan isi identik?
4. Apa arti vektor `[jumlah_baris, jumlah_fungsi]` dan bagaimana rumus jaraknya?
5. Mengapa folder `.git` dan `__pycache__` tidak perlu dianalisis?
6. Apa yang dibuktikan oleh unit test ketika direktori tidak ditemukan?
7. Mengapa `join()` diperlukan setelah thread dimulai?

Jawab dengan bahasamu sendiri dan tunjukkan bagian kode yang menjadi buktinya.
