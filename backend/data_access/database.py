"""Koneksi database lewat SQLAlchemy."""
from contextlib import contextmanager

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker


class Database:
    def __init__(self, url: str):
        self.engine = create_engine(url, pool_pre_ping=True)
        if url.startswith("sqlite"):  # hanya untuk uji cepat tanpa PostgreSQL
            event.listen(self.engine, "connect",
                         lambda k, _: k.execute("PRAGMA foreign_keys=ON"))
        self._sesi = sessionmaker(self.engine, expire_on_commit=False)

    @contextmanager
    def sesi(self):
        """Commit bila sukses, rollback bila error."""
        with self._sesi.begin() as s:
            yield s
