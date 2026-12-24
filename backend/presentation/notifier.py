"""Meneruskan kejadian ke server WebSocket Node.js."""
import json
import logging
import urllib.request

from backend.business_logic.interfaces import INotifier


class NullNotifier(INotifier):
    def kirim(self, pesan):
        pass


class HttpNotifier(INotifier):
    def __init__(self, url: str, kunci: str):
        self._url, self._kunci = url, kunci

    def kirim(self, pesan):
        req = urllib.request.Request(self._url, data=json.dumps(pesan).encode(), headers={
            "Content-Type": "application/json", "X-Internal-Key": self._kunci})
        try:
            urllib.request.urlopen(req, timeout=2).close()
        except OSError as e:  # monitoring mati tidak boleh menggagalkan laporan
            logging.getLogger("pengaduan").warning("notifikasi gagal: %s", type(e).__name__)
