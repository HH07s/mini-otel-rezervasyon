# Yönetici genel özet ekranı.
# Seçilen tarihe göre oda doluluk durumu, aktif rezervasyonlar, müşteri sayısı ve geliri gösterir.

from datetime import date
import tkinter as tk
from tkinter import messagebox, ttk

from core import dogrulama
from core.hatalar import OtelHatasi
from ui.ortak import ARKA_PLAN, Sayfa, tarih_formatla


class OzetSayfasi(Sayfa):
    """Yönetici paneli açılışında temel otel istatistiklerini kartlar halinde gösterir."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app)
        self.kart_degerleri = {}

        # Sayfa başlığı
        baslik = tk.Label(
            self,
            text="Genel Özet",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 13, "bold"),
            anchor="w",
        )
        baslik.pack(fill="x", padx=10, pady=(6, 8))

        # Üst tarih seçim çubuğu
        ust_cubuk = tk.Frame(self, bg=ARKA_PLAN, bd=1, relief="solid", padx=10, pady=8)
        ust_cubuk.pack(fill="x", padx=10, pady=(0, 12))

        tk.Label(
            ust_cubuk,
            text="Tarih (GG.AA.YYYY):",
            bg=ARKA_PLAN,
            fg="#000000",
        ).pack(side="left", padx=(0, 6))

        self.tarih_girdi = tk.Entry(ust_cubuk, width=14, bg=ARKA_PLAN)
        self.tarih_girdi.insert(0, tarih_formatla(date.today()))
        self.tarih_girdi.pack(side="left", padx=(0, 8))
        self.tarih_girdi.bind("<Return>", lambda _olay: self._ozeti_guncelle())

        ttk.Button(
            ust_cubuk,
            text="Özeti Güncelle",
            command=self._ozeti_guncelle,
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            ust_cubuk,
            text="Bugün",
            command=self._bugune_git,
        ).pack(side="left")

        # 7 özet kutusunun yerleştirileceği beyaz ızgara alanı
        kart_alani = tk.Frame(self, bg=ARKA_PLAN)
        kart_alani.pack(fill="both", expand=True, padx=10, pady=4)
        for sutun in range(3):
            kart_alani.grid_columnconfigure(sutun, weight=1)

        kart_tanimlari = [
            ("toplam_oda", "Toplam Oda Sayısı"),
            ("dolu_oda", "Seçili Tarihte Dolu Oda"),
            ("bos_oda", "Seçili Tarihte Boş Oda"),
            ("doluluk_orani", "Doluluk Oranı"),
            ("aktif_rezervasyon", "Aktif Rezervasyon Sayısı"),
            ("toplam_musteri", "Tekil Müşteri Sayısı"),
            ("toplam_gelir", "Toplam Aktif Gelir"),
        ]

        # Her özet bilgisini LabelFrame içinde kalın ve okunaklı bir etiketle gösteriyoruz
        for indeks, (anahtar, baslik_metni) in enumerate(kart_tanimlari):
            satir = indeks // 3
            sutun = indeks % 3
            kutu = tk.LabelFrame(
                kart_alani,
                text=baslik_metni,
                bg=ARKA_PLAN,
                fg="#000000",
                font=("Sans", 10, "bold"),
                padx=14,
                pady=14,
            )
            kutu.grid(row=satir, column=sutun, sticky="nsew", padx=6, pady=6)

            deger_degiskeni = tk.StringVar(value="-")
            self.kart_degerleri[anahtar] = deger_degiskeni
            tk.Label(
                kutu,
                textvariable=deger_degiskeni,
                bg=ARKA_PLAN,
                fg="#000000",
                font=("Sans", 16, "bold"),
            ).pack(anchor="center", pady=6)

    def _bugune_git(self):
        """Tarih alanını bugünün tarihine ayarlar ve özeti yeniden hesaplar."""
        self.tarih_girdi.delete(0, "end")
        self.tarih_girdi.insert(0, tarih_formatla(date.today()))
        self._ozeti_guncelle()

    def _ozeti_guncelle(self):
        """Girilen tarihi doğrular ve istatistik servisinden gelen özet verileri kartlara yazar."""
        try:
            secili_tarih = dogrulama.tarih_coz(self.tarih_girdi.get())
            ozet = self.app.istatistik.ozet(secili_tarih)
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return

        self.kart_degerleri["toplam_oda"].set(str(ozet["toplam_oda"]))
        self.kart_degerleri["dolu_oda"].set(str(ozet["dolu_oda"]))
        self.kart_degerleri["bos_oda"].set(str(ozet["bos_oda"]))
        self.kart_degerleri["doluluk_orani"].set(f"%{ozet['doluluk_orani']}")
        self.kart_degerleri["aktif_rezervasyon"].set(str(ozet["aktif_rezervasyon"]))
        self.kart_degerleri["toplam_musteri"].set(str(ozet["toplam_musteri"]))
        self.kart_degerleri["toplam_gelir"].set(f"{ozet['toplam_gelir']} TL")

    def yenile(self):
        """Sayfa açıldığında mevcut tarihe göre (boşsa bugüne düşerek) özeti günceller."""
        if not self.tarih_girdi.get().strip():
            self.tarih_girdi.insert(0, tarih_formatla(date.today()))
        self._ozeti_guncelle()
