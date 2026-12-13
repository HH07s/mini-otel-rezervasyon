import tkinter as tk
from tkinter import messagebox

from core.hatalar import OtelHatasi
from ui.ortak import (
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


class AdminGiris(Sayfa):
    """Yönetici kimlik doğrulama ekranı (YetkiServisi üzerinden SHA-256 + 30 sn kilit)."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])

        kart = kart_cerceve(self, bg=RENK["beyaz"], padx=0, pady=0)
        kart.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Üstte ince 3px zümrüt vurgu şeridi
        tk.Frame(kart, bg=RENK["marka"], height=3).pack(fill=tk.X)

        ic = tk.Frame(kart, bg=RENK["beyaz"], padx=38, pady=32)
        ic.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            ic,
            text="✦  GRAND HORIZON YÖNETİM",
            bg=RENK["beyaz"],
            fg=RENK["bronz"],
            font=FONT_ETIKET,
        ).pack()

        tk.Label(
            ic,
            text="Yönetici Girişi",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
        ).pack(pady=(6, 4))

        tk.Label(
            ic,
            text="Yönetim paneline erişmek için yetkili bilgilerinizi girin.",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
        ).pack(pady=(0, 20))

        form = tk.Frame(ic, bg=RENK["beyaz"])
        form.pack(fill=tk.X)

        tk.Label(
            form,
            text="Kullanıcı Adı",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(fill=tk.X)
        self.kullanici_entry = girdi_olustur(form, width=32, font=FONT_NORMAL)
        self.kullanici_entry.pack(fill=tk.X, pady=(4, 14), ipady=6)

        tk.Label(
            form,
            text="Şifre",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(fill=tk.X)
        self.sifre_entry = girdi_olustur(form, show="*", width=32, font=FONT_NORMAL)
        self.sifre_entry.pack(fill=tk.X, pady=(4, 10), ipady=6)

        self.kullanici_entry.bind("<Return>", lambda _e: self.sifre_entry.focus_set())
        self.sifre_entry.bind("<Return>", lambda _e: self.giris_yap())

        self.durum_lbl = tk.Label(
            ic,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["dolu"],
            font=FONT_KUCUK_KALIN,
            wraplength=280,
            justify=tk.CENTER,
        )
        self.durum_lbl.pack(pady=(4, 12))

        buton_olustur(
            ic,
            text="Giriş Yap",
            command=self.giris_yap,
            stil="birincil",
            pady=10,
            font=FONT_NORMAL,
        ).pack(fill=tk.X, pady=(0, 8))

        buton_olustur(
            ic,
            text="← Ana Sayfaya Dön",
            command=lambda: app.goster("musteri"),
            stil="ikincil",
            pady=8,
            font=FONT_KUCUK_KALIN,
        ).pack(fill=tk.X)

    def giris_yap(self):
        kullanici = self.kullanici_entry.get()
        sifre = self.sifre_entry.get()
        try:
            self.app.yetki.giris_yap(kullanici, sifre)
        except OtelHatasi as e:
            self.durum_lbl.config(text=str(e))
            messagebox.showerror("Giriş Başarısız", str(e))
            return

        self.durum_lbl.config(text="")
        self.sifre_entry.delete(0, tk.END)
        self.app.admin_girisli = True
        self.app.goster("admin")

    def yenile(self):
        self.durum_lbl.config(text="")
        self.sifre_entry.delete(0, tk.END)
        self.kullanici_entry.focus_set()
