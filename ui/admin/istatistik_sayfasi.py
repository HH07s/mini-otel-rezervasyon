import tkinter as tk

from ui.ortak import (
    FONT_ALT_BASLIK,
    FONT_ETIKET,
    FONT_KALIN,
    FONT_KUCUK_KALIN,
    FONT_NORMAL,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    Tablo,
    buton_olustur,
    kart_cerceve,
    kart_olustur,
    para_formatla,
)


class IstatistikSayfasi(Sayfa):
    """Gelir ve rezervasyon istatistikleri + saf Tkinter Canvas çubuk grafik sayfası."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self.kartlar = {}
        self._build_ui()

    def _build_ui(self):
        ust = tk.Frame(self, bg=RENK["acik_bg"])
        ust.pack(fill=tk.X, padx=28, pady=(22, 14))
        tk.Label(
            ust,
            text="Gelir & İstatistikler",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
        ).pack(side=tk.LEFT)

        buton_olustur(
            ust,
            text="Yenile",
            command=self.yenile,
            stil="ikincil",
            padx=14,
            pady=6,
        ).pack(side=tk.RIGHT)

        # Üst KPI kartları
        kpi_row = tk.Frame(self, bg=RENK["acik_bg"])
        kpi_row.pack(fill=tk.X, padx=28, pady=(0, 14))
        for idx, (k, baslik, renk) in enumerate(
            (
                ("gelir", "Toplam Aktif Gelir", RENK["marka"]),
                ("rez", "Rezervasyon (Aktif/İptal)", RENK["marka_yumusak"]),
                ("pop_tip", "En Popüler Tip", RENK["bronz"]),
                ("pop_oda", "En Çok Rezerve Oda", RENK["panel_bg"]),
            )
        ):
            kart, lbl = kart_olustur(kpi_row, baslik, "-", renk)
            kart.grid(
                row=0,
                column=idx,
                sticky="nsew",
                padx=(0 if idx == 0 else 6, 0 if idx == 3 else 6),
            )
            kpi_row.grid_columnconfigure(idx, weight=1)
            self.kartlar[k] = lbl

        # Orta: Tip ve Aylık gelir tabloları
        orta = tk.Frame(self, bg=RENK["acik_bg"])
        orta.pack(fill=tk.BOTH, expand=True, padx=28)

        sol = tk.Frame(orta, bg=RENK["acik_bg"])
        sol.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        tk.Label(
            sol,
            text="Oda Tipine Göre Gelir",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_KALIN,
        ).pack(anchor="w", pady=(0, 6))
        self.tip_tablo = Tablo(
            sol,
            sutunlar=[("tip", "Oda Tipi"), ("gelir", "Toplam Gelir")],
            genislikler=[150, 120],
            yukseklik=5,
        )
        self.tip_tablo.pack(fill=tk.BOTH, expand=True)

        sag = tk.Frame(orta, bg=RENK["acik_bg"])
        sag.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        tk.Label(
            sag,
            text="Aylık Gelir Dağılımı",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_KALIN,
        ).pack(anchor="w", pady=(0, 6))
        self.ay_tablo = Tablo(
            sag,
            sutunlar=[("ay", "Ay (YYYY-AA)"), ("gelir", "Toplam Gelir")],
            genislikler=[120, 130],
            yukseklik=5,
        )
        self.ay_tablo.pack(fill=tk.BOTH, expand=True)

        # Alt: Saf Tkinter çubuk grafik
        grafik_kutu = kart_cerceve(self, padx=18, pady=14)
        grafik_kutu.pack(fill=tk.BOTH, expand=True, padx=28, pady=(14, 20))
        tk.Label(
            grafik_kutu,
            text="Oda Tipine Göre Gelir Grafiği",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
        ).pack(anchor="w", pady=(0, 8))

        self.grafik_canvas = tk.Canvas(grafik_kutu, height=175, bg=RENK["beyaz"], highlightthickness=0)
        self.grafik_canvas.pack(fill=tk.BOTH, expand=True)
        self.grafik_canvas.bind("<Configure>", lambda _e: self._grafik_ciz())
        self._son_tip_gelir = {}

    def _grafik_ciz(self):
        c = self.grafik_canvas
        c.delete("all")
        w = max(200, c.winfo_width())
        h = max(120, c.winfo_height())

        if not self._son_tip_gelir:
            c.create_text(
                w * 0.5,
                h * 0.5,
                text="Grafik için henüz aktif rezervasyon geliri bulunmuyor.",
                fill=RENK["ikincil"],
                font=FONT_NORMAL,
            )
            return

        renkler = [RENK["marka"], RENK["marka_yumusak"], RENK["bronz"], RENK["panel_bg"]]
        items = list(self._son_tip_gelir.items())
        max_val = max(v for _, v in items) or 1
        pad_x, pad_top, pad_bot = 36, 24, 30
        usable_h = max(30, h - pad_top - pad_bot)
        slot_w = (w - 2 * pad_x) / len(items)
        bar_w = min(72, slot_w * 0.52)
        y_taban = h - pad_bot

        # 3 adımlı yatay referans çizgileri
        for adim in (1, 2, 3):
            gy = y_taban - (adim / 3.0) * usable_h
            c.create_line(pad_x, gy, w - pad_x, gy, fill="#E5E7EB", dash=(3, 3), width=1)

        c.create_line(pad_x, y_taban, w - pad_x, y_taban, fill="#D1D5DB", width=1)
        for idx, (etiket, deger) in enumerate(items):
            cx = pad_x + (idx + 0.5) * slot_w
            bar_h = (deger / max_val) * usable_h
            y0 = y_taban - bar_h
            c.create_rectangle(
                cx - bar_w * 0.5,
                y0,
                cx + bar_w * 0.5,
                y_taban,
                fill=renkler[idx % len(renkler)],
                outline="",
            )
            c.create_text(cx, y0 - 10, text=para_formatla(deger), fill=RENK["metin"], font=FONT_ETIKET)
            c.create_text(cx, y_taban + 15, text=etiket, fill=RENK["ikincil"], font=FONT_KUCUK_KALIN)

    def yenile(self):
        ist = self.app.istatistik
        sayilar = ist.rez_sayilari()
        gelir = ist.toplam_gelir()
        pop_tip = ist.en_populer_oda_tipi() or "-"
        pop_oda = ist.en_cok_rezerve_oda()

        self.kartlar["gelir"].config(text=para_formatla(gelir))
        self.kartlar["rez"].config(text=f"{sayilar['toplam']} ({sayilar['aktif']}/{sayilar['iptal']})")
        self.kartlar["pop_tip"].config(text=str(pop_tip))
        self.kartlar["pop_oda"].config(text=f"Oda {pop_oda}" if pop_oda else "-")

        self._son_tip_gelir = ist.tipe_gore_gelir()
        self.tip_tablo.doldur([(k, (k, para_formatla(v))) for k, v in self._son_tip_gelir.items()])

        aylik = ist.aylik_gelir()
        self.ay_tablo.doldur([(k, (k, para_formatla(v))) for k, v in aylik.items()])

        self._grafik_ciz()
