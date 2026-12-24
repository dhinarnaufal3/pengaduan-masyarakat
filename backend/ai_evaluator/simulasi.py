"""Untuk demo: membuat layanan AI tidak stabil, mati, atau membalas JSON rusak."""
from backend.ai_evaluator.interfaces import IAIEvaluator, IKlasifikasi
from backend.retry_fallback.retry import KegagalanPermanen, KegagalanSementara

MODE = ("normal", "tidak_stabil", "mati", "json_rusak")


class Gangguan:
    def __init__(self):
        self.atur("normal")

    def atur(self, mode: str) -> None:
        self.mode, self._panggilan = mode, 0

    def periksa(self) -> None:
        self._panggilan += 1
        if self.mode == "mati":
            raise KegagalanSementara("Simulasi: layanan AI mati")
        if self.mode == "tidak_stabil" and self._panggilan % 3 != 0:
            raise KegagalanSementara("Simulasi: gangguan sementara")
        if self.mode == "json_rusak":
            raise KegagalanPermanen("Simulasi: keluaran AI bukan JSON yang valid")


class KlasifikasiSimulasi(IKlasifikasi):
    def __init__(self, asli: IKlasifikasi, gangguan: Gangguan):
        self._asli, self._gangguan = asli, gangguan

    def analisis(self, judul, isi):
        self._gangguan.periksa()
        return self._asli.analisis(judul, isi)


class EvaluatorSimulasi(IAIEvaluator):
    def __init__(self, asli: IAIEvaluator, gangguan: Gangguan):
        self._asli, self._gangguan, self.nama = asli, gangguan, asli.nama

    def evaluate(self, judul, isi, lokasi, pembanding):
        self._gangguan.periksa()
        return self._asli.evaluate(judul, isi, lokasi, pembanding)
