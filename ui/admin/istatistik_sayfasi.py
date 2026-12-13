import tkinter as tk

from ui.ortak import RENK, Sayfa, Tablo, kart_olustur, para_formatla


class IstatistikSayfasi(Sayfa):
    """Gelir ve rezervasyon istatistikleri + saf Tkinter Canvas çubuk grafik sayfası."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self.kartlar = {}
        self._build_ui()

    def _build_ui(self):
        ust = tk.Frame(self, bg=RENK["acik_bg"], padx=20, pady=14)
        ust.pack(fill=tk.X)
        tk.Label(
            ust,
            text="Gelir & İstatistikler",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=("Segoe UI", 15, "bold"),
        ).pack(side=tk.LEFT)

        tk.Button(
            ust,
            text="↻ Yenile",
            command=self.yenile,
            bg=RENK["panel_bg"],
            fg="white",
            relief=tk.FLAT,
            padx=12,
            pady=5,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side=tk.RIGHT)

        # Üst KPI kartları
        kpi_row = tk.Frame(self, bg=RENK["acik_bg"], padx=20)
        kpi_row.pack(fill=tk.X, pady=(0, 10))
        for idx, (k, baslik, renk) in enumerate(
            (
                ("gelir", "Toplam Aktif Gelir", "#0F766E"),
                ("rez", "Rezervasyon (Aktif/İptal)", RENK["mavi"]),
                ("pop_tip", "En Popüler Tip", RENK["altin"]),
                ("pop_oda", "En Çok Rezerve Oda", RENK["mor"]),
            )
        ):
            kart, lbl = kart_olustur(kpi_row, baslik, "-", renk)
            kart.grid(row=0, column=idx, sticky="nsew", padx=5)
            kpi_row.grid_columnconfigure(idx, weight=1)
            self.kartlar[k] = lbl

        # Orta: Tip ve Aylık gelir tabloları
        orta = tk.Frame(self, bg=RENK["acik_bg"], padx=20)
        orta.pack(fill=tk.BOTH, expand=True)

        sol = tk.Frame(orta, bg=RENK["acik_bg"])
        sol.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))
        tk.Label(sol, text="Oda Tipine Göre Gelir", bg=RENK["acik_bg"], fg=RENK["metin"], font=("Segoe UI", 10, "bold")).pack(
            anchor="w", pady=(0, 4)
        )
        self.tip_tablo = Tablo(sol, sutunlar=[("tip", "Oda Tipi"), ("gelir", "Toplam Gelir")], genislikler=[150, 120], yukseklik=5)
        self.tip_tablo.pack(fill=tk.BOTH, expand=True)

        sag = tk.Frame(orta, bg=RENK["acik_bg"])
        sag.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0))
        tk.Label(sag, text="Aylık Gelir Dağılımı", bg=RENK["acik_bg"], fg=RENK["metin"], font=("Segoe UI", 10, "bold")).pack(
            anchor="w", pady=(0, 4)
        )
        self.ay_tablo = Tablo(sag, sutunlar=[("ay", "Ay (YYYY-AA)"), ("gelir", "Toplam Gelir")], genislikler=[120, 130], yukseklik=5)
        self.ay_tablo.pack(fill=tk.BOTH, expand=True)

        # Alt: Saf Tkinter çubuk grafik
        grafik_kutu = tk.Frame(
            self,
            bg=RENK["beyaz"],
            highlightbackground=RENK["kenarlik"],
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        grafik_kutu.pack(fill=tk.BOTH, expand=True, padx=20, pady=12)
        tk.Label(
            grafik_kutu,
            text="Oda Tipine Göre Gelir Grafiği",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=("Segoe UI", 10, "bold"),
        ).pack(anchor="w", pady=(0, 4))

        self.grafik_canvas = tk.Canvas(grafik_kutu, height=160, bg=RENK["beyaz"], highlightthickness=0)
        self.grafik_canvas.pack(fill=tk.BOTH, expand=True)
        self.grafik_canvas.bind("<Configure>", lambda _e: self._grafik_ciz())
        self._son_tip_gelir = {}

    def _grafik_ciz(self):
        c = self.grafik_canvas
        c.delete("all")
        w = max(200, c.winfo_width())
        h = max(120, c.winfo_height())

        if not self._son_tip_gelir:
            c.create_text(w * 0.5, h * 0.5, text="Grafik için henüz aktif rezervasyon geliri bulunmuyor.", fill=RENK["ikincil"], font=("Segoe UI", 10))
            return

        renkler = [RENK["altin"], RENK["mavi"], "#0F766E", RENK["mor"]]
        items = list(self._son_tip_gelir.items())
        max_val = max(v for _, v in items) or 1
        pad_x, pad_top, pad_bot = 36, 20, 28
        usable_h = max(30, h - pad_top - pad_bot)
        slot_w = (w - 2 * pad_x) / len(items)
        bar_w = min(70, slot_w * 0.55)

        c.create_line(pad_x, h - pad_bot, w - pad_x, h - pad_bot, fill="#CBD5E1", width=2)
        for idx, (etiket, deger) in enumerate(items):
            cx = pad_x + (idx + 0.5) * slot_w
            bar_h = (deger / max_val) * usable_h
            y1 = h - pad_bot
            y0 = y1 - bar_h
            c.create_rectangle(
                cx - bar_w * 0.5, y0, cx + bar_w * 0.5, y1,
                fill=renkler[idx % len(renkler)], outline=""
            )
            c.create_text(cx, y0 - 8, text=para_formatla(deger), fill=RENK["metin"], font=("Segoe UI", 8, "bold"))
            c.create_text(cx, y1 + 14, text=etiket, fill=RENK["ikincil"], font=("Segoe UI", 8, "bold"))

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
