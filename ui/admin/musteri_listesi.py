# Yönetici müşteri listesi ekranı.
# Ayrı bir müşteri JSON dosyası tutulmaz; kayıtlar Otel üzerinden rezervasyonlardan türetilir.

import tkinter as tk
from tkinter import ttk

from ui.ortak import ARKA_PLAN, Sayfa, Tablo, tarih_formatla


class MusteriListesiSayfasi(Sayfa):
    """Rezervasyon yapmış müşterileri ve ilgili rezervasyon bilgilerini aramalı tabloda gösterir."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app)

        baslik = tk.Label(
            self,
            text="Müşteri Listesi",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 13, "bold"),
            anchor="w",
        )
        baslik.pack(fill="x", padx=10, pady=(6, 8))

        # Üst arama çubuğu
        arama_cerceve = tk.Frame(self, bg=ARKA_PLAN, bd=1, relief="solid", padx=10, pady=8)
        arama_cerceve.pack(fill="x", padx=10, pady=(0, 10))

        tk.Label(
            arama_cerceve,
            text="Müşteri / Telefon / Rez No / Oda No Ara:",
            bg=ARKA_PLAN,
            fg="#000000",
        ).pack(side="left", padx=(0, 6))

        self.arama_girdi = tk.Entry(arama_cerceve, width=28, bg=ARKA_PLAN)
        self.arama_girdi.pack(side="left", padx=(0, 8))
        self.arama_girdi.bind("<Return>", lambda _olay: self._listeyi_yukle())

        ttk.Button(
            arama_cerceve,
            text="Ara",
            command=self._listeyi_yukle,
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            arama_cerceve,
            text="Tümünü Göster",
            command=self._tumunu_goster,
        ).pack(side="left")

        # Müşteri ve rezervasyon bilgilerinin gösterildiği tablo
        tablo_cerceve = tk.LabelFrame(
            self,
            text="Müşteri ve Rezervasyon Kayıtları",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 10, "bold"),
            padx=8,
            pady=8,
        )
        tablo_cerceve.pack(fill="both", expand=True, padx=10, pady=(0, 8))

        self.tablo = Tablo(
            tablo_cerceve,
            sutunlar=("ad", "soyad", "telefon", "rez_no", "oda_no", "giris", "cikis", "durum"),
            basliklar=("Ad", "Soyad", "Telefon", "Rez No", "Oda No", "Giriş", "Çıkış", "Durum"),
            genislikler=(100, 100, 110, 80, 65, 95, 95, 70),
            yukseklik=15,
        )
        self.tablo.pack(fill="both", expand=True)

        # Alt özet etiketi
        self.ozet_etiketi = tk.Label(
            self,
            text="",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 10, "bold"),
            anchor="w",
        )
        self.ozet_etiketi.pack(fill="x", padx=10, pady=(0, 8))

    def _listeyi_yukle(self):
        """Arama boşsa musterileri_getir(), doluysa Türkçe uyumlu rezervasyon_ara() kullanır."""
        anahtar = self.arama_girdi.get().strip()
        if not anahtar:
            kayitlar = self.app.otel.musterileri_getir()
        else:
            # Türkçe İ/I eşleşmesinin Otel._kucult ile birebir aynı çalışması için rezervasyon_ara kullanılır
            eslesen_rezler = self.app.otel.rezervasyon_ara(anahtar)
            kayitlar = [
                {
                    "ad": rez.musteri.ad,
                    "soyad": rez.musteri.soyad,
                    "telefon": rez.musteri.telefon,
                    "rez_no": rez.no,
                    "oda_no": rez.oda_no,
                    "giris": rez.giris,
                    "cikis": rez.cikis,
                    "durum": rez.durum,
                }
                for rez in eslesen_rezler
            ]

        satirlar = [
            (
                kayit["ad"],
                kayit["soyad"],
                kayit["telefon"],
                kayit["rez_no"],
                kayit["oda_no"],
                tarih_formatla(kayit["giris"]),
                tarih_formatla(kayit["cikis"]),
                kayit["durum"],
            )
            for kayit in kayitlar
        ]
        iidler = [kayit["rez_no"] for kayit in kayitlar]
        self.tablo.doldur(satirlar, iidler=iidler)

        tekil_musteri = self.app.istatistik.toplam_musteri()
        self.ozet_etiketi.config(
            text=f"Listelenen Kayıt: {len(satirlar)}  |  Tekil Müşteri Sayısı: {tekil_musteri}"
        )

    def _tumunu_goster(self):
        """Arama kutusunu temizleyip tüm müşteri kayıtlarını yeniden listeler."""
        self.arama_girdi.delete(0, "end")
        self._listeyi_yukle()

    def yenile(self):
        """Ekran açıldığında müşteri tablosunu güncel verilerle yeniler."""
        self._listeyi_yukle()
