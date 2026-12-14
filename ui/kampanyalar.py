"""Kampanyalar sayfası: otelin indirim ve konaklama paketlerini kartlar halinde gösterir."""

import os
import tkinter as tk
from tkinter import ttk

import config
from ui.ortak import (
    FONT_ALT_BASLIK,
    FONT_ETIKET,
    FONT_KUCUK,
    FONT_NORMAL,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    aktif_dil,
    buton_olustur,
    canvas_kaydir,
    mousewheel_birimi,
    t,
)

KAMPANYALAR = [
    (
        "Erken Rezervasyon Fırsatı (%30 İndirim)",
        "%30 İndirim",
        "marka",
        "Yaz sezonu öncesi yapılan erken rezervasyonlarda tüm oda tiplerinde geçerli %30 fiyat avantajı.",
        ["assets/gallery/big_01.png", "assets/gallery/small_01.png"],
    ),
    (
        "Balayı Suit Paketi",
        "Balayı Özel",
        "bronz",
        "Deniz manzaralı suit odalarda özel karşılama ikramları, çiftlere spa indirimi ve 14:00'e kadar geç çıkış.",
        ["assets/gallery/big_03.png", "assets/gallery/small_03.png"],
    ),
    (
        "3 Gece Kal, 2 Gece Öde",
        "Hafta İçi Fırsatı",
        "marka",
        "Hafta içi seçili konaklamalarda 3 gece kalıp yalnızca 2 gece ödeyerek tatilinizi keyifle uzatın.",
        ["assets/gallery/big_06.png", "assets/gallery/small_06.png"],
    ),
    (
        "Aile Tatili Ayrıcalığı",
        "Ailelere Özel",
        "bronz",
        "Geniş aile odalarında çocuk misafirlerimize özel konaklama avantajı ve gün boyu aile aktiviteleri.",
        ["assets/odalar/aile_1.png", "assets/gallery/small_04.png"],
    ),
    (
        "Spa & Wellness Hafta Sonu",
        "Sınırlı Süre",
        "marka",
        "Hafta sonu konaklamalarına dahil aromaterapi masajı, Türk hamamı ve termal spa alanı erişimi.",
        ["assets/gallery/big_07.png", "assets/gallery/small_07.png"],
    ),
    (
        "Uzun Konaklama İndirimi (%20)",
        "%20 İndirim",
        "bronz",
        "5 gece ve üzeri rezervasyonlarda toplam konaklama tutarında %20 ek avantaj ve özel karşılama.",
        ["assets/gallery/big_08.png", "assets/gallery/small_08.png"],
    ),
]

KAMPANYALAR_EN = [
    (
        "Early Booking Offer (30% Off)",
        "30% Off",
        "marka",
        "Enjoy 30% seasonal savings across all room categories on early summer reservations.",
        ["assets/gallery/big_01.png", "assets/gallery/small_01.png"],
    ),
    (
        "Honeymoon Suite Package",
        "Honeymoon",
        "bronz",
        "Sea-view suites with bespoke welcome treats, couples' spa discount and late check-out until 14:00.",
        ["assets/gallery/big_03.png", "assets/gallery/small_03.png"],
    ),
    (
        "Stay 3 Nights, Pay 2",
        "Weekday Deal",
        "marka",
        "Extend your getaway during selected weekdays by paying only 2 nights for a 3-night stay.",
        ["assets/gallery/big_06.png", "assets/gallery/small_06.png"],
    ),
    (
        "Family Retreat Privilege",
        "Family Special",
        "bronz",
        "Complimentary stay privileges for children in spacious family rooms and daily family activities.",
        ["assets/odalar/aile_1.png", "assets/gallery/small_04.png"],
    ),
    (
        "Spa & Wellness Weekend",
        "Limited Time",
        "marka",
        "Weekend stays including signature aromatherapy massage, Turkish hammam and thermal spa access.",
        ["assets/gallery/big_07.png", "assets/gallery/small_07.png"],
    ),
    (
        "Extended Stay Savings (20% Off)",
        "20% Off",
        "bronz",
        "Receive 20% off your total accommodation plus private welcome amenities for stays of 5+ nights.",
        ["assets/gallery/big_08.png", "assets/gallery/small_08.png"],
    ),
]


