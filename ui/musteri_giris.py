import tkinter as tk
from tkinter import messagebox

from core.hatalar import OtelHatasi
from ui.ortak import RENK, Sayfa

KART_BG = RENK["beyaz"]
ETIKET_RENK = RENK["ikincil"]


class MusteriGiris(Sayfa):
    """Müşteri hesabı ekranı: solda Giriş Yap, sağda Kayıt Ol formu.

    Yönetici girişinden ayrı tutulur ve açık renkli müşteri temasını kullanır.
    Başarılı giriş/kayıttan sonra müşteri paneline dönülür.
    """

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])

        dis = tk.Frame(self, bg=RENK["acik_bg"])
        dis.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        tk.Label(
            dis,
            text="Müşteri Hesabı",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=("Segoe UI", 18, "bold"),
        ).pack()
        tk.Label(
            dis,
            text="Rezervasyon yapmak ve rezervasyonlarınızı görmek için giriş yapın ya da yeni hesap açın.",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=("Segoe UI", 10),
        ).pack(pady=(2, 18))

        kartlar = tk.Frame(dis, bg=RENK["acik_bg"])
        kartlar.pack()

        self._giris_kartini_kur(kartlar)
        self._kayit_kartini_kur(kartlar)

        tk.Button(
            dis,
            text="← Siteye Dön",
            command=lambda: app.goster("musteri"),
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            activebackground=RENK["kenarlik"],
            relief=tk.FLAT,
            padx=12,
            pady=6,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(pady=(16, 0))

    # ------------------------------------------------------------------
    # Form kurulumu
    # ------------------------------------------------------------------
    def _kart(self, ebeveyn, baslik, aciklama):
        kart = tk.Frame(
            ebeveyn,
            bg=KART_BG,
            padx=28,
            pady=24,
            highlightbackground=RENK["kenarlik"],
            highlightthickness=1,
        )
        kart.pack(side=tk.LEFT, fill=tk.Y, padx=10)
        tk.Label(kart, text=baslik, bg=KART_BG, fg=RENK["metin"], font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(kart, text=aciklama, bg=KART_BG, fg=ETIKET_RENK, font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 14))
        return kart

    def _alan(self, kart, etiket, gizli=False):
        tk.Label(kart, text=etiket, bg=KART_BG, fg=ETIKET_RENK, font=("Segoe UI", 8, "bold"), anchor="w").pack(fill=tk.X)
        entry = tk.Entry(kart, font=("Segoe UI", 10), width=30, relief=tk.SOLID, bd=1, show="*" if gizli else "")
        entry.pack(fill=tk.X, pady=(3, 10), ipady=4)
        return entry

    def _buton(self, kart, metin, komut, bg, fg):
        tk.Button(
            kart,
            text=metin,
            command=komut,
            bg=bg,
            fg=fg,
            activebackground=bg,
            activeforeground=fg,
            relief=tk.FLAT,
            pady=9,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        ).pack(fill=tk.X, side=tk.BOTTOM)

    def _giris_kartini_kur(self, ebeveyn):
        kart = self._kart(ebeveyn, "Giriş Yap", "Hesabınız varsa telefon ve şifrenizle girin.")
        self.giris_tel = self._alan(kart, "Telefon (05xx...)")
        self.giris_sifre = self._alan(kart, "Şifre", gizli=True)
        self.giris_sifre.bind("<Return>", lambda _e: self.giris_yap())
        self.giris_tel.bind("<Return>", lambda _e: self.giris_sifre.focus_set())

        self.giris_durum = tk.Label(kart, text="", bg=KART_BG, fg="#B91C1C", font=("Segoe UI", 9), wraplength=260, justify=tk.LEFT)
        self.giris_durum.pack(fill=tk.X, pady=(0, 8))
        self._buton(kart, "Giriş Yap", self.giris_yap, RENK["panel_bg"], "white")

    def _kayit_kartini_kur(self, ebeveyn):
        kart = self._kart(ebeveyn, "Kayıt Ol", "Yeni misafirseniz hesabınızı oluşturun.")
        satir = tk.Frame(kart, bg=KART_BG)
        satir.pack(fill=tk.X)
        sol = tk.Frame(satir, bg=KART_BG)
        sol.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        sag = tk.Frame(satir, bg=KART_BG)
        sag.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))
        self.kayit_ad = self._alan(sol, "Ad")
        self.kayit_ad.config(width=14)
        self.kayit_soyad = self._alan(sag, "Soyad")
        self.kayit_soyad.config(width=14)
        self.kayit_tel = self._alan(kart, "Telefon (05xx...)")
        self.kayit_sifre = self._alan(kart, "Şifre (en az 6 karakter)", gizli=True)
        self.kayit_sifre2 = self._alan(kart, "Şifre (tekrar)", gizli=True)
        self.kayit_sifre2.bind("<Return>", lambda _e: self.kayit_ol())

        self.kayit_durum = tk.Label(kart, text="", bg=KART_BG, fg="#B91C1C", font=("Segoe UI", 9), wraplength=260, justify=tk.LEFT)
        self.kayit_durum.pack(fill=tk.X, pady=(0, 8))
        self._buton(kart, "Hesap Oluştur", self.kayit_ol, RENK["altin"], "#0F172A")

    # ------------------------------------------------------------------
    # İşlemler
    # ------------------------------------------------------------------
    def giris_yap(self):
        try:
            kullanici = self.app.hesap.giris_yap(self.giris_tel.get(), self.giris_sifre.get())
        except OtelHatasi as e:
            self.giris_durum.config(text=str(e))
            self.giris_sifre.delete(0, tk.END)
            return
        self._basarili(f"Hoş geldiniz, {kullanici.ad}!")

    def kayit_ol(self):
        try:
            kullanici = self.app.hesap.kayit_ol(
                self.kayit_ad.get(),
                self.kayit_soyad.get(),
                self.kayit_tel.get(),
                self.kayit_sifre.get(),
                self.kayit_sifre2.get(),
            )
        except OtelHatasi as e:
            self.kayit_durum.config(text=str(e))
            return
        self._basarili(f"Hesabınız oluşturuldu. Hoş geldiniz, {kullanici.ad}!")

    def _basarili(self, mesaj):
        self.temizle()
        messagebox.showinfo("Müşteri Hesabı", mesaj)
        self.app.musteri_oturumu_degisti()
        self.app.goster("musteri")

    def temizle(self):
        for entry in (self.giris_tel, self.giris_sifre, self.kayit_ad, self.kayit_soyad,
                      self.kayit_tel, self.kayit_sifre, self.kayit_sifre2):
            entry.delete(0, tk.END)
        self.giris_durum.config(text="")
        self.kayit_durum.config(text="")

    def yenile(self):
        self.giris_durum.config(text="")
        self.kayit_durum.config(text="")
        self.giris_tel.focus_set()
