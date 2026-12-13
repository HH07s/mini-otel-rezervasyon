import tkinter as tk

from ui.ortak import (
    FONT_ALT_BASLIK,
    FONT_ETIKET,
    FONT_KALIN,
    FONT_NORMAL,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    buton_olustur,
    kart_cerceve,
)


class AnaEkran(Sayfa):
    """Müşteri Rezervasyon Portalı ve Yönetici Girişi arasında seçim sunan karşılama ekranı."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])

        merkez = kart_cerceve(self, bg=RENK["beyaz"], padx=0, pady=0)
        merkez.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Üstte ince 3px zümrüt vurgu şeridi
        tk.Frame(merkez, bg=RENK["marka"], height=3).pack(fill=tk.X)

        ic = tk.Frame(merkez, bg=RENK["beyaz"], padx=44, pady=36)
        ic.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            ic,
            text="✦  GRAND HORIZON RESORT & SPA",
            bg=RENK["beyaz"],
            fg=RENK["bronz"],
            font=FONT_ETIKET,
        ).pack(pady=(0, 6))

        tk.Label(
            ic,
            text="GRAND HORIZON",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
        ).pack(pady=(0, 6))

        tk.Label(
            ic,
            text="Online Otel Rezervasyon ve Yönetim Sistemi",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_NORMAL,
        ).pack(pady=(0, 26))

        buton_olustur(
            ic,
            text="Müşteri Rezervasyon Portalı",
            command=lambda: app.goster("musteri"),
            stil="birincil",
            padx=24,
            pady=12,
            width=30,
            font=FONT_ALT_BASLIK,
        ).pack(pady=6)

        buton_olustur(
            ic,
            text="Yönetici Paneli Girişi",
            command=lambda: app.goster("admin"),
            stil="ikincil",
            padx=24,
            pady=11,
            width=30,
            font=FONT_KALIN,
        ).pack(pady=6)
