"""Satu-satunya lapisan yang mengenal database. ORM mencegah SQL injection."""
from datetime import datetime, timezone

from sqlalchemy import delete, func, select

from backend.audit_log.sinks import IAuditSink
from backend.business_logic.interfaces import (
    IArsip,
    IEvaluasiRepository,
    IFotoReader,
    IKategoriRepository,
    ILaporanReader,
    ILaporanWriter,
    ISesiRepository,
    IUserRepository,
)
from backend.data_access.database import Database
from backend.models import (
    ArsipModel,
    AuditLogModel,
    EvaluasiModel,
    FotoModel,
    KategoriModel,
    LaporanModel,
    RiwayatModel,
    SesiModel,
    UserModel,
)
from backend.models.entities import Evaluasi, Foto, Kategori, Laporan, Pengguna, Riwayat


def _waktu(teks: str) -> datetime:
    return datetime.fromisoformat(teks)


def _teks(waktu: datetime) -> str:
    if waktu.tzinfo is None:  # SQLite tidak menyimpan zona waktu
        waktu = waktu.replace(tzinfo=timezone.utc)
    return waktu.astimezone(timezone.utc).isoformat(timespec="seconds")


def _laporan(m: LaporanModel) -> Laporan:
    return Laporan(
        m.kode, m.nama, m.kontak, m.judul, m.isi, m.lokasi, m.kategori.kode, m.prioritas,
        m.kategori.instansi, m.ringkasan, m.sumber_analisis, m.status,
        _teks(m.dibuat), _teks(m.diubah))


def _pengguna(m: UserModel) -> Pengguna:
    return Pengguna(m.id, m.username, m.nama, m.password_hash, m.role, m.aktif)


class _Dasar:
    def __init__(self, db: Database):
        self._db = db


class LaporanRepository(_Dasar, ILaporanReader, ILaporanWriter, IFotoReader, IArsip):
    def simpan(self, laporan: Laporan, foto: Foto | None = None) -> None:
        with self._db.sesi() as s:  # satu transaksi
            data = laporan._asdict()
            kode_kategori = data.pop("kategori")
            data.pop("instansi")
            data["dibuat"], data["diubah"] = _waktu(data["dibuat"]), _waktu(data["diubah"])
            data["kategori_id"] = self._kategori_id(s, kode_kategori)
            s.add(LaporanModel(**data))
            s.flush()
            s.add(RiwayatModel(kode=laporan.kode, status=laporan.status,
                               catatan="Laporan diterima sistem", waktu=data["dibuat"]))
            if foto:
                s.add(FotoModel(kode=laporan.kode, mime=foto.mime, data=foto.data))

    @staticmethod
    def _kategori_id(s, kode: str) -> int:
        return s.scalar(select(KategoriModel.id).where(KategoriModel.kode == kode))

    def cari(self, kode):
        with self._db.sesi() as s:
            m = s.get(LaporanModel, kode)
            return _laporan(m) if m else None

    def semua(self):
        with self._db.sesi() as s:
            q = select(LaporanModel).order_by(LaporanModel.dibuat.desc(), LaporanModel.kode)
            return [_laporan(m) for m in s.scalars(q)]

    def riwayat(self, kode):
        with self._db.sesi() as s:
            q = select(RiwayatModel).where(RiwayatModel.kode == kode).order_by(RiwayatModel.id)
            return [Riwayat(m.status, m.catatan, _teks(m.waktu)) for m in s.scalars(q)]

    def ubah_status(self, kode, status, catatan, waktu, user_id):
        with self._db.sesi() as s:
            m = s.get(LaporanModel, kode)
            m.status, m.diubah = status, _waktu(waktu)
            s.add(RiwayatModel(kode=kode, status=status, catatan=catatan,
                               waktu=_waktu(waktu), user_id=user_id))

    def ubah(self, kode, data):
        with self._db.sesi() as s:
            m = s.get(LaporanModel, kode)
            m.kategori_id = self._kategori_id(s, data["kategori"])
            for f in ("judul", "isi", "lokasi", "prioritas"):
                setattr(m, f, data[f])
            m.diubah = _waktu(data["diubah"])

    def hapus(self, kode):
        with self._db.sesi() as s:  # foto, riwayat, arsip, evaluasi ikut terhapus (CASCADE)
            s.execute(delete(LaporanModel).where(LaporanModel.kode == kode))

    def ambil_foto(self, kode):
        with self._db.sesi() as s:
            m = s.get(FotoModel, kode)
            return Foto(m.mime, m.data) if m else None

    def kode_berfoto(self):
        with self._db.sesi() as s:
            return set(s.scalars(select(FotoModel.kode)))

    def kode_arsip(self):
        with self._db.sesi() as s:
            return set(s.scalars(select(ArsipModel.kode)))

    def atur_arsip(self, kode, diarsipkan, waktu, user_id):
        with self._db.sesi() as s:
            m = s.get(ArsipModel, kode)
            if diarsipkan and not m:
                s.add(ArsipModel(kode=kode, waktu=_waktu(waktu), user_id=user_id))
            elif not diarsipkan and m:
                s.delete(m)


