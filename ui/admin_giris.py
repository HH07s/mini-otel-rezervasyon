import tkinter as tk
from tkinter import messagebox

from core.hatalar import OtelHatasi
from ui.ortak import RENK, Sayfa


class AdminGiris(Sayfa):
    """Yönetici kimlik doğrulama ekranı (YetkiServisi üzerinden SHA-256 + 30 sn kilit)."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["koyu_bg"])

        kart = tk.Frame(
            self,
            bg=RENK["panel_bg"],
            padx=36,
            pady=32,
            highlightbackground=RENK["altin"],
            highlightthickness=2,
        )
        kart.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        tk.Label(
            kart,
            text="🔐 Yönetici Girişi",
            bg=RENK["panel_bg"],
            fg=RENK["altin_parlak"],
            font=("Segoe UI", 16, "bold"),
        ).pack(pady=(0, 4))

        tk.Label(
            kart,
            text="Yönetim paneline erişmek için yetkili bilgilerinizi girin.",
            bg=RENK["panel_bg"],
            fg="#CBD5E1",
            font=("Segoe UI", 9),
        ).pack(pady=(0, 18))

        form = tk.Frame(kart, bg=RENK["panel_bg"])
        form.pack(fill=tk.X)

        tk.Label(form, text="Kullanıcı Adı", bg=RENK["panel_bg"], fg="#E2E8F0", font=("Segoe UI", 9, "bold"), anchor="w").pack(
            fill=tk.X
        )
        self.kullanici_entry = tk.Entry(form, font=("Segoe UI", 10), width=32, relief=tk.SOLID, bd=1)
        self.kullanici_entry.pack(fill=tk.X, pady=(4, 12), ipady=5)

        tk.Label(form, text="Şifre", bg=RENK["panel_bg"], fg="#E2E8F0", font=("Segoe UI", 9, "bold"), anchor="w").pack(
            fill=tk.X
        )
        self.sifre_entry = tk.Entry(form, font=("Segoe UI", 10), width=32, show="*", relief=tk.SOLID, bd=1)
        self.sifre_entry.pack(fill=tk.X, pady=(4, 10), ipady=5)
        self.sifre_entry.bind("<Return>", lambda _e: self.giris_yap())

        self.durum_lbl = tk.Label(
            kart,
            text="",
            bg=RENK["panel_bg"],
            fg="#FCA5A5",
            font=("Segoe UI", 9, "bold"),
            wraplength=280,
            justify=tk.CENTER,
        )
        self.durum_lbl.pack(pady=(4, 10))

        tk.Button(
            kart,
            text="Giriş Yap",
            command=self.giris_yap,
            bg=RENK["altin"],
            fg="#0F172A",
            activebackground=RENK["altin_parlak"],
            relief=tk.FLAT,
            pady=9,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        ).pack(fill=tk.X, pady=(0, 8))

        tk.Button(
            kart,
            text="← Müşteri 3D Ekranına Dön",
            command=lambda: app.goster("musteri"),
            bg=RENK["kart_koyu"],
            fg="#E2E8F0",
            relief=tk.FLAT,
            pady=7,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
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
