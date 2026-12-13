import tkinter as tk

from ui.admin.doluluk_sayfasi import DolulukSayfasi
from ui.admin.istatistik_sayfasi import IstatistikSayfasi
from ui.admin.musteri_listesi import MusteriListesiSayfasi
from ui.admin.oda_yonetimi import OdaYonetimiSayfasi
from ui.admin.ozet_sayfasi import OzetSayfasi
from ui.admin.rezervasyon_yonetimi import RezervasyonYonetimiSayfasi
from ui.ortak import (
    FONT_BASLIK,
    FONT_ETIKET,
    FONT_KALIN,
    FONT_KUCUK_KALIN,
    FONT_NORMAL,
    RENK,
    Sayfa,
    buton_olustur,
    hover_bagla,
)


class AdminPaneli(Sayfa):
    """Sol minimalist yan menü ve 6 yönetim sayfasından oluşan Admin Paneli."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self.aktif_sayfa = "ozet"
        self.menu_butonlari = {}
        self.menu_seritleri = {}
        self.sayfalar = {}
        self._build_ui()

    def _build_ui(self):
        # Sol yan menü
        sol_menu = tk.Frame(self, width=236, bg=RENK["beyaz"], padx=14, pady=20)
        sol_menu.pack(side=tk.LEFT, fill=tk.Y)
        sol_menu.pack_propagate(False)

        tk.Frame(self, width=1, bg=RENK["kenarlik"]).pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(
            sol_menu,
            text="GRAND HORIZON",
            bg=RENK["beyaz"],
            fg=RENK["bronz"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(fill=tk.X)

        tk.Label(
            sol_menu,
            text="Yönetim Paneli",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_BASLIK,
            anchor="w",
        ).pack(fill=tk.X, pady=(2, 0))

        tk.Frame(sol_menu, height=1, bg=RENK["kenarlik"]).pack(fill=tk.X, pady=(14, 14))

        menuler = [
            ("ozet", "Genel Özet"),
            ("odalar", "Oda Yönetimi"),
            ("rezervasyonlar", "Rezervasyonlar"),
            ("musteriler", "Müşteriler"),
            ("doluluk", "Doluluk Durumu"),
            ("istatistik", "Gelir & İstatistik"),
        ]
        for key, etiket in menuler:
            satir = tk.Frame(sol_menu, bg=RENK["beyaz"])
            satir.pack(fill=tk.X, pady=2)

            serit = tk.Frame(satir, width=3, bg=RENK["beyaz"])
            serit.pack(side=tk.LEFT, fill=tk.Y)

            btn = tk.Button(
                satir,
                text=etiket,
                command=lambda k=key: self.alt_sayfa_goster(k),
                bg=RENK["beyaz"],
                fg=RENK["metin"],
                activebackground=RENK["marka_acik"],
                activeforeground=RENK["marka"],
                relief=tk.FLAT,
                bd=0,
                anchor="w",
                padx=12,
                pady=9,
                font=FONT_NORMAL,
                cursor="hand2",
            )
            btn.pack(side=tk.LEFT, fill=tk.X, expand=True)
            hover_bagla(
                btn,
                RENK["beyaz"],
                RENK["yuzey"],
                normal_fg=RENK["metin"],
                hover_fg=RENK["marka"],
            )
            self.menu_butonlari[key] = btn
            self.menu_seritleri[key] = serit

        buton_olustur(
            sol_menu,
            text="Çıkış Yap",
            command=self._cikis_yap,
            stil="tehlike_acik",
            pady=9,
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.BOTTOM, fill=tk.X)

        tk.Frame(sol_menu, height=1, bg=RENK["kenarlik"]).pack(
            side=tk.BOTTOM, fill=tk.X, pady=(0, 12)
        )

        # Sağ içerik konteyneri
        icerik = tk.Frame(self, bg=RENK["acik_bg"])
        icerik.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        icerik.grid_rowconfigure(0, weight=1)
        icerik.grid_columnconfigure(0, weight=1)

        siniflar = {
            "ozet": OzetSayfasi,
            "odalar": OdaYonetimiSayfasi,
            "rezervasyonlar": RezervasyonYonetimiSayfasi,
            "musteriler": MusteriListesiSayfasi,
            "doluluk": DolulukSayfasi,
            "istatistik": IstatistikSayfasi,
        }
        for key, sinif in siniflar.items():
            s = sinif(icerik, self.app)
            s.grid(row=0, column=0, sticky="nsew")
            self.sayfalar[key] = s

    def alt_sayfa_goster(self, sayfa_adi):
        self.aktif_sayfa = sayfa_adi
        for key, btn in self.menu_butonlari.items():
            serit = self.menu_seritleri[key]
            if key == sayfa_adi:
                serit.config(bg=RENK["marka"])
                btn.config(
                    bg=RENK["marka_acik"],
                    fg=RENK["marka"],
                    font=FONT_KALIN,
                )
                hover_bagla(
                    btn,
                    RENK["marka_acik"],
                    RENK["marka_acik"],
                    normal_fg=RENK["marka"],
                    hover_fg=RENK["marka"],
                )
            else:
                serit.config(bg=RENK["beyaz"])
                btn.config(
                    bg=RENK["beyaz"],
                    fg=RENK["metin"],
                    font=FONT_NORMAL,
                )
                hover_bagla(
                    btn,
                    RENK["beyaz"],
                    RENK["yuzey"],
                    normal_fg=RENK["metin"],
                    hover_fg=RENK["marka"],
                )

        sayfa = self.sayfalar[sayfa_adi]
        sayfa.tkraise()
        sayfa.yenile()

    def _cikis_yap(self):
        self.app.admin_girisli = False
        self.app.goster("musteri")

    def yenile(self):
        self.alt_sayfa_goster(self.aktif_sayfa)
