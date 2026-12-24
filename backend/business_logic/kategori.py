"""Kelola kategori dan instansi tujuan."""
from backend.business_logic.exceptions import AturanDilanggar, DataBentrok, DataTidakDitemukan
from backend.business_logic.interfaces import IKategoriRepository
from backend.models.entities import KATEGORI_BAWAAN, Kategori


class KategoriService:
    def __init__(self, repo: IKategoriRepository):
        self._repo = repo

    def daftar(self) -> list[Kategori]:
        return self._repo.semua_kategori()

    def buat(self, kode: str, instansi: str) -> Kategori:
        if kode in {k.kode for k in self.daftar()}:
            raise DataBentrok("Kode kategori sudah ada.")
        return self._repo.tambah_kategori(kode, instansi)

    def ubah(self, id_: int, instansi: str) -> None:
        self._ada(id_)
        self._repo.ubah_kategori(id_, instansi)

    def hapus(self, id_: int) -> None:
        if self._ada(id_).kode in KATEGORI_BAWAAN:
            raise AturanDilanggar("Kategori bawaan dipakai klasifikasi otomatis.")
        if self._repo.dipakai(id_):
            raise AturanDilanggar("Kategori masih dipakai laporan.")
        self._repo.hapus_kategori(id_)

    def _ada(self, id_: int) -> Kategori:
        for k in self.daftar():
            if k.id == id_:
                return k
        raise DataTidakDitemukan("Kategori tidak ditemukan.")
