"""Aturan foto bukti: jenis dan ukuran diperiksa dari isi file, bukan dari nama."""
import base64
import binascii

from app.business_logic.entities import Foto
from app.business_logic.exceptions import LaporanTidakValid

MAKS_BYTE = 2 * 1024 * 1024


def jenis_gambar(data: bytes) -> str | None:
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def baca_foto(teks: str) -> Foto:
    """Menerima base64, dengan atau tanpa awalan 'data:image/...;base64,'."""
    if teks.startswith("data:"):
        teks = teks.partition(",")[2]
    try:
        data = base64.b64decode(teks, validate=True)
    except (binascii.Error, ValueError) as e:
        raise LaporanTidakValid("Foto rusak atau tidak terbaca.") from e
    if len(data) > MAKS_BYTE:
        raise LaporanTidakValid("Ukuran foto maksimal 2 MB.")
    mime = jenis_gambar(data)
    if mime is None:
        raise LaporanTidakValid("Foto harus berformat JPG, PNG, atau WEBP.")
    return Foto(mime, data)