class KampanyalarSayfasi(Sayfa):
    """Butik otel kampanyaları ve özel konaklama paketleri vitrini."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self._gorseller = []
        self._kartlar = []
        self._metin_etiketleri = []
        self._aktif_sutun = None

        self._build_ui()

    def _build_ui(self):
        """Kaydırılabilir sayfayı, başlığı, kampanya kartlarını ve alt bilgiyi kurar."""
        self.page_canvas = tk.Canvas(self, bg=RENK["acik_bg"], highlightthickness=0)
        self.vbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.page_canvas.yview)
        self.page_canvas.configure(yscrollcommand=self.vbar.set)

        self.vbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.page_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.icerik = tk.Frame(self.page_canvas, bg=RENK["acik_bg"])
        self.icerik_win = self.page_canvas.create_window((0, 0), window=self.icerik, anchor="nw")

        self.icerik.bind("<Configure>", self._on_icerik_configure)
        self.page_canvas.bind("<Configure>", self._on_canvas_configure)

        # Sayfa Üst Başlığı
        baslik_kutu = tk.Frame(self.icerik, bg=RENK["acik_bg"], padx=48)
        baslik_kutu.pack(fill=tk.X, pady=(36, 22))

        tk.Label(
            baslik_kutu,
            text=t("kampanyalar_ust"),
            bg=RENK["acik_bg"],
            fg=RENK["bronz"],
            font=FONT_ETIKET,
        ).pack()

        tk.Label(
            baslik_kutu,
            text=t("kampanyalar_baslik"),
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
        ).pack(pady=(6, 6))

        tk.Label(
            baslik_kutu,
            text=t("kampanyalar_alt"),
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_NORMAL,
        ).pack()

        # Kampanya Kartları Izgarası
        self.grid_kutu = tk.Frame(self.icerik, bg=RENK["acik_bg"], padx=48)
        self.grid_kutu.pack(fill=tk.X, pady=(4, 24))

        liste = KAMPANYALAR_EN if aktif_dil() == "en" else KAMPANYALAR
        for baslik, rozet, tema, aciklama, yollar in liste:
            kart = self._kart_olustur(self.grid_kutu, baslik, rozet, tema, aciklama, yollar)
            self._kartlar.append(kart)

        self._izgarayi_yerlestir(3)

        # Sakin Alt Bilgi (Footer)
        footer = tk.Frame(self.icerik, bg=RENK["koyu_bg"], pady=18)
        footer.pack(fill=tk.X, pady=(16, 0))
        tk.Label(
            footer,
            text="✦ GRAND HORIZON RESORT & SPA  •  Güvenli Rezervasyon & 7/24 Resepsiyon",
            bg=RENK["koyu_bg"],
            fg=RENK["silik"],
            font=FONT_KUCUK,
        ).pack()

        # Çapraz platform fare tekerleği kaydırması (add="+" diğer sayfaların bağlamasını korur)
        self.page_canvas.bind_all("<MouseWheel>", self._on_mousewheel, add="+")
        self.page_canvas.bind_all("<Button-4>", self._on_mousewheel, add="+")
        self.page_canvas.bind_all("<Button-5>", self._on_mousewheel, add="+")
        try:
            self.page_canvas.bind_all("<TouchpadScroll>", self._on_mousewheel, add="+")
        except tk.TclError:
            pass

    def _gorsel_yukle(self, aday_yollar):
        """Aday görselleri sırayla dener; yüklenebilen ilk PhotoImage'ı döndürür."""
        for rel_path in aday_yollar:
            tam_yol = os.path.join(config.PROJE_KLASORU, rel_path)
            if not os.path.isfile(tam_yol):
                continue
            try:
                gorsel = tk.PhotoImage(file=tam_yol)
                self._gorseller.append(gorsel)
                return gorsel
            except tk.TclError:
                continue
        return None

    def _kart_olustur(self, ebeveyn, baslik, rozet, tema, aciklama, yollar):
        """Tek bir kampanya kartı oluşturur: görsel, etiket, başlık, açıklama ve düğme."""
        kart = tk.Frame(
            ebeveyn,
            bg=RENK["beyaz"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik"],
        )

        # Üst Görsel Alanı (object-fit: cover görünümü için ortalanmış Canvas)
        gorsel_canvas = tk.Canvas(
            kart,
            height=168,
            bg=RENK["panel_bg"],
            highlightthickness=0,
            bd=0,
        )
        gorsel_canvas.pack(fill=tk.X)

        foto = self._gorsel_yukle(yollar)
        if foto is not None:
            img_id = gorsel_canvas.create_image(180, 84, image=foto, anchor="center")

            def _ortala(event, c=gorsel_canvas, iid=img_id):
                c.coords(iid, event.width / 2, 84)

            gorsel_canvas.bind("<Configure>", _ortala)
        else:
            rect_id = gorsel_canvas.create_rectangle(
                0, 0, 420, 168, fill=RENK["panel_bg"], outline=""
            )
            txt_id = gorsel_canvas.create_text(
                180,
                84,
                text="GRAND HORIZON",
                fill=RENK["bronz_acik"],
                font=FONT_ETIKET,
                anchor="center",
            )

            def _placeholder_ortala(event, c=gorsel_canvas, rid=rect_id, tid=txt_id):
                c.coords(rid, 0, 0, event.width, 168)
                c.coords(tid, event.width / 2, 84)

            gorsel_canvas.bind("<Configure>", _placeholder_ortala)

        # Kart Gövdesi
        govde = tk.Frame(kart, bg=RENK["beyaz"], padx=20, pady=18)
        govde.pack(fill=tk.BOTH, expand=True)

        if tema == "bronz":
            rozet_bg, rozet_fg = RENK["bronz_bg"], RENK["bronz_hover"]
        else:
            rozet_bg, rozet_fg = RENK["marka_acik"], RENK["marka"]

        tk.Label(
            govde,
            text=rozet,
            bg=rozet_bg,
            fg=rozet_fg,
            font=FONT_ETIKET,
            padx=10,
            pady=4,
        ).pack(anchor="w")

        baslik_lbl = tk.Label(
            govde,
            text=baslik,
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
            justify=tk.LEFT,
            wraplength=280,
        )
        baslik_lbl.pack(fill=tk.X, pady=(12, 6))

        aciklama_lbl = tk.Label(
            govde,
            text=aciklama,
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
            justify=tk.LEFT,
            wraplength=280,
        )
        aciklama_lbl.pack(fill=tk.X, pady=(0, 16))
        self._metin_etiketleri.extend((baslik_lbl, aciklama_lbl))

        alt = tk.Frame(govde, bg=RENK["beyaz"])
        alt.pack(side=tk.BOTTOM, fill=tk.X)

        buton_olustur(
            alt,
            text=t("kampanya_incele"),
            command=self._oda_aramaya_git,
            stil="birincil",
            pady=8,
        ).pack(fill=tk.X)

        self._kart_hover_bagla(kart)
        return kart

    def _kart_hover_bagla(self, kart):
        """Kart ve alt bileşenleri üzerinde gezerken kesintisiz kenarlık vurgusu sağlar."""

        def _icinde_mi(widget):
            w = widget
            while w is not None:
                if w is kart:
                    return True
                w = getattr(w, "master", None)
            return False

        def _gir(_event=None):
            try:
                if kart.winfo_exists():
                    kart.configure(highlightbackground=RENK["marka"])
            except tk.TclError:
                pass

        def _cik(event):
            try:
                if not kart.winfo_exists():
                    return
                hedef = kart.winfo_containing(event.x_root, event.y_root)
                if not _icinde_mi(hedef):
                    kart.configure(highlightbackground=RENK["kenarlik"])
            except tk.TclError:
                pass

        yigin = [kart]
        while yigin:
            eleman = yigin.pop()
            eleman.bind("<Enter>", _gir, add="+")
            eleman.bind("<Leave>", _cik, add="+")
            yigin.extend(eleman.winfo_children())

    def _izgarayi_yerlestir(self, sutun_sayisi):
        """Kartları pencere genişliğine göre 1, 2 veya 3 sütuna yerleştirir."""
        if self._aktif_sutun == sutun_sayisi:
            return
        self._aktif_sutun = sutun_sayisi

        for kart in self._kartlar:
            kart.grid_forget()

        for c in range(3):
            if c < sutun_sayisi:
                self.grid_kutu.grid_columnconfigure(c, weight=1, uniform="kamp_kart")
            else:
                self.grid_kutu.grid_columnconfigure(c, weight=0, uniform="")

        for i, kart in enumerate(self._kartlar):
            satir = i // sutun_sayisi
            sutun = i % sutun_sayisi
            kart.grid(row=satir, column=sutun, sticky="nsew", padx=10, pady=10)

        self.after_idle(self._on_icerik_configure)

    def _on_icerik_configure(self, _event=None):
        try:
            if self.page_canvas.winfo_exists():
                self.page_canvas.configure(scrollregion=self.page_canvas.bbox("all"))
        except tk.TclError:
            pass

    def _on_canvas_configure(self, event):
        """Pencere genişliği değişince içeriği ve sütun sayısını uyarlar."""
        try:
            self.page_canvas.itemconfigure(self.icerik_win, width=event.width)
        except tk.TclError:
            return

        hedef_sutun = 2 if event.width < 1020 else 3
        self._izgarayi_yerlestir(hedef_sutun)

        kart_gen = (event.width - 96 - 20 * hedef_sutun) / hedef_sutun
        metin_wrap = max(220, int(kart_gen - 44))
        for lbl in self._metin_etiketleri:
            try:
                if lbl.winfo_exists():
                    lbl.configure(wraplength=metin_wrap)
            except tk.TclError:
                pass

    def _on_mousewheel(self, event):
        """Fare tekerleğiyle sayfayı kaydırır (yalnızca bu sayfa açıkken)."""
        if getattr(self.app, "aktif_sayfa_adi", None) != "kampanyalar":
            return
        birim = mousewheel_birimi(event)
        if not birim:
            return
        try:
            if self.page_canvas.winfo_exists():
                canvas_kaydir(self.page_canvas, event)
        except tk.TclError:
            pass

    def _oda_aramaya_git(self):
        self.app.musteri_arama_ac()

    def yenile(self):
        """Sayfa açıldığında en üste kaydırır."""
        try:
            if self.page_canvas.winfo_exists():
                self.page_canvas.yview_moveto(0)
                self._on_icerik_configure()
        except tk.TclError:
            pass
