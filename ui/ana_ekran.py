# Uygulamanın açılış (karşılama) ekranı.
# Kullanıcıyı Müşteri Paneli veya Yönetici (Admin) Girişi ekranına yönlendirir.

import tkinter as tk

from ui.ortak import ARKA_PLAN, Sayfa


class AnaEkran(Sayfa):
    """Müşteri ve yönetici ekranlarına geçiş sağlayan ana karşılama sayfası."""

    def __init__(self, ebeveyn, app):
        """Ana ekran bileşenlerini beyaz zemin üzerine ortalayarak oluşturur."""
        super().__init__(ebeveyn, app)

        # İçeriği pencere boyutuna göre dikey ve yatay olarak ortalayan çerçeve
        merkez_cerceve = tk.Frame(self, bg=ARKA_PLAN, padx=40, pady=40)
        merkez_cerceve.pack(expand=True)

        baslik = tk.Label(
            merkez_cerceve,
            text="Mini Otel Rezervasyon Sistemi",
            font=("Sans", 18, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
        )
        baslik.pack(pady=(0, 10))

        alt_baslik = tk.Label(
            merkez_cerceve,
            text="İşlem yapmak istediğiniz kullanıcı panelini seçiniz.",
            font=("Sans", 11),
            bg=ARKA_PLAN,
            fg="#333333",
        )
        alt_baslik.pack(pady=(0, 28))

        # İki ana rol için büyük ve okunaklı yönlendirme butonları
        buton_cerceve = tk.Frame(merkez_cerceve, bg=ARKA_PLAN)
        buton_cerceve.pack(pady=(0, 28))

        musteri_buton = tk.Button(
            buton_cerceve,
            text="Müşteri Paneli",
            font=("Sans", 12, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
            width=26,
            pady=10,
            cursor="hand2",
            command=lambda: self.app.goster("musteri"),
        )
        musteri_buton.pack(pady=8)

        admin_buton = tk.Button(
            buton_cerceve,
            text="Yönetici (Admin) Girişi",
            font=("Sans", 12, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
            width=26,
            pady=10,
            cursor="hand2",
            command=lambda: self.app.goster("admin_giris"),
        )
        admin_buton.pack(pady=8)

        # Sistemdeki güncel oda sayısını gösteren canlı alt bilgi etiketi
        self.bilgi_etiketi = tk.Label(
            merkez_cerceve,
            text="",
            font=("Sans", 10),
            bg=ARKA_PLAN,
            fg="#444444",
        )
        self.bilgi_etiketi.pack(pady=(8, 0))

    def yenile(self):
        """Ana sayfa açıldığında sistemdeki güncel oda sayısını günceller."""
        oda_sayisi = len(self.app.otel.odalar)
        self.bilgi_etiketi.config(
            text=f"Sistemde kayıtlı toplam {oda_sayisi} oda bulunmaktadır."
        )
