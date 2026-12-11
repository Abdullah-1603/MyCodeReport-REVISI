from dataclasses import dataclass

@dataclass(frozen=True)
class LaporanFile:

    nama_file: str
    jumlah_baris: int
    jumlah_baris_kode: int
    jumlah_baris_kosong: int
    jumlah_baris_komentar: int
    jumlah_fungsi: int
    jumlah_baris_panjang: int
    ukuran_byte: int
    sidik_jari: str
    jumlah_todo: int = 0
    jumlah_fixme: int = 0
    detail_penanda: tuple = ()

    @property
    def vektor(self):
        return (self.jumlah_baris, self.jumlah_fungsi)

    def ringkasan(self):
        return (
            f"{self.nama_file}: {self.jumlah_baris} baris, "
            f"{self.jumlah_fungsi} fungsi, {self.jumlah_baris_kode} baris kode"
        )
