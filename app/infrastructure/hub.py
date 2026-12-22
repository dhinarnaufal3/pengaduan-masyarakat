"""Mengelola koneksi WebSocket (Modul 9)."""
import asyncio


class ConnectionHub:
    def __init__(self):
        self._klien: set = set()

    @property
    def jumlah(self) -> int:
        return len(self._klien)

    async def sambung(self, ws) -> None:
        await ws.accept()
        self._klien.add(ws)
        await self.siarkan({"type": "online", "jumlah": self.jumlah})

    async def putus(self, ws) -> None:
        self._klien.discard(ws)
        await self.siarkan({"type": "online", "jumlah": self.jumlah})

    async def siarkan(self, pesan: dict) -> None:
        daftar = list(self._klien)
        hasil = await asyncio.gather(*(ws.send_json(pesan) for ws in daftar),
                                     return_exceptions=True)
        for ws, galat in zip(daftar, hasil):
            if isinstance(galat, Exception):
                self._klien.discard(ws)
