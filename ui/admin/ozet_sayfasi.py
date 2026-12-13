import tkinter as tk
from datetime import date
from tkinter import messagebox

import config
from core import dogrulama
from core.hatalar import OtelHatasi
from ui.ortak import (
    FONT_KUCUK,
    FONT_KUCUK_KALIN,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    buton_olustur,
    girdi_olustur,
    kart_olustur,
    para_formatla,
)


class OzetSayfasi(Sayfa):
    """Yönetici paneli günlük özet kartları sayfası."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self.kart_degerleri = {}
        self._build_ui()

    def _build_ui(self):
        ust = tk.Frame(self, bg=RENK["acik_bg"], padx=28)
        ust.pack(fill=tk.X, pady=(22, 14))

        sol_baslik = tk.Frame(ust, bg=RENK["acik_bg"])
        sol_baslik.pack(side=tk.LEFT)

        tk.Label(
            sol_baslik,
            text="Genel Otel Özeti",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            sol_baslik,
            text="Seçilen tarihe göre güncel oda, misafir ve gelir göstergeleri",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        sag = tk.Frame(ust, bg=RENK["acik_bg"])
        sag.pack(side=tk.RIGHT, anchor="s")

        tk.Label(
            sag,
            text="Tarih (GG.AA.YYYY):",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.tarih_entry = girdi_olustur(sag, width=13)
        self.tarih_entry.insert(0, date.today().strftime(config.EKRAN_TARIH_FORMATI))
        self.tarih_entry.pack(side=tk.LEFT, ipady=5, padx=(0, 8))
        self.tarih_entry.bind("<Return>", lambda _e: self.yenile())

        buton_olustur(
            sag,
            text="Güncelle",
            command=self.yenile,
            stil="birincil",
            padx=14,
            pady=6,
        ).pack(side=tk.LEFT)

        izgara = tk.Frame(self, bg=RENK["acik_bg"], padx=20, pady=6)
        izgara.pack(fill=tk.BOTH, expand=True)

        kart_tanimlari = [
            ("toplam_oda", "Toplam Oda", RENK["marka"]),
            ("dolu_oda", "Dolu Oda", RENK["dolu"]),
            ("bos_oda", "Boş Oda", RENK["musait"]),
            ("doluluk_orani", "Doluluk Oranı", RENK["bronz"]),
            ("aktif_rezervasyon", "Aktif Rezervasyon", RENK["marka_yumusak"]),
            ("toplam_musteri", "Tekil Müşteri", RENK["panel_bg"]),
            ("toplam_gelir", "Toplam Aktif Gelir", RENK["marka"]),
        ]

        for idx, (anahtar, baslik, renk) in enumerate(kart_tanimlari):
            r, c = divmod(idx, 3)
            kart, lbl = kart_olustur(izgara, baslik, "0", renk)
            kart.grid(row=r, column=c, sticky="nsew", padx=8, pady=8)
            self.kart_degerleri[anahtar] = lbl

        for c in range(3):
            izgara.grid_columnconfigure(c, weight=1)

    def yenile(self):
        try:
            tarih = dogrulama.tarih_coz(self.tarih_entry.get())
            ozet = self.app.istatistik.ozet(tarih)
        except OtelHatasi as e:
            messagebox.showerror("Tarih Hatası", str(e))
            return

        self.kart_degerleri["toplam_oda"].config(text=str(ozet["toplam_oda"]))
        self.kart_degerleri["dolu_oda"].config(text=str(ozet["dolu_oda"]))
        self.kart_degerleri["bos_oda"].config(text=str(ozet["bos_oda"]))
        self.kart_degerleri["doluluk_orani"].config(text=f"%{ozet['doluluk_orani']}")
        self.kart_degerleri["aktif_rezervasyon"].config(text=str(ozet["aktif_rezervasyon"]))
        self.kart_degerleri["toplam_musteri"].config(text=str(ozet["toplam_musteri"]))
        self.kart_degerleri["toplam_gelir"].config(text=para_formatla(ozet['toplam_gelir']))