class EvaluasiRepository(_Dasar, IEvaluasiRepository):
    def tambah(self, evaluasi):
        with self._db.sesi() as s:
            s.add(EvaluasiModel(**{**evaluasi._asdict(), "waktu": _waktu(evaluasi.waktu)}))

    def untuk(self, kode):
        with self._db.sesi() as s:
            q = select(EvaluasiModel).where(EvaluasiModel.kode == kode).order_by(
                EvaluasiModel.id.desc())
            return [Evaluasi(m.kode, m.grade, m.similarity_score, m.notes, m.sumber,
                             m.dari_cadangan, _teks(m.waktu)) for m in s.scalars(q)]


class KategoriRepository(_Dasar, IKategoriRepository):
    def semua_kategori(self):
        with self._db.sesi() as s:
            return [Kategori(m.id, m.kode, m.instansi)
                    for m in s.scalars(select(KategoriModel).order_by(KategoriModel.id))]

    def tambah_kategori(self, kode, instansi):
        with self._db.sesi() as s:
            m = KategoriModel(kode=kode, instansi=instansi)
            s.add(m)
            s.flush()
            return Kategori(m.id, m.kode, m.instansi)

    def ubah_kategori(self, id_, instansi):
        with self._db.sesi() as s:
            s.get(KategoriModel, id_).instansi = instansi

    def hapus_kategori(self, id_):
        with self._db.sesi() as s:
            s.delete(s.get(KategoriModel, id_))

    def dipakai(self, id_):
        with self._db.sesi() as s:
            q = select(func.count()).select_from(LaporanModel).where(
                LaporanModel.kategori_id == id_)
            return s.scalar(q) > 0


class UserRepository(_Dasar, IUserRepository, ISesiRepository):
    def semua_user(self):
        with self._db.sesi() as s:
            return [_pengguna(m) for m in s.scalars(select(UserModel).order_by(UserModel.id))]

    def user_by_id(self, id_):
        with self._db.sesi() as s:
            m = s.get(UserModel, id_)
            return _pengguna(m) if m else None

    def user_by_username(self, username):
        with self._db.sesi() as s:
            m = s.scalar(select(UserModel).where(UserModel.username == username))
            return _pengguna(m) if m else None

    def tambah_user(self, username, nama, password_hash, role):
        with self._db.sesi() as s:
            m = UserModel(username=username, nama=nama, password_hash=password_hash,
                          role=role, aktif=True)
            s.add(m)
            s.flush()
            return _pengguna(m)

    def ubah_user(self, id_, data):
        with self._db.sesi() as s:
            m = s.get(UserModel, id_)
            for kunci, nilai in data.items():
                setattr(m, kunci, nilai)

    def hapus_user(self, id_):
        with self._db.sesi() as s:
            s.delete(s.get(UserModel, id_))

    def buat_sesi(self, token_hash, user_id, kedaluwarsa):
        with self._db.sesi() as s:
            s.execute(delete(SesiModel).where(SesiModel.kedaluwarsa < datetime.now(timezone.utc)))
            s.add(SesiModel(token_hash=token_hash, user_id=user_id, kedaluwarsa=kedaluwarsa))

    def pemilik(self, token_hash, sekarang):
        with self._db.sesi() as s:
            q = (select(UserModel).join(SesiModel, SesiModel.user_id == UserModel.id)
                 .where(SesiModel.token_hash == token_hash, SesiModel.kedaluwarsa > sekarang,
                        UserModel.aktif.is_(True)))
            m = s.scalar(q)
            return _pengguna(m) if m else None

    def hapus_sesi(self, token_hash):
        with self._db.sesi() as s:
            s.execute(delete(SesiModel).where(SesiModel.token_hash == token_hash))

    def hapus_sesi_user(self, user_id):
        with self._db.sesi() as s:
            s.execute(delete(SesiModel).where(SesiModel.user_id == user_id))


class AuditRepository(_Dasar, IAuditSink):
    def simpan(self, baris):
        with self._db.sesi() as s:
            s.add(AuditLogModel(**baris))

    def terbaru(self, limit: int = 100, status_code: int | None = None) -> list[dict]:
        q = select(AuditLogModel).order_by(AuditLogModel.id.desc()).limit(limit)
        if status_code:
            q = q.where(AuditLogModel.status_code == status_code)
        with self._db.sesi() as s:
            return [{"waktu": _teks(m.waktu), "ip_address": m.ip_address, "method": m.method,
                     "endpoint": m.endpoint, "status_code": m.status_code, "user_id": m.user_id}
                    for m in s.scalars(q)]

    def ringkasan(self) -> dict:
        with self._db.sesi() as s:
            frekuensi = s.execute(select(AuditLogModel.status_code, func.count())
                                  .group_by(AuditLogModel.status_code)
                                  .order_by(AuditLogModel.status_code)).all()
            pasangan = s.execute(select(AuditLogModel.status_code, AuditLogModel.endpoint)
                                 .distinct()).all()
            ip = s.scalar(select(func.count(func.distinct(AuditLogModel.ip_address))))
        endpoint: dict[str, list[str]] = {}
        for status, alamat in sorted(pasangan):
            endpoint.setdefault(str(status), []).append(alamat)
        return {"total_request": sum(n for _, n in frekuensi),
                "frekuensi_status": {str(k): n for k, n in frekuensi},
                "endpoint_per_status": endpoint, "ip_unik": ip}
