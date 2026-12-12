import tkinter as tk

from ui.admin.doluluk_sayfasi import DolulukSayfasi
from ui.admin.istatistik_sayfasi import IstatistikSayfasi
from ui.admin.musteri_listesi import MusteriListesiSayfasi
from ui.admin.oda_yonetimi import OdaYonetimiSayfasi
from ui.admin.ozet_sayfasi import OzetSayfasi
from ui.admin.rezervasyon_yonetimi import RezervasyonYonetimiSayfasi
from ui.ortak import RENK, Sayfa


class AdminPaneli(Sayfa):
    """Sol koyu yan menü ve 6 yönetim sayfasından oluşan Admin Paneli."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self.aktif_sayfa = "ozet"
        self.menu_butonlari = {}
        self.sayfalar = {}
        self._build_ui()

    def _build_ui(self):
        # Sol koyu menü
        sol_menu = tk.Frame(self, width=220, bg=RENK["panel_bg"], padx=12, pady=16)
        sol_menu.pack(side=tk.LEFT, fill=tk.Y)
        sol_menu.pack_propagate(False)

        tk.Label(
            sol_menu,
            text="YÖNETİM PANELİ",
            bg=RENK["panel_bg"],
            fg=RENK["altin_parlak"],
            font=("Segoe UI", 11, "bold"),
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 14))

        menuler = [
            ("ozet", "📊 Özet"),
            ("odalar", "🛏️ Oda Yönetimi"),
            ("rezervasyonlar", "📋 Rezervasyonlar"),
            ("musteriler", "👥 Müşteriler"),
            ("doluluk", "📈 Doluluk"),
            ("istatistik", "💰 Gelir & İstatistik"),
        ]
        for key, etiket in menuler:
            btn = tk.Button(
                sol_menu,
                text=etiket,
                command=lambda k=key: self.alt_sayfa_goster(k),
                bg=RENK["kart_koyu"],
                fg="#F8FAFC",
                relief=tk.FLAT,
                anchor="w",
                padx=12,
                pady=9,
                font=("Segoe UI", 10, "bold"),
                cursor="hand2",
            )
            btn.pack(fill=tk.X, pady=3)
            self.menu_butonlari[key] = btn

        tk.Button(
            sol_menu,
            text="🚪 Çıkış Yap",
            command=self._cikis_yap,
            bg="#991B1B",
            fg="white",
            relief=tk.FLAT,
            pady=9,
            font=("Segoe UI", 10, "bold"),
            cursor="hand2",
        ).pack(side=tk.BOTTOM, fill=tk.X)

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
            if key == sayfa_adi:
                btn.config(bg=RENK["altin"], fg="#0F172A")
            else:
                btn.config(bg=RENK["kart_koyu"], fg="#F8FAFC")

        sayfa = self.sayfalar[sayfa_adi]
        sayfa.tkraise()
        sayfa.yenile()

    def _cikis_yap(self):
        self.app.admin_girisli = False
        self.app.goster("musteri")

    def yenile(self):
        self.alt_sayfa_goster(self.aktif_sayfa)
