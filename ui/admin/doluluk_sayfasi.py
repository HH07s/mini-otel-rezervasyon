import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

import config
from core import dogrulama
from core.hatalar import OtelHatasi
from ui.ortak import (
    FONT_ALT_BASLIK,
    FONT_KALIN,
    FONT_KUCUK_KALIN,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    Tablo,
    buton_olustur,
    girdi_olustur,
    kart_cerceve,
    para_formatla,
)


class DolulukSayfasi(Sayfa):
    """Seçilen tarihteki dolu/boş odalar, doluluk oranı Progressbar'ı ve konaklayan müşteriler."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self._build_ui()

    def _build_ui(self):
        ust = tk.Frame(self, bg=RENK["acik_bg"])
        ust.pack(fill=tk.X, padx=28, pady=(22, 14))

        tk.Label(
            ust,
            text="Günlük Doluluk Durumu",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
        ).pack(side=tk.LEFT)

        sag = tk.Frame(ust, bg=RENK["acik_bg"])
        sag.pack(side=tk.RIGHT)
        tk.Label(
            sag,
            text="Tarih (GG.AA.YYYY)",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT, padx=(0, 8))
        self.tarih_entry = girdi_olustur(sag, width=14)
        self.tarih_entry.insert(0, date.today().strftime(config.EKRAN_TARIH_FORMATI))
        self.tarih_entry.pack(side=tk.LEFT, ipady=5, padx=(0, 8))
        self.tarih_entry.bind("<Return>", lambda _e: self.yenile())

        buton_olustur(
            sag,
            text="Göster",
            command=self.yenile,
            stil="birincil",
            padx=14,
            pady=6,
        ).pack(side=tk.LEFT)

        # Progressbar şeridi
        bar_kutu = kart_cerceve(self, padx=20, pady=14)
        bar_kutu.pack(fill=tk.X, padx=28, pady=(0, 14))

        self.oran_lbl = tk.Label(
            bar_kutu,
            text="Doluluk Oranı: %0.0",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
        )
        self.oran_lbl.pack(anchor="w", pady=(0, 8))

        self.progress = ttk.Progressbar(
            bar_kutu,
            style="Otel.Horizontal.TProgressbar",
            orient=tk.HORIZONTAL,
            mode="determinate",
            maximum=100,
        )
        self.progress.pack(fill=tk.X)

        # Üst sıra: Dolu ve Boş Odalar yan yana
        orta = tk.Frame(self, bg=RENK["acik_bg"])
        orta.pack(fill=tk.BOTH, expand=True, padx=28)

        sol = tk.Frame(orta, bg=RENK["acik_bg"])
        sol.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        tk.Label(
            sol,
            text="Dolu Odalar",
            bg=RENK["acik_bg"],
            fg=RENK["dolu"],
            font=FONT_KALIN,
        ).pack(anchor="w", pady=(0, 6))
        self.dolu_tablo = Tablo(
            sol,
            sutunlar=[("no", "No"), ("tip", "Tip"), ("kap", "Kişi")],
            genislikler=[60, 130, 55],
            yukseklik=7,
        )
        self.dolu_tablo.pack(fill=tk.BOTH, expand=True)

        sag_t = tk.Frame(orta, bg=RENK["acik_bg"])
        sag_t.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        tk.Label(
            sag_t,
            text="Boş Odalar",
            bg=RENK["acik_bg"],
            fg=RENK["musait"],
            font=FONT_KALIN,
        ).pack(anchor="w", pady=(0, 6))
        self.bos_tablo = Tablo(
            sag_t,
            sutunlar=[("no", "No"), ("tip", "Tip"), ("kap", "Kişi"), ("fiyat", "Fiyat")],
            genislikler=[60, 120, 50, 80],
            yukseklik=7,
        )
        self.bos_tablo.pack(fill=tk.BOTH, expand=True)

        # Alt sıra: Oteldeki Müşteriler
        alt = tk.Frame(self, bg=RENK["acik_bg"])
        alt.pack(fill=tk.BOTH, expand=True, padx=28, pady=(14, 20))
        tk.Label(
            alt,
            text="Seçilen Tarihte Konaklayan Müşteriler",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_KALIN,
        ).pack(anchor="w", pady=(0, 6))
        self.musteri_tablo = Tablo(
            alt,
            sutunlar=[("rez", "Rez No"), ("ad", "Müşteri"), ("tel", "Telefon"), ("oda", "Oda"), ("cikis", "Çıkış")],
            genislikler=[85, 160, 110, 60, 95],
            yukseklik=6,
        )
        self.musteri_tablo.pack(fill=tk.BOTH, expand=True)

    def yenile(self):
        try:
            tarih = dogrulama.tarih_coz(self.tarih_entry.get())
            oran = self.app.istatistik.doluluk_orani(tarih)
            dolular = self.app.istatistik.dolu_odalar(tarih)
            boslar = self.app.istatistik.bos_odalar(tarih)
            konaklayanlar = self.app.istatistik.oteldeki_musteriler(tarih)
        except OtelHatasi as e:
            messagebox.showerror("Tarih Hatası", str(e))
            return

        self.oran_lbl.config(
            text=f"Doluluk Oranı: %{oran}  ({len(dolular)} dolu / {len(boslar)} boş)"
        )
        self.progress["value"] = oran

        self.dolu_tablo.doldur([(o.no, (o.no, o.tip, o.kapasite)) for o in dolular])
        self.bos_tablo.doldur([(o.no, (o.no, o.tip, o.kapasite, para_formatla(o.fiyat))) for o in boslar])
        self.musteri_tablo.doldur(
            [
                (
                    r.no,
                    (
                        r.no,
                        r.musteri.tam_ad,
                        r.musteri.telefon,
                        r.oda_no,
                        r.cikis.strftime(config.EKRAN_TARIH_FORMATI),
                    ),
                )
                for r in konaklayanlar
            ]
        )
