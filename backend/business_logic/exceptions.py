"""Domain error: lapisan bisnis tidak tahu apa pun soal HTTP."""


class DomainError(Exception):
    """Kesalahan aturan bisnis."""


class LaporanTidakValid(DomainError):
    """Kesalahan validasi."""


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


class LoginGagal(DomainError):
    pass


class TerlaluBanyakPercobaan(DomainError):
    pass


class DataTidakDitemukan(DomainError):
    pass


class DataBentrok(DomainError):
    pass


class AturanDilanggar(DomainError):
    pass
