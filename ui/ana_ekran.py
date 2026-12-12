import tkinter as tk

from ui.ortak import RENK, Sayfa


class AnaEkran(Sayfa):
    """Müşteri 3D Rezervasyon Ekranı ve Yönetici Girişi arasında seçim sunan karşılama ekranı."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["koyu_bg"])

        merkez = tk.Frame(self, bg=RENK["panel_bg"], padx=42, pady=36, highlightbackground=RENK["altin"], highlightthickness=2)
        merkez.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        tk.Label(
            merkez,
            text="GRAND HORIZON HOTEL",
            bg=RENK["panel_bg"],
            fg=RENK["altin_parlak"],
            font=("Segoe UI", 20, "bold"),
        ).pack(pady=(0, 6))

        tk.Label(
            merkez,
            text="3D İnteraktif Otel Rezervasyon ve Yönetim Sistemi",
            bg=RENK["panel_bg"],
            fg="#CBD5E1",
            font=("Segoe UI", 10),
        ).pack(pady=(0, 24))

        tk.Button(
            merkez,
            text="🏨 Müşteri Rezervasyon Ekranı (3D)",
            command=lambda: app.goster("musteri"),
            bg=RENK["altin"],
            fg="#0F172A",
            relief=tk.FLAT,
            padx=24,
            pady=12,
            width=32,
            font=("Segoe UI", 11, "bold"),
            cursor="hand2",
        ).pack(pady=6)

        tk.Button(
            merkez,
            text="🔐 Yönetici Paneli Girişi",
            command=lambda: app.goster("admin"),
            bg=RENK["kart_koyu"],
            fg="#F8FAFC",
            relief=tk.FLAT,
            padx=24,
            pady=12,
            width=32,
            font=("Segoe UI", 11, "bold"),
            cursor="hand2",
        ).pack(pady=6)
