"""Yönetici paneli: sol menü ve altı yönetim sayfası.

Özet, Oda Yönetimi, Rezervasyon Yönetimi, Doluluk, Müşteri Listesi ve İstatistikler
sayfaları aynı alanda üst üste oluşturulur; menüden seçilen sayfa öne getirilir.
"""

import tkinter as tk

from ui.admin.doluluk_sayfasi import DolulukSayfasi
from ui.admin.istatistik_sayfasi import IstatistikSayfasi
from ui.admin.musteri_listesi import MusteriListesiSayfasi
from ui.admin.oda_yonetimi import OdaYonetimiSayfasi
from ui.admin.ozet_sayfasi import OzetSayfasi
from ui.admin.rezervasyon_yonetimi import RezervasyonYonetimiSayfasi
from ui.ortak import (
    FONT_AILE,
    FONT_BASLIK,
    FONT_ETIKET,
    FONT_KALIN,
    FONT_KUCUK_KALIN,
    FONT_NORMAL,
    RENK,
    Sayfa,
    buton_olustur,
    t,
)


class AdminPaneli(Sayfa):
    """Sol minimalist yan menü ve 6 yönetim sayfasından oluşan Admin Paneli."""

    def __init__(self, ebeveyn, app):
        """Menü durumunu hazırlar, arayüzü kurar ve özet sayfasını açar."""
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self.aktif_sayfa = "ozet"
        self.menu_butonlari = {}
        self.menu_seritleri = {}
        self.menu_satirlari = {}
        self.menu_rozetleri = {}
        self._menu_widgetlari = {}
        self._hover_zamanlayici = {}
        self.sayfalar = {}
        self._build_ui()

    def _build_ui(self):
        """Sol yan menüyü (sayfa bağlantıları, sayaç rozetleri, çıkış) ve içerik alanını kurar."""
        # Sol yan menü
        sol_menu = tk.Frame(self, width=242, bg=RENK["beyaz"], padx=14, pady=20)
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
            text=t("admin_panel_baslik"),
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_BASLIK,
            anchor="w",
        ).pack(fill=tk.X, pady=(2, 0))

        tk.Frame(sol_menu, height=1, bg=RENK["kenarlik"]).pack(fill=tk.X, pady=(14, 14))

        menuler = [
            ("ozet", t("admin_menu_ozet")),
            ("odalar", t("admin_menu_odalar")),
            ("rezervasyonlar", t("admin_menu_rezervasyonlar")),
            ("musteriler", t("admin_menu_musteriler")),
            ("doluluk", t("admin_menu_doluluk")),
            ("istatistik", t("admin_menu_istatistik")),
        ]
        rozetli_menuler = {"odalar", "rezervasyonlar"}
        rozet_font = (FONT_AILE, 8, "bold")

        for key, etiket in menuler:
            satir = tk.Frame(sol_menu, bg=RENK["beyaz"], cursor="hand2")
            satir.pack(fill=tk.X, pady=2)

            serit = tk.Frame(satir, width=3, bg=RENK["beyaz"], cursor="hand2")
            serit.pack(side=tk.LEFT, fill=tk.Y)

            icerik_satir = tk.Frame(satir, bg=RENK["beyaz"], padx=12, pady=9, cursor="hand2")
            icerik_satir.pack(side=tk.LEFT, fill=tk.X, expand=True)

            metin_lbl = tk.Label(
                icerik_satir,
                text=etiket,
                bg=RENK["beyaz"],
                fg=RENK["metin"],
                anchor="w",
                font=FONT_NORMAL,
                cursor="hand2",
            )
            metin_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

            parcalar = [satir, serit, icerik_satir, metin_lbl]
            rozet_lbl = None
            if key in rozetli_menuler:
                rozet_lbl = tk.Label(
                    icerik_satir,
                    text="0",
                    bg=RENK["yuzey"],
                    fg=RENK["ikincil"],
                    font=rozet_font,
                    padx=7,
                    pady=2,
                    cursor="hand2",
                )
                rozet_lbl.pack(side=tk.RIGHT, padx=(6, 0))
                self.menu_rozetleri[key] = rozet_lbl
                parcalar.append(rozet_lbl)

            for w in parcalar:
                w.bind("<Button-1>", lambda _e, k=key: self.alt_sayfa_goster(k))
                w.bind("<Enter>", lambda _e, k=key: self._hover_gir(k))
                w.bind("<Leave>", lambda _e, k=key: self._hover_cik_planla(k))

            self.menu_satirlari[key] = icerik_satir
            self.menu_butonlari[key] = metin_lbl
            self.menu_seritleri[key] = serit
            self._menu_widgetlari[key] = tuple(parcalar)

        buton_olustur(
            sol_menu,
            text=t("admin_cikis"),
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

    def _zamanlayici_iptal(self, key):
        tid = self._hover_zamanlayici.pop(key, None)
        if tid is not None:
            try:
                self.after_cancel(tid)
            except tk.TclError:
                pass

    def _satir_stili_uygula(self, key, durum):
        """durum: 'aktif', 'hover' veya 'normal'."""
        serit = self.menu_seritleri[key]
        icerik_satir = self.menu_satirlari[key]
        metin_lbl = self.menu_butonlari[key]
        rozet_lbl = self.menu_rozetleri.get(key)

        try:
            if not icerik_satir.winfo_exists():
                return
            if durum == "aktif":
                serit.config(bg=RENK["marka"])
                icerik_satir.config(bg=RENK["marka_acik"])
                metin_lbl.config(bg=RENK["marka_acik"], fg=RENK["marka"], font=FONT_KALIN)
                if rozet_lbl is not None:
                    rozet_lbl.config(bg=RENK["marka"], fg=RENK["marka_fg"])
            elif durum == "hover":
                serit.config(bg=RENK["beyaz"])
                icerik_satir.config(bg=RENK["yuzey"])
                metin_lbl.config(bg=RENK["yuzey"], fg=RENK["marka"], font=FONT_NORMAL)
                if rozet_lbl is not None:
                    rozet_lbl.config(bg=RENK["yuzey_hover"], fg=RENK["marka"])
            else:
                serit.config(bg=RENK["beyaz"])
                icerik_satir.config(bg=RENK["beyaz"])
                metin_lbl.config(bg=RENK["beyaz"], fg=RENK["metin"], font=FONT_NORMAL)
                if rozet_lbl is not None:
                    rozet_lbl.config(bg=RENK["yuzey"], fg=RENK["ikincil"])
        except tk.TclError:
            pass

    def _hover_gir(self, key):
        self._zamanlayici_iptal(key)
        if key != self.aktif_sayfa:
            self._satir_stili_uygula(key, "hover")

    def _hover_cik_planla(self, key):
        self._zamanlayici_iptal(key)
        try:
            if self.winfo_exists():
                self._hover_zamanlayici[key] = self.after(15, lambda k=key: self._hover_cik_uygula(k))
        except tk.TclError:
            pass

    def _hover_cik_uygula(self, key):
        """Fare menü satırından ayrılınca satırı normal görünümüne döndürür."""
        self._hover_zamanlayici.pop(key, None)
        try:
            if not self.winfo_exists():
                return
            if key == self.aktif_sayfa:
                return
            x, y = self.winfo_pointerxy()
            hedef = self.winfo_containing(x, y)
            if hedef in self._menu_widgetlari.get(key, ()):
                return
            self._satir_stili_uygula(key, "normal")
        except tk.TclError:
            pass

    def rozetleri_guncelle(self):
        """Yan menüdeki toplam oda ve aktif rezervasyon sayaç rozetlerini günceller."""
        try:
            oda_sayisi = len(self.app.otel.odalari_getir())
            aktif_rez_sayisi = self.app.istatistik.rez_sayilari()["aktif"]
            sayilar = {
                "odalar": str(oda_sayisi),
                "rezervasyonlar": str(aktif_rez_sayisi),
            }
            for key, rozet in self.menu_rozetleri.items():
                if key in sayilar and rozet.winfo_exists():
                    rozet.config(text=sayilar[key])
        except tk.TclError:
            pass

    def alt_sayfa_goster(self, sayfa_adi):
        """Menüden seçilen yönetim sayfasını öne getirir, vurgular ve yeniler."""
        self.aktif_sayfa = sayfa_adi
        for key in self.menu_butonlari:
            self._zamanlayici_iptal(key)
            self._satir_stili_uygula(key, "aktif" if key == sayfa_adi else "normal")

        sayfa = self.sayfalar[sayfa_adi]
        sayfa.tkraise()
        sayfa.yenile()
        self.rozetleri_guncelle()

    def _cikis_yap(self):
        self.app.admin_girisli = False
        self.app.ana_sayfaya_don()  # yönerge: yönetici çıkışta ana giriş ekranına döner

    def yenile(self):
        self.alt_sayfa_goster(self.aktif_sayfa)
        self.rozetleri_guncelle()

    def gizlendi(self):
        """Panel gizlenirken bekleyen zamanlayıcıları ve alt sayfaları durdurur."""
        for key in list(self._hover_zamanlayici):
            self._zamanlayici_iptal(key)
        for sayfa in self.sayfalar.values():
            try:
                sayfa.gizlendi()
            except tk.TclError:
                pass
