"""Müşteri giriş ve kayıt ekranı: yan yana iki kart (Giriş Yap / Kayıt Ol)."""

import os
import tkinter as tk
from tkinter import messagebox

import config
from core.hatalar import OtelHatasi
from ui.giris_arkaplan import GirisArkaPlan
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
    t,
)

_MUSTERI_KAGIT_ZEMIN = "#F7F7F5"


class MusteriGiris(Sayfa):
    """Müşteri hesabı ekranı: solda Giriş Yap, sağda Kayıt Ol formu.

    Yönetici girişinden ayrı tutulur ve açık renkli butik müşteri temasını kullanır.
    Başarılı giriş/kayıttan sonra müşteri paneline dönülür.
    """

    def __init__(self, ebeveyn, app):
        """Arka plan animasyonunu ve giriş/kayıt kartlarını kurar."""
        super().__init__(ebeveyn, app, bg=_MUSTERI_KAGIT_ZEMIN)

        self._arkaplan = GirisArkaPlan(
            self,
            eskiz_yolu=os.path.join(config.GIRIS_GORSEL_KLASORU, "musteri_eskiz.png"),
            renkli_yolu=os.path.join(config.GIRIS_GORSEL_KLASORU, "musteri_renkli.png"),
            zemin_rengi=_MUSTERI_KAGIT_ZEMIN,
            vurgu_rengi=RENK["bronz"],
        )
        self.arkaplan = self._arkaplan
        self._arkaplan.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        tk.Misc.lower(self._arkaplan)

        dis = kart_cerceve(self, bg=RENK["beyaz"], padx=0, pady=0)
        dis.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Üstte ince 3px zümrüt vurgu şeridi
        tk.Frame(dis, bg=RENK["marka"], height=3).pack(fill=tk.X)

        ic = tk.Frame(dis, bg=RENK["beyaz"], padx=26, pady=18)
        ic.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            ic,
            text=t("musteri_portal"),
            bg=RENK["beyaz"],
            fg=RENK["bronz"],
            font=FONT_ETIKET,
        ).pack()

        tk.Label(
            ic,
            text=t("musteri_hesabi"),
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
        ).pack(pady=(3, 2))

        tk.Label(
            ic,
            text=t("musteri_hesap_alt"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_NORMAL,
        ).pack(pady=(0, 14))

        kartlar = tk.Frame(ic, bg=RENK["beyaz"])
        kartlar.pack()

        self.giris_kart = self._giris_kartini_kur(kartlar)
        self.kayit_kart = self._kayit_kartini_kur(kartlar)

        buton_olustur(
            ic,
            text=t("ana_sayfaya_don"),
            command=lambda: app.goster("musteri"),
            stil="hayalet",
            bg=RENK["beyaz"],
            padx=14,
            pady=6,
            font=FONT_KUCUK_KALIN,
        ).pack(pady=(12, 0))

        dis.lift()

    # ------------------------------------------------------------------
    # Form kurulumu
    # ------------------------------------------------------------------
    def _kart(self, ebeveyn, baslik, aciklama):
        kart = kart_cerceve(ebeveyn, bg=RENK["beyaz"], padx=24, pady=18)
        kart.pack(side=tk.LEFT, fill=tk.Y, padx=8)
        tk.Label(kart, text=baslik, bg=RENK["beyaz"], fg=RENK["metin"], font=FONT_BASLIK).pack(anchor="w")
        tk.Label(kart, text=aciklama, bg=RENK["beyaz"], fg=RENK["ikincil"], font=FONT_KUCUK).pack(
            anchor="w", pady=(2, 12)
        )
        return kart

    def _alan(self, kart, etiket, gizli=False, width=30):
        """Kart içine etiketli bir giriş kutusu ekler ve kutuyu döndürür."""
        tk.Label(
            kart,
            text=etiket,
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(fill=tk.X)
        entry = girdi_olustur(kart, show="*" if gizli else "", width=width, font=FONT_NORMAL)
        entry.pack(fill=tk.X, pady=(3, 7), ipady=5)
        return entry

    def _giris_kartini_kur(self, ebeveyn):
        """Telefon ve şifre alanlarından oluşan giriş kartını kurar."""
        kart = self._kart(ebeveyn, t("giris_yap"), t("hesap_giris_uyari"))
        self.giris_tel = self._alan(kart, t("telefon"))
        self.giris_sifre = self._alan(kart, t("admin_sifre"), gizli=True)
        self.giris_sifre.bind("<Return>", lambda _e: self.giris_yap())
        self.giris_tel.bind("<Return>", lambda _e: self.giris_sifre.focus_set())

        self.giris_durum = tk.Label(
            kart,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["dolu"],
            font=FONT_KUCUK,
            wraplength=260,
            justify=tk.LEFT,
        )
        self.giris_durum.pack(fill=tk.X, pady=(0, 10))

        buton_olustur(
            kart,
            text=t("giris_yap"),
            command=self.giris_yap,
            stil="birincil",
            pady=10,
            font=FONT_NORMAL,
        ).pack(fill=tk.X, side=tk.BOTTOM)
        return kart

    def _kayit_kartini_kur(self, ebeveyn):
        """Ad, soyad, telefon ve şifre alanlarından oluşan kayıt kartını kurar."""
        kart = self._kart(ebeveyn, t("kayit_ol"), t("musteri_hesap_alt"))
        satir = tk.Frame(kart, bg=RENK["beyaz"])
        satir.pack(fill=tk.X)
        sol = tk.Frame(satir, bg=RENK["beyaz"])
        sol.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        sag = tk.Frame(satir, bg=RENK["beyaz"])
        sag.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))

        self.kayit_ad = self._alan(sol, t("ad"), width=14)
        self.kayit_soyad = self._alan(sag, t("soyad"), width=14)
        self.kayit_tel = self._alan(kart, t("telefon"))
        self.kayit_sifre = self._alan(kart, t("admin_sifre"), gizli=True)
        self.kayit_sifre2 = self._alan(kart, t("sifre_tekrar"), gizli=True)
        self.kayit_sifre2.bind("<Return>", lambda _e: self.kayit_ol())

        self.kayit_durum = tk.Label(
            kart,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["dolu"],
            font=FONT_KUCUK,
            wraplength=260,
            justify=tk.LEFT,
        )
        self.kayit_durum.pack(fill=tk.X, pady=(0, 10))

        buton_olustur(
            kart,
            text=t("hesap_olustur"),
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
        """Giriş kartını vurgular ve telefon alanına odaklanır."""
        self.giris_kart.configure(highlightbackground=RENK["marka"], highlightthickness=2)
        self.kayit_kart.configure(highlightbackground=RENK["kenarlik"], highlightthickness=1)
        self.giris_tel.focus_set()

    def kayit_odakla(self):
        """Kayıt kartını vurgular ve ad alanına odaklanır."""
        self.kayit_kart.configure(highlightbackground=RENK["marka"], highlightthickness=2)
        self.giris_kart.configure(highlightbackground=RENK["kenarlik"], highlightthickness=1)
        self.kayit_ad.focus_set()

    # ------------------------------------------------------------------
    # İşlemler
    # ------------------------------------------------------------------
    def giris_yap(self):
        """HesapServisi ile giriş yapar; başarılıysa müşteri vitrinine döner."""
        try:
            kullanici = self.app.hesap.giris_yap(self.giris_tel.get(), self.giris_sifre.get())
        except OtelHatasi as e:
            self.giris_durum.config(text=str(e))
            self.giris_sifre.delete(0, tk.END)
            return
        self._basarili(f"Hoş geldiniz, {kullanici.ad}!")

    def kayit_ol(self):
        """Yeni hesap açar ve kullanıcıyı otomatik olarak giriş yapmış sayar."""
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
        """Tüm form alanlarını ve hata mesajlarını temizler."""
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
        """Sayfa her açıldığında mesajları temizler ve animasyonu yeniden başlatır."""
        self.giris_durum.config(text="")
        self.kayit_durum.config(text="")
        self.giris_odakla()
        self._arkaplan.baslat()

    def gizlendi(self):
        self._arkaplan.durdur()
