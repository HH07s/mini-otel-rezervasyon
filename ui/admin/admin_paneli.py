# Yönetici paneli ana çerçevesi ve sol gezinme menüsü (Proje Planı Bölüm 6.1 ve 6.5).
# Sol taraftaki menü üzerinden 6 alt yönetim sayfası arasında geçiş sağlar.

import tkinter as tk
from tkinter import ttk

from ui.admin.doluluk_sayfasi import DolulukSayfasi
from ui.admin.istatistik_sayfasi import IstatistikSayfasi
from ui.admin.musteri_listesi import MusteriListesiSayfasi
from ui.admin.oda_yonetimi import OdaYonetimiSayfasi
from ui.admin.ozet_sayfasi import OzetSayfasi
from ui.admin.rezervasyon_yonetimi import RezervasyonYonetimiSayfasi
from ui.ortak import ARKA_PLAN, Sayfa


class AdminPaneli(Sayfa):
    """Yönetici ekranının ana konteyneri; sol menü ve sağ içerik alanını yönetir."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app)
        self.aktif_alt_sayfa = "ozet"

        # Sol tarafta ince çerçeveli sade beyaz gezinme menüsü oluşturuyoruz
        self.sol_menu = tk.Frame(self, bg=ARKA_PLAN, relief="groove", bd=1, width=210)
        self.sol_menu.pack(side="left", fill="y", padx=(8, 4), pady=8)
        self.sol_menu.pack_propagate(False)

        # Sağ tarafta seçilen alt sayfanın gösterileceği ana içerik alanı
        self.icerik = tk.Frame(self, bg=ARKA_PLAN)
        self.icerik.pack(side="right", fill="both", expand=True, padx=(4, 8), pady=8)
        self.icerik.grid_rowconfigure(0, weight=1)
        self.icerik.grid_columnconfigure(0, weight=1)

        self._sol_menuyu_kur()
        self._alt_sayfalari_kur()

    def _sol_menuyu_kur(self):
        """Sol gezinme çubuğundaki başlık, alt sayfa butonları ve çıkış butonunu kurar."""
        baslik = tk.Label(
            self.sol_menu,
            text="YÖNETİCİ PANELİ",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 12, "bold"),
            pady=14,
        )
        baslik.pack(fill="x", padx=8)

        ttk.Separator(self.sol_menu, orient="horizontal").pack(fill="x", padx=8, pady=(0, 10))

        # Her menü butonu alt sayfa anahtarına bağlıdır
        menu_ogeleri = [
            ("Genel Özet", "ozet"),
            ("Oda Yönetimi", "odalar"),
            ("Rezervasyon Yönetimi", "rezervasyonlar"),
            ("Müşteri Listesi", "musteriler"),
            ("Günlük Doluluk", "doluluk"),
            ("Gelir ve İstatistik", "istatistik"),
        ]
        for etiket, sayfa_anahtari in menu_ogeleri:
            buton = ttk.Button(
                self.sol_menu,
                text=etiket,
                command=lambda ad=sayfa_anahtari: self.alt_sayfa_goster(ad),
            )
            buton.pack(fill="x", padx=8, pady=3)

        # Alt kısımda ayraç ve ana ekrana güvenli çıkış butonu
        cikis_buton = ttk.Button(
            self.sol_menu,
            text="Çıkış Yap (Ana Ekran)",
            command=self.app.admin_cikis_yap,
        )
        cikis_buton.pack(side="bottom", fill="x", padx=8, pady=(6, 12))

        ayrac_alt = ttk.Separator(self.sol_menu, orient="horizontal")
        ayrac_alt.pack(side="bottom", fill="x", padx=8, pady=6)

    def _alt_sayfalari_kur(self):
        """Alt yönetim sayfalarının tamamını bir kez oluşturup üst üste yerleştirir."""
        self.alt_sayfalar = {
            "ozet": OzetSayfasi(self.icerik, self.app),
            "odalar": OdaYonetimiSayfasi(self.icerik, self.app),
            "rezervasyonlar": RezervasyonYonetimiSayfasi(self.icerik, self.app),
            "musteriler": MusteriListesiSayfasi(self.icerik, self.app),
            "doluluk": DolulukSayfasi(self.icerik, self.app),
            "istatistik": IstatistikSayfasi(self.icerik, self.app),
        }
        for alt_sayfa in self.alt_sayfalar.values():
            alt_sayfa.grid(row=0, column=0, sticky="nsew")

    def alt_sayfa_goster(self, ad):
        """İstenen alt sayfayı öne çıkarır ve güncel verilerle yeniler."""
        self.aktif_alt_sayfa = ad
        alt_sayfa = self.alt_sayfalar[ad]
        alt_sayfa.tkraise()
        alt_sayfa.yenile()

    def yenile(self):
        """AdminPaneli ekrana geldiğinde aktif alt sayfayı yeniler."""
        self.alt_sayfa_goster(self.aktif_alt_sayfa or "ozet")
