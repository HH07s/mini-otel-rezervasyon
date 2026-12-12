# Yönetici giriş ekranı (Proje Planı Bölüm 6.1).
# Kullanıcı adı ve şifre doğrulamasını YetkiServisi üzerinden yapar;
# hatalı deneme ve kilitlenme durumlarını kullanıcıya gösterir.

import tkinter as tk
from tkinter import messagebox

from core.hatalar import OtelHatasi
from ui.ortak import ARKA_PLAN, Sayfa, form_alani


class AdminGiris(Sayfa):
    """Yönetici paneline erişim için kimlik doğrulama sayfası."""

    def __init__(self, ebeveyn, app):
        """Üst geri dönüş çubuğunu ve ortalanmış giriş formunu oluşturur."""
        super().__init__(ebeveyn, app)

        # Üst bölümde ana sayfaya dönüş butonu
        ust_bar = tk.Frame(self, bg=ARKA_PLAN)
        ust_bar.pack(side="top", fill="x", padx=20, pady=15)

        geri_buton = tk.Button(
            ust_bar,
            text="← Ana Sayfaya Dön",
            font=("Sans", 10),
            bg=ARKA_PLAN,
            fg="#000000",
            padx=10,
            pady=4,
            cursor="hand2",
            command=lambda: self.app.goster("ana"),
        )
        geri_buton.pack(side="left")

        # Giriş kutusunu beyaz alanda ortalayan çerçeve
        merkez_cerceve = tk.Frame(self, bg=ARKA_PLAN)
        merkez_cerceve.pack(expand=True)

        giris_kutusu = tk.LabelFrame(
            merkez_cerceve,
            text="Yönetici Girişi",
            font=("Sans", 12, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
            padx=24,
            pady=20,
        )
        giris_kutusu.pack()

        form_cerceve = tk.Frame(giris_kutusu, bg=ARKA_PLAN)
        form_cerceve.pack(fill="x")
        form_cerceve.grid_columnconfigure(1, weight=1)

        self.kullanici_girdi = form_alani(form_cerceve, "Kullanıcı Adı:", 0)
        self.sifre_girdi = form_alani(form_cerceve, "Şifre:", 1, gizli=True)

        # Kullanıcı kolaylığı için Enter tuşu ile doğrudan giriş yapılır
        self.kullanici_girdi.bind("<Return>", lambda _olay: self._giris_yap())
        self.sifre_girdi.bind("<Return>", lambda _olay: self._giris_yap())

        # Hata ve kilitlenme süresini gösteren beyaz zeminli durum etiketi
        self.durum_etiketi = tk.Label(
            giris_kutusu,
            text="",
            font=("Sans", 9),
            bg=ARKA_PLAN,
            fg="#B00020",
            wraplength=320,
            justify="center",
        )
        self.durum_etiketi.pack(pady=(10, 12))

        giris_buton = tk.Button(
            giris_kutusu,
            text="Giriş Yap",
            font=("Sans", 10, "bold"),
            bg=ARKA_PLAN,
            fg="#000000",
            width=18,
            pady=6,
            cursor="hand2",
            command=self._giris_yap,
        )
        giris_buton.pack()

    def _giris_yap(self):
        """Formdaki bilgileri YetkiServisi ile doğrular ve başarılıysa admin panelini açar."""
        try:
            self.app.yetki.giris_yap(
                self.kullanici_girdi.get(),
                self.sifre_girdi.get(),
            )
        except OtelHatasi as e:
            self.durum_etiketi.config(text=str(e))
            messagebox.showerror("Giriş Hatası", str(e))
            return

        # Başarılı girişte şifre alanı ve durum mesajı temizlenip yönetici oturumu açılır
        self.sifre_girdi.delete(0, "end")
        self.durum_etiketi.config(text="")
        self.app.admin_oturumu_ac()

    def yenile(self):
        """Sayfaya her gelişte şifre alanını temizler ve kilit durumunu günceller."""
        self.sifre_girdi.delete(0, "end")

        if self.app.yetki.kilitli_mi():
            kalan = self.app.yetki.kalan_kilit_suresi()
            self.durum_etiketi.config(
                text=f"Çok fazla hatalı giriş denemesi. Lütfen {kalan} saniye sonra tekrar deneyin."
            )
        else:
            self.durum_etiketi.config(text="")

        self.kullanici_girdi.focus_set()
