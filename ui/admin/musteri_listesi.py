"""Yönetici paneli Müşteri Listesi sayfası: rezervasyonlardan türetilen müşteri tablosu ve arama."""

from datetime import date
import tkinter as tk
from tkinter import ttk

import config
from core.otel import Otel
from ui.ortak import (
    FONT_BASLIK,
    FONT_ETIKET,
    FONT_KUCUK,
    FONT_KUCUK_KALIN,
    FONT_NORMAL,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    Tablo,
    buton_olustur,
    girdi_olustur,
    kart_cerceve,
)


class MusteriListesiSayfasi(Sayfa):
    """Rezervasyonlardan türetilen CRM müşteri kayıtları dizini."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self._build_ui()

    def _build_ui(self):
        """Başlığı, özet çiplerini, arama/filtre çubuğunu ve müşteri tablosunu kurar."""
        # 1. Üst Başlık ve 3 Kompakt KPI Pili
        ust = tk.Frame(self, bg=RENK["acik_bg"], padx=24)
        ust.pack(fill=tk.X, pady=(18, 10))

        baslik_kutu = tk.Frame(ust, bg=RENK["acik_bg"])
        baslik_kutu.pack(side=tk.LEFT, fill=tk.X, expand=True)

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
            text="Rezervasyon geçmişine göre kayıtlı misafir bilgileri ve konaklama durumları",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        sag_kpi = tk.Frame(ust, bg=RENK["acik_bg"])
        sag_kpi.pack(side=tk.RIGHT)

        self.kpi_toplam_lbl = self._kpi_cip_olustur(sag_kpi, "Toplam Kayıt", RENK["metin"])
        self.kpi_tekil_lbl = self._kpi_cip_olustur(sag_kpi, "Tekil Misafir", RENK["marka"])
        self.kpi_aktif_lbl = self._kpi_cip_olustur(sag_kpi, "Aktif Konaklama", RENK["musait"], son=True)

        # 2. Filtre Araç Çubuğu
        filtre_kart = kart_cerceve(self, padx=14, pady=10)
        filtre_kart.pack(fill=tk.X, padx=24, pady=(0, 12))

        tk.Label(
            filtre_kart,
            text="Ara",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.ara_entry = girdi_olustur(filtre_kart, width=26)
        self.ara_entry.pack(side=tk.LEFT, ipady=4, padx=(0, 14))
        self.ara_entry.bind("<KeyRelease>", lambda _e: self.yenile())

        tk.Label(
            filtre_kart,
            text="Durum",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.durum_var = tk.StringVar(value="Tümü")
        self.durum_combo = ttk.Combobox(
            filtre_kart,
            textvariable=self.durum_var,
            values=["Tümü", config.DURUM_AKTIF, config.DURUM_IPTAL],
            state="readonly",
            width=12,
            font=FONT_NORMAL,
        )
        self.durum_combo.pack(side=tk.LEFT, padx=(0, 10))
        self.durum_combo.bind("<<ComboboxSelected>>", lambda _e: self.yenile())

        buton_olustur(
            filtre_kart,
            text="Sıfırla",
            command=self._filtre_sifirla,
            stil="ikincil",
            padx=12,
            pady=5,
        ).pack(side=tk.LEFT)

        self.kayit_sayac_lbl = tk.Label(
            filtre_kart,
            text="0 kayıt",
            bg=RENK["yuzey"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            padx=10,
            pady=4,
        )
        self.kayit_sayac_lbl.pack(side=tk.RIGHT)

        # 3. Tablo Kartı
        tablo_kart = kart_cerceve(self, padx=16, pady=14)
        tablo_kart.pack(fill=tk.BOTH, expand=True, padx=24, pady=(0, 18))

        self.tablo = Tablo(
            tablo_kart,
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
            genislikler=[100, 100, 115, 85, 55, 92, 92, 75],
            yukseklik=18,
        )
        self.tablo.pack(fill=tk.BOTH, expand=True)

    def _kpi_cip_olustur(self, ebeveyn, baslik, deger_renk, son=False):
        """Başlık ve değerden oluşan küçük bir özet kutusu (çip) oluşturur."""
        cip = kart_cerceve(ebeveyn, padx=14, pady=8)
        cip.pack(side=tk.LEFT, padx=(0, 0 if son else 8))
        tk.Label(
            cip,
            text=baslik,
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(anchor="w")
        deger_lbl = tk.Label(
            cip,
            text="0",
            bg=RENK["beyaz"],
            fg=deger_renk,
            font=FONT_BASLIK,
            anchor="w",
        )
        deger_lbl.pack(anchor="w")
        return deger_lbl

    def _filtre_sifirla(self):
        self.ara_entry.delete(0, tk.END)
        self.durum_var.set("Tümü")
        self.yenile()

    def yenile(self):
        """Müşteri listesini ve özet sayılarını yeniden hesaplayıp tabloyu doldurur."""
        tum_musteriler = self.app.otel.musterileri_getir()
        toplam_kayit = len(tum_musteriler)
        tekil_misafir = self.app.istatistik.toplam_musteri()
        aktif_konaklama = len(self.app.istatistik.oteldeki_musteriler(date.today()))

        self.kpi_toplam_lbl.config(text=str(toplam_kayit))
        self.kpi_tekil_lbl.config(text=str(tekil_misafir))
        self.kpi_aktif_lbl.config(text=str(aktif_konaklama))

        anahtar = Otel._kucult(self.ara_entry.get()).strip()
        secili_durum = self.durum_var.get()

        satirlar = []
        etiketler = {}
        for idx, m in enumerate(reversed(tum_musteriler)):
            if secili_durum and secili_durum != "Tümü" and m["durum"] != secili_durum:
                continue
            if anahtar:
                birlesik = Otel._kucult(
                    f"{m['ad']} {m['soyad']} {m['telefon']} {m['rez_no']} {m['oda_no']}"
                )
                if anahtar not in birlesik:
                    continue

            iid = f"m_{idx}_{m['rez_no']}"
            satirlar.append(
                (
                    iid,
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
            etiketler[iid] = "aktif" if m["durum"] == config.DURUM_AKTIF else "iptal"

        self.tablo.doldur(satirlar, etiketler=etiketler)
        self.kayit_sayac_lbl.config(text=f"{len(satirlar)} / {toplam_kayit} kayıt")
