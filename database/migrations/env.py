"""Alembic membaca alamat database dari environment variable."""
from alembic import context
from sqlalchemy import create_engine

from backend.config import Settings
from backend.models import Base

url = context.config.get_main_option("sqlalchemy.url") or Settings.from_env().database_url
with create_engine(url).connect() as koneksi:
    context.configure(connection=koneksi, target_metadata=Base.metadata, render_as_batch=True)
    with context.begin_transaction():
        context.run_migrations()
