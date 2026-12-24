"""Model ORM SQLAlchemy. Skema database dikelola Alembic."""
from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    LargeBinary,
    String,
    Text,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


def _fk(kolom: str, hapus: str, **opsi):
    return mapped_column(ForeignKey(kolom, ondelete=hapus), **opsi)


class UserModel(Base):
    __tablename__ = "users"
    __table_args__ = (CheckConstraint("role IN ('ADMIN','PETUGAS')", name="ck_users_role"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(40), unique=True)
    nama: Mapped[str] = mapped_column(String(80))
    password_hash: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(10))
    aktif: Mapped[bool] = mapped_column(Boolean, default=True)


class SesiModel(Base):
    __tablename__ = "sesi"

    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[int] = _fk("users.id", "CASCADE", index=True)
    kedaluwarsa: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class KategoriModel(Base):
    __tablename__ = "kategori"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    kode: Mapped[str] = mapped_column(String(30), unique=True)
    instansi: Mapped[str] = mapped_column(String(100))


class LaporanModel(Base):
    __tablename__ = "laporan"
    __table_args__ = (
        CheckConstraint("prioritas IN ('RENDAH','SEDANG','TINGGI')", name="ck_laporan_prioritas"),
        CheckConstraint("status IN ('DITERIMA','DIPROSES','SELESAI','DITOLAK')",
                        name="ck_laporan_status"),
    )

    kode: Mapped[str] = mapped_column(String(20), primary_key=True)
    nama: Mapped[str] = mapped_column(String(80))
    kontak: Mapped[str] = mapped_column(String(15))
    judul: Mapped[str] = mapped_column(String(120))
    isi: Mapped[str] = mapped_column(Text)
    lokasi: Mapped[str] = mapped_column(String(150))
    kategori_id: Mapped[int] = _fk("kategori.id", "RESTRICT", index=True)
    prioritas: Mapped[str] = mapped_column(String(10))
    ringkasan: Mapped[str] = mapped_column(String(200))
    sumber_analisis: Mapped[str] = mapped_column(String(30))
    status: Mapped[str] = mapped_column(String(10), index=True)
    dibuat: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    diubah: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    kategori: Mapped[KategoriModel] = relationship(lazy="joined")


class RiwayatModel(Base):
    __tablename__ = "riwayat"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    kode: Mapped[str] = _fk("laporan.kode", "CASCADE", index=True)
    status: Mapped[str] = mapped_column(String(10))
    catatan: Mapped[str] = mapped_column(String(300))
    waktu: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    user_id: Mapped[int | None] = _fk("users.id", "SET NULL", nullable=True)


class FotoModel(Base):
    __tablename__ = "foto"

    kode: Mapped[str] = _fk("laporan.kode", "CASCADE", primary_key=True)
    mime: Mapped[str] = mapped_column(String(20))
    data: Mapped[bytes] = mapped_column(LargeBinary)


class ArsipModel(Base):
    __tablename__ = "arsip"

    kode: Mapped[str] = _fk("laporan.kode", "CASCADE", primary_key=True)
    waktu: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    user_id: Mapped[int | None] = _fk("users.id", "SET NULL", nullable=True)


class EvaluasiModel(Base):
    __tablename__ = "evaluasi"
    __table_args__ = (
        CheckConstraint("grade IN ('A','B','C','D')", name="ck_evaluasi_grade"),
        CheckConstraint("similarity_score >= 0 AND similarity_score <= 1",
                        name="ck_evaluasi_skor"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    kode: Mapped[str] = _fk("laporan.kode", "CASCADE", index=True)
    grade: Mapped[str] = mapped_column(String(1))
    similarity_score: Mapped[float] = mapped_column(Float)
    notes: Mapped[str] = mapped_column(Text)
    sumber: Mapped[str] = mapped_column(String(30))
    dari_cadangan: Mapped[bool] = mapped_column(Boolean)
    waktu: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class AuditLogModel(Base):
    __tablename__ = "audit_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    waktu: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    ip_address: Mapped[str] = mapped_column(String(64))
    method: Mapped[str] = mapped_column(String(8))
    endpoint: Mapped[str] = mapped_column(String(80))
    status_code: Mapped[int] = mapped_column(Integer, index=True)
    user_id: Mapped[int | None] = _fk("users.id", "SET NULL", nullable=True)
