import tkinter as tk

import config
from core.otel import Otel
from ui.ortak import (
    FONT_KUCUK,
    FONT_KUCUK_KALIN,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    Tablo,
    girdi_olustur,
)


class MusteriListesiSayfasi(Sayfa):
    """Rezervasyonlardan türetilen müşteri kayıtları listesi."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self._build_ui()

    def _build_ui(self):
        ust = tk.Frame(self, bg=RENK["acik_bg"])
        ust.pack(fill=tk.X, padx=28, pady=(22, 14))

        baslik_kutu = tk.Frame(ust, bg=RENK["acik_bg"])
        baslik_kutu.pack(side=tk.LEFT)

        tk.Label(
            baslik_kutu,
            text="Müşteri Listesi",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
            anchor="w",
        ).pack(anchor="w")
        tk.Label(
            baslik_kutu,
            text="Rezervasyon geçmişine göre kayıtlı misafir bilgileri",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        sag = tk.Frame(ust, bg=RENK["acik_bg"])
        sag.pack(side=tk.RIGHT)
        tk.Label(
            sag,
            text="Ara",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT, padx=(0, 8))
        self.ara_entry = girdi_olustur(sag, width=26)
        self.ara_entry.pack(side=tk.LEFT, ipady=5)
        self.ara_entry.bind("<KeyRelease>", lambda _e: self.yenile())

        govde = tk.Frame(self, bg=RENK["acik_bg"])
        govde.pack(fill=tk.BOTH, expand=True, padx=28, pady=(0, 20))

        self.tablo = Tablo(
            govde,
            sutunlar=[
                ("ad", "Ad"),
                ("soyad", "Soyad"),
                ("tel", "Telefon"),
                ("rez_no", "Rez No"),
                ("oda", "Oda"),
                ("giris", "Giriş"),
                ("cikis", "Çıkış"),
                ("durum", "Durum"),
            ],
            genislikler=[100, 100, 110, 85, 55, 90, 90, 75],
            yukseklik=18,
        )
        self.tablo.pack(fill=tk.BOTH, expand=True)

    def yenile(self):
        anahtar = Otel._kucult(self.ara_entry.get()).strip()
        satirlar = []
        for idx, m in enumerate(reversed(self.app.otel.musterileri_getir())):
            if anahtar:
                birlesik = Otel._kucult(f"{m['ad']} {m['soyad']} {m['telefon']} {m['rez_no']} {m['oda_no']}")
                if anahtar not in birlesik:
                    continue
            satirlar.append(
                (
                    f"m_{idx}_{m['rez_no']}",
                    (
                        m["ad"],
                        m["soyad"],
                        m["telefon"],
                        m["rez_no"],
                        m["oda_no"],
                        m["giris"].strftime(config.EKRAN_TARIH_FORMATI),
                        m["cikis"].strftime(config.EKRAN_TARIH_FORMATI),
                        m["durum"],
                    ),
                )
            )
        self.tablo.doldur(satirlar)
