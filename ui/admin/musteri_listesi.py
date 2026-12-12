import tkinter as tk

import config
from core.otel import Otel
from ui.ortak import RENK, Sayfa, Tablo


class MusteriListesiSayfasi(Sayfa):
    """Rezervasyonlardan türetilen müşteri kayıtları listesi."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self._build_ui()

    def _build_ui(self):
        ust = tk.Frame(self, bg=RENK["acik_bg"], padx=20, pady=14)
        ust.pack(fill=tk.X)

        tk.Label(
            ust,
            text="Müşteri Listesi",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=("Segoe UI", 15, "bold"),
        ).pack(side=tk.LEFT)

        sag = tk.Frame(ust, bg=RENK["acik_bg"])
        sag.pack(side=tk.RIGHT)
        tk.Label(sag, text="Ara:", bg=RENK["acik_bg"], fg=RENK["metin"], font=("Segoe UI", 9, "bold")).pack(
            side=tk.LEFT, padx=(0, 6)
        )
        self.ara_entry = tk.Entry(sag, width=24, font=("Segoe UI", 10), relief=tk.SOLID, bd=1)
        self.ara_entry.pack(side=tk.LEFT, ipady=3)
        self.ara_entry.bind("<KeyRelease>", lambda _e: self.yenile())

        govde = tk.Frame(self, bg=RENK["acik_bg"], padx=20)
        govde.pack(fill=tk.BOTH, expand=True, pady=(0, 16))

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
