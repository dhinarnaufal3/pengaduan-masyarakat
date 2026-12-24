"""skema awal"""
import sqlalchemy as sa
from alembic import op

from backend.models.entities import KATEGORI_BAWAAN

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table('kategori',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('kode', sa.String(length=30), nullable=False),
    sa.Column('instansi', sa.String(length=100), nullable=False),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('kode')
    )
    op.create_table('users',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('username', sa.String(length=40), nullable=False),
    sa.Column('nama', sa.String(length=80), nullable=False),
    sa.Column('password_hash', sa.String(length=200), nullable=False),
    sa.Column('role', sa.String(length=10), nullable=False),
    sa.Column('aktif', sa.Boolean(), nullable=False),
    sa.CheckConstraint("role IN ('ADMIN','PETUGAS')", name='ck_users_role'),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('username')
    )
    op.create_table('audit_log',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('waktu', sa.DateTime(timezone=True), nullable=False),
    sa.Column('ip_address', sa.String(length=64), nullable=False),
    sa.Column('method', sa.String(length=8), nullable=False),
    sa.Column('endpoint', sa.String(length=80), nullable=False),
    sa.Column('status_code', sa.Integer(), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=True),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('audit_log', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_audit_log_status_code'), ['status_code'], unique=False)
        batch_op.create_index(batch_op.f('ix_audit_log_waktu'), ['waktu'], unique=False)

    op.create_table('laporan',
    sa.Column('kode', sa.String(length=20), nullable=False),
    sa.Column('nama', sa.String(length=80), nullable=False),
    sa.Column('kontak', sa.String(length=15), nullable=False),
    sa.Column('judul', sa.String(length=120), nullable=False),
    sa.Column('isi', sa.Text(), nullable=False),
    sa.Column('lokasi', sa.String(length=150), nullable=False),
    sa.Column('kategori_id', sa.Integer(), nullable=False),
    sa.Column('prioritas', sa.String(length=10), nullable=False),
    sa.Column('ringkasan', sa.String(length=200), nullable=False),
    sa.Column('sumber_analisis', sa.String(length=30), nullable=False),
    sa.Column('status', sa.String(length=10), nullable=False),
    sa.Column('dibuat', sa.DateTime(timezone=True), nullable=False),
    sa.Column('diubah', sa.DateTime(timezone=True), nullable=False),
    sa.CheckConstraint("prioritas IN ('RENDAH','SEDANG','TINGGI')", name='ck_laporan_prioritas'),
    sa.CheckConstraint("status IN ('DITERIMA','DIPROSES','SELESAI','DITOLAK')",
                       name='ck_laporan_status'),
    sa.ForeignKeyConstraint(['kategori_id'], ['kategori.id'], ondelete='RESTRICT'),
    sa.PrimaryKeyConstraint('kode')
    )
    with op.batch_alter_table('laporan', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_laporan_dibuat'), ['dibuat'], unique=False)
        batch_op.create_index(batch_op.f('ix_laporan_kategori_id'), ['kategori_id'], unique=False)
        batch_op.create_index(batch_op.f('ix_laporan_status'), ['status'], unique=False)

    op.create_table('sesi',
    sa.Column('token_hash', sa.String(length=64), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=False),
    sa.Column('kedaluwarsa', sa.DateTime(timezone=True), nullable=False),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('token_hash')
    )
    with op.batch_alter_table('sesi', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_sesi_user_id'), ['user_id'], unique=False)

    op.create_table('arsip',
    sa.Column('kode', sa.String(length=20), nullable=False),
    sa.Column('waktu', sa.DateTime(timezone=True), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=True),
    sa.ForeignKeyConstraint(['kode'], ['laporan.kode'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('kode')
    )
    op.create_table('evaluasi',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('kode', sa.String(length=20), nullable=False),
    sa.Column('grade', sa.String(length=1), nullable=False),
    sa.Column('similarity_score', sa.Float(), nullable=False),
    sa.Column('notes', sa.Text(), nullable=False),
    sa.Column('sumber', sa.String(length=30), nullable=False),
    sa.Column('dari_cadangan', sa.Boolean(), nullable=False),
    sa.Column('waktu', sa.DateTime(timezone=True), nullable=False),
    sa.CheckConstraint("grade IN ('A','B','C','D')", name='ck_evaluasi_grade'),
    sa.CheckConstraint('similarity_score >= 0 AND similarity_score <= 1', name='ck_evaluasi_skor'),
    sa.ForeignKeyConstraint(['kode'], ['laporan.kode'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('evaluasi', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_evaluasi_kode'), ['kode'], unique=False)

    op.create_table('foto',
    sa.Column('kode', sa.String(length=20), nullable=False),
    sa.Column('mime', sa.String(length=20), nullable=False),
    sa.Column('data', sa.LargeBinary(), nullable=False),
    sa.ForeignKeyConstraint(['kode'], ['laporan.kode'], ondelete='CASCADE'),
    sa.PrimaryKeyConstraint('kode')
    )
    op.create_table('riwayat',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('kode', sa.String(length=20), nullable=False),
    sa.Column('status', sa.String(length=10), nullable=False),
    sa.Column('catatan', sa.String(length=300), nullable=False),
    sa.Column('waktu', sa.DateTime(timezone=True), nullable=False),
    sa.Column('user_id', sa.Integer(), nullable=True),
    sa.ForeignKeyConstraint(['kode'], ['laporan.kode'], ondelete='CASCADE'),
    sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='SET NULL'),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('riwayat', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_riwayat_kode'), ['kode'], unique=False)

    op.bulk_insert(
        sa.table("kategori", sa.column("kode", sa.String), sa.column("instansi", sa.String)),
        [{"kode": k, "instansi": v} for k, v in KATEGORI_BAWAAN.items()])


def downgrade() -> None:
    with op.batch_alter_table('riwayat', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_riwayat_kode'))

    op.drop_table('riwayat')
    op.drop_table('foto')
    with op.batch_alter_table('evaluasi', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_evaluasi_kode'))

    op.drop_table('evaluasi')
    op.drop_table('arsip')
    with op.batch_alter_table('sesi', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_sesi_user_id'))

    op.drop_table('sesi')
    with op.batch_alter_table('laporan', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_laporan_status'))
        batch_op.drop_index(batch_op.f('ix_laporan_kategori_id'))
        batch_op.drop_index(batch_op.f('ix_laporan_dibuat'))

    op.drop_table('laporan')
    with op.batch_alter_table('audit_log', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_audit_log_waktu'))
        batch_op.drop_index(batch_op.f('ix_audit_log_status_code'))

    op.drop_table('audit_log')
    op.drop_table('users')
    op.drop_table('kategori')
