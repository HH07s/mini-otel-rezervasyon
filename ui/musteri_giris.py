import tkinter as tk
from tkinter import messagebox

from core.hatalar import OtelHatasi
from ui.ortak import (
    FONT_BASLIK,
    FONT_ETIKET,
    FONT_KUCUK,
    FONT_KUCUK_KALIN,
    FONT_NORMAL,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    buton_olustur,
    girdi_olustur,
    kart_cerceve,
)

KART_BG = RENK["beyaz"]
ETIKET_RENK = RENK["ikincil"]


class MusteriGiris(Sayfa):
    """Müşteri hesabı ekranı: solda Giriş Yap, sağda Kayıt Ol formu.

    Yönetici girişinden ayrı tutulur ve açık renkli butik müşteri temasını kullanır.
    Başarılı giriş/kayıttan sonra müşteri paneline dönülür.
    """

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])

        dis = tk.Frame(self, bg=RENK["acik_bg"])
        dis.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        tk.Label(
            dis,
            text="✦  MİSAFİR PORTALI",
            bg=RENK["acik_bg"],
            fg=RENK["bronz"],
            font=FONT_ETIKET,
        ).pack()

        tk.Label(
            dis,
            text="Müşteri Hesabı",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
        ).pack(pady=(4, 2))

        tk.Label(
            dis,
            text="Rezervasyon yapmak ve rezervasyonlarınızı yönetmek için giriş yapın veya yeni hesap oluşturun.",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_NORMAL,
        ).pack(pady=(0, 20))

        kartlar = tk.Frame(dis, bg=RENK["acik_bg"])
        kartlar.pack()

        self.giris_kart = self._giris_kartini_kur(kartlar)
        self.kayit_kart = self._kayit_kartini_kur(kartlar)

        buton_olustur(
            dis,
            text="← Ana Sayfaya Dön",
            command=lambda: app.goster("musteri"),
            stil="hayalet",
            bg=RENK["acik_bg"],
            padx=14,
            pady=7,
            font=FONT_KUCUK_KALIN,
        ).pack(pady=(18, 0))

    # ------------------------------------------------------------------
    # Form kurulumu
    # ------------------------------------------------------------------
    def _kart(self, ebeveyn, baslik, aciklama):
        kart = kart_cerceve(ebeveyn, bg=KART_BG, padx=30, pady=26)
        kart.pack(side=tk.LEFT, fill=tk.Y, padx=12)
        tk.Label(kart, text=baslik, bg=KART_BG, fg=RENK["metin"], font=FONT_BASLIK).pack(anchor="w")
        tk.Label(kart, text=aciklama, bg=KART_BG, fg=ETIKET_RENK, font=FONT_KUCUK).pack(
            anchor="w", pady=(3, 16)
        )
        return kart

    def _alan(self, kart, etiket, gizli=False, width=30):
        tk.Label(
            kart,
            text=etiket,
            bg=KART_BG,
            fg=ETIKET_RENK,
            font=FONT_ETIKET,
            anchor="w",
        ).pack(fill=tk.X)
        entry = girdi_olustur(kart, show="*" if gizli else "", width=width, font=FONT_NORMAL)
        entry.pack(fill=tk.X, pady=(4, 12), ipady=6)
        return entry

    def _giris_kartini_kur(self, ebeveyn):
        kart = self._kart(ebeveyn, "Giriş Yap", "Hesabınız varsa telefon ve şifrenizle girin.")
        self.giris_tel = self._alan(kart, "Telefon (05xx...)")
        self.giris_sifre = self._alan(kart, "Şifre", gizli=True)
        self.giris_sifre.bind("<Return>", lambda _e: self.giris_yap())
        self.giris_tel.bind("<Return>", lambda _e: self.giris_sifre.focus_set())

        self.giris_durum = tk.Label(
            kart,
            text="",
            bg=KART_BG,
            fg=RENK["dolu"],
            font=FONT_KUCUK,
            wraplength=260,
            justify=tk.LEFT,
        )
        self.giris_durum.pack(fill=tk.X, pady=(0, 10))

        buton_olustur(
            kart,
            text="Giriş Yap",
            command=self.giris_yap,
            stil="birincil",
            pady=10,
            font=FONT_NORMAL,
        ).pack(fill=tk.X, side=tk.BOTTOM)
        return kart

    def _kayit_kartini_kur(self, ebeveyn):
        kart = self._kart(ebeveyn, "Kayıt Ol", "Yeni misafirseniz hesabınızı oluşturun.")
        satir = tk.Frame(kart, bg=KART_BG)
        satir.pack(fill=tk.X)
        sol = tk.Frame(satir, bg=KART_BG)
        sol.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        sag = tk.Frame(satir, bg=KART_BG)
        sag.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))

        self.kayit_ad = self._alan(sol, "Ad", width=14)
        self.kayit_soyad = self._alan(sag, "Soyad", width=14)
        self.kayit_tel = self._alan(kart, "Telefon (05xx...)")
        self.kayit_sifre = self._alan(kart, "Şifre (en az 6 karakter)", gizli=True)
        self.kayit_sifre2 = self._alan(kart, "Şifre (tekrar)", gizli=True)
        self.kayit_sifre2.bind("<Return>", lambda _e: self.kayit_ol())

        self.kayit_durum = tk.Label(
            kart,
            text="",
            bg=KART_BG,
            fg=RENK["dolu"],
            font=FONT_KUCUK,
            wraplength=260,
            justify=tk.LEFT,
        )
        self.kayit_durum.pack(fill=tk.X, pady=(0, 10))

        buton_olustur(
            kart,
            text="Hesap Oluştur",
            command=self.kayit_ol,
            stil="koyu",
            pady=10,
            font=FONT_NORMAL,
        ).pack(fill=tk.X, side=tk.BOTTOM)
        return kart

    # ------------------------------------------------------------------
    # Odak ve Kart Vurgusu
    # ------------------------------------------------------------------
    def giris_odakla(self):
        self.giris_kart.configure(highlightbackground=RENK["marka"], highlightthickness=2)
        self.kayit_kart.configure(highlightbackground=RENK["kenarlik"], highlightthickness=1)
        self.giris_tel.focus_set()

    def kayit_odakla(self):
        self.kayit_kart.configure(highlightbackground=RENK["marka"], highlightthickness=2)
        self.giris_kart.configure(highlightbackground=RENK["kenarlik"], highlightthickness=1)
        self.kayit_ad.focus_set()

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
        for entry in (
            self.giris_tel,
            self.giris_sifre,
            self.kayit_ad,
            self.kayit_soyad,
            self.kayit_tel,
            self.kayit_sifre,
            self.kayit_sifre2,
        ):
            entry.delete(0, tk.END)
        self.giris_durum.config(text="")
        self.kayit_durum.config(text="")

    def yenile(self):
        self.giris_durum.config(text="")
        self.kayit_durum.config(text="")
        self.giris_odakla()
