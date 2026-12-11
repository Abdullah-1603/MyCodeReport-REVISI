import subprocess
import sys
import threading
from pathlib import Path


def jalankan_analisis_dan_laporan():
    folder_project = Path(__file__).resolve().parent

    print(
        f"Proses MyCodeReport dimulai oleh "
        f"{threading.current_thread().name}"
    )

    proses = subprocess.run(
        [sys.executable, "main.py"],
        cwd=folder_project,
        check=False
    )

    if proses.returncode == 0:
        print("Analisis dan pembuatan laporan berhasil.")
        print("Laporan tersimpan di folder laporan.")
    else:
        print(
            f"MyCodeReport gagal dijalankan. "
            f"Kode error: {proses.returncode}"
        )


def jalankan_thread():
    thread_analisis = threading.Thread(
        target=jalankan_analisis_dan_laporan,
        name="Thread-MyCodeReport"
    )

    thread_analisis.start()
    thread_analisis.join()

    print("Seluruh proses thread selesai.")

if __name__ == "__main__":
    jalankan_thread()
