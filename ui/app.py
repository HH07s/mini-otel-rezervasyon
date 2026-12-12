# Ana uygulama penceresi ve sayfa yöneticisi (Proje Planı Bölüm 6.2).
# Tüm ekranları tek bir konteyner içinde barındırır ve ekran geçişlerini yönetir.

import tkinter as tk
from tkinter import messagebox

from ui.admin.admin_paneli import AdminPaneli
from ui.admin_giris import AdminGiris
from ui.ana_ekran import AnaEkran
from ui.musteri_paneli import MusteriPaneli
from ui.ortak import ARKA_PLAN, stil_ayarla


class App(tk.Tk):
    """Uygulamanın ana Tkinter penceresi ve merkezi sayfa yöneticisi."""

    def __init__(self, otel, istatistik, yetki):
        super().__init__()
        self.title("Mini Otel Rezervasyon Sistemi")
        self.geometry("1080x680")
        self.minsize(920, 580)
        self.configure(bg=ARKA_PLAN)

        # Ortak ttk stil ayarlarını pencere açılışında bir kez uyguluyoruz
        stil_ayarla(self)

        # Tüm ekranların paylaşacağı tekil (singleton) servis referansları
        self.otel = otel
        self.istatistik = istatistik
        self.yetki = yetki

        # Yönetici paneline yetkisiz erişimi engellemek için oturum bayrağı
        self.admin_girisli = False

        # Tüm sayfaların üst üste yerleştirileceği ana beyaz konteyner
        self.konteyner = tk.Frame(self, bg=ARKA_PLAN)
        self.konteyner.pack(fill="both", expand=True)
        self.konteyner.grid_rowconfigure(0, weight=1)
        self.konteyner.grid_columnconfigure(0, weight=1)

        # Ana ekran akışındaki 4 temel sayfa oluşturulup aynı hücreye yerleştirilir
        self.sayfalar = {
            "ana": AnaEkran(self.konteyner, self),
            "musteri": MusteriPaneli(self.konteyner, self),
            "admin_giris": AdminGiris(self.konteyner, self),
            "admin": AdminPaneli(self.konteyner, self),
        }
        for sayfa in self.sayfalar.values():
            sayfa.grid(row=0, column=0, sticky="nsew")

        # Uygulama ilk açıldığında karşılama ekranını gösteriyoruz
        self.goster("ana")

    def goster(self, sayfa_adi):
        """İstenen sayfayı öne getirir ve canlı verilerle yeniler."""
        # Yetki kontrolü: Yönetici girişi yapılmadan admin ekranı açılamaz
        if sayfa_adi == "admin" and not self.admin_girisli:
            messagebox.showwarning(
                "Yetkisiz Erişim",
                "Yönetici paneline erişmek için önce giriş yapmalısınız.",
            )
            sayfa_adi = "admin_giris"

        sayfa = self.sayfalar[sayfa_adi]
        sayfa.tkraise()
        sayfa.yenile()

    def admin_oturumu_ac(self):
        """Başarılı yönetici girişinden sonra oturum bayrağını açıp panele geçer."""
        self.admin_girisli = True
        self.goster("admin")

    def admin_cikis_yap(self):
        """Yönetici oturumunu kapatır ve ana karşılama ekranına döner."""
        self.admin_girisli = False
        self.goster("ana")
