"""Domain error: lapisan bisnis tidak tahu apa pun soal HTTP (Modul 5)."""


class DomainError(Exception):
    """Induk semua kesalahan aturan bisnis."""


class LaporanTidakValid(DomainError):
    pass


class LaporanDuplikat(DomainError):
    pass


class LaporanTidakDitemukan(DomainError):
    pass


class TransisiStatusTidakSah(DomainError):
    pass


class ArsipTidakSah(DomainError):
    pass


class FotoTidakDitemukan(DomainError):
    pass
