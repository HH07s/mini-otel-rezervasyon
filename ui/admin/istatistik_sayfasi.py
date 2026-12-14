"""Yönetici paneli İstatistikler sayfası.

Üstte gelir ve doluluk özet kartları, altta üç sekme (Genel Bakış, Gelir Analizi,
Doluluk & Performans) bulunur. Grafikler matplotlib ile çizilir; matplotlib kurulu
değilse aynı bilgiler sade kutular halinde gösterilir.
"""

from datetime import date, timedelta
import tkinter as tk
from tkinter import ttk

import config
from ui.ortak import (
    FONT_AILE,
    FONT_ALT_BASLIK,
    FONT_ETIKET,
    FONT_KALIN,
    FONT_KUCUK,
    FONT_KUCUK_KALIN,
    FONT_NORMAL,
    FONT_SAYFA_BASLIK,
    RENK,
    Buton,
    Sayfa,
    Tablo,
    buton_olustur,
    hover_bagla,
    kart_cerceve,
    kart_olustur,
    canvas_kaydir,
    mousewheel_birimi,
    para_formatla,
)

try:
    import matplotlib

    matplotlib.use("TkAgg")
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    from matplotlib.font_manager import findfont
    from matplotlib.ft2font import FT2Font
    from matplotlib.ticker import MaxNLocator

    MATPLOTLIB_HAZIR = True
except Exception:
    FigureCanvasTkAgg = None
    Figure = None
    MaxNLocator = None
    MATPLOTLIB_HAZIR = False

if MATPLOTLIB_HAZIR:
    matplotlib.rcParams["font.family"] = "sans-serif"
    _mpl_fontlar = [FONT_AILE, "DejaVu Sans", "Ubuntu", "Segoe UI", "Liberation Sans"]
    try:
        _birincil_yol = findfont(FONT_AILE, fallback_to_default=False)
        if FT2Font(_birincil_yol).get_char_index(0x20BA) == 0:
            _mpl_fontlar = ["DejaVu Sans", FONT_AILE, "Liberation Sans"]
    except Exception:
        _mpl_fontlar = ["DejaVu Sans", FONT_AILE, "Liberation Sans"]
    matplotlib.rcParams["font.sans-serif"] = _mpl_fontlar
    matplotlib.rcParams["axes.unicode_minus"] = False

AY_KISA = {
    1: "Oca",
    2: "Şub",
    3: "Mar",
    4: "Nis",
    5: "May",
    6: "Haz",
    7: "Tem",
    8: "Ağu",
    9: "Eyl",
    10: "Eki",
    11: "Kas",
    12: "Ara",
}

def _grafik_paleti():
    return [
        RENK["marka"],
        RENK["marka_yumusak"],
        RENK["bronz"],
        RENK["mor"],
        RENK["ikincil"],
    ]


def _ay_etiketi(ay_anahtari):
    """'YYYY-MM' anahtarını 'Ara \\'26' biçimine çevirir."""
    try:
        yil_str, ay_str = str(ay_anahtari).split("-")
        ay_ad = AY_KISA.get(int(ay_str), ay_str)
        return f"{ay_ad} '{yil_str[-2:]}"
    except Exception:
        return str(ay_anahtari)


def _gun_etiketi(tarih):
    """Tarihi '14 Ara' biçiminde kısa Türkçe etikete çevirir."""
    return f"{tarih.day} {AY_KISA.get(tarih.month, str(tarih.month))}"


def _kisa_para(deger):
    """Grafik eksenleri ve dar etiketler için para değerini biçimler."""
    return para_formatla(round(deger))


class IstatistikSayfasi(Sayfa):
    """Gelir, doluluk ve oda tipi performansını kart ve grafiklerle gösteren istatistik sayfası."""

    GORUNUMLER = (
        ("genel", "Genel Bakış"),
        ("gelir", "Gelir Analizi"),
        ("doluluk", "Doluluk & Performans"),
    )

    def __init__(self, ebeveyn, app):
        """Kart ve grafik kayıtlarını hazırlar, sayfayı kurar."""
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self.kartlar = {}
        self.kart_altlar = {}
        self.gorunum_butonlari = {}
        self._aktif_gorunum = "genel"
        self._grafik_nesneleri = []
        self._son_veri = None
        self._build_ui()
        self.bind("<Destroy>", self._on_destroy, add="+")

    def _build_ui(self):
        """Kaydırılabilir sayfayı, başlık ve sekme düğmelerini, özet kartlarını ve içerik alanını kurar.
        """
        # Kaydırılabilir sayfa alanı
        self.page_canvas = tk.Canvas(self, bg=RENK["acik_bg"], highlightthickness=0)
        self.vbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.page_canvas.yview)
        self.page_canvas.configure(yscrollcommand=self.vbar.set)

        self.vbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.page_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.icerik = tk.Frame(self.page_canvas, bg=RENK["acik_bg"])
        self.icerik_win = self.page_canvas.create_window((0, 0), window=self.icerik, anchor="nw")

        self.icerik.bind("<Configure>", self._on_icerik_configure)
        self.page_canvas.bind("<Configure>", self._on_canvas_configure)
        self.page_canvas.bind_all("<MouseWheel>", self._on_mousewheel, add="+")
        self.page_canvas.bind_all("<Button-4>", self._on_mousewheel, add="+")
        self.page_canvas.bind_all("<Button-5>", self._on_mousewheel, add="+")
        try:
            self.page_canvas.bind_all("<TouchpadScroll>", self._on_mousewheel, add="+")
        except tk.TclError:
            pass

        # 1. Sayfa başlığı
        ust = tk.Frame(self.icerik, bg=RENK["acik_bg"])
        ust.pack(fill=tk.X, padx=24, pady=(18, 12))

        baslik_kutu = tk.Frame(ust, bg=RENK["acik_bg"])
        baslik_kutu.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Label(
            baslik_kutu,
            text="Gelir & İş Analitiği",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
            anchor="w",
        ).pack(fill=tk.X)

        tk.Label(
            baslik_kutu,
            text="Gelir dağılımı, doluluk eğilimi ve otelcilik performans göstergeleri",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).pack(fill=tk.X, pady=(2, 0))

        sag_bar = tk.Frame(ust, bg=RENK["acik_bg"])
        sag_bar.pack(side=tk.RIGHT, anchor="e")

        # Sekme düğmeleri (Genel Bakış / Gelir Analizi / Doluluk & Performans)
        sekme_cerceve = tk.Frame(
            sag_bar,
            bg=RENK["beyaz"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik"],
            padx=3,
            pady=3,
        )
        sekme_cerceve.pack(side=tk.LEFT)

        for key, etiket in self.GORUNUMLER:
            btn = Buton(
                sekme_cerceve,
                text=etiket,
                command=lambda k=key: self._gorunum_sec(k),
                bg=RENK["beyaz"],
                fg=RENK["metin"],
                activebackground=RENK["yuzey"],
                activeforeground=RENK["marka"],
                relief=tk.FLAT,
                bd=0,
                padx=12,
                pady=6,
                font=FONT_KUCUK_KALIN,
                cursor="hand2",
            )
            btn.pack(side=tk.LEFT, padx=1)
            self.gorunum_butonlari[key] = btn

        buton_olustur(
            sag_bar,
            text="Yenile",
            command=self.yenile,
            stil="ikincil",
            padx=14,
            pady=7,
        ).pack(side=tk.LEFT, padx=(10, 0))

        self._sekme_butonlarini_guncelle()

        # 2. Beş özet kartından oluşan satır
        kpi_row = tk.Frame(self.icerik, bg=RENK["acik_bg"])
        kpi_row.pack(fill=tk.X, padx=24, pady=(0, 14))

        kpi_tanimlar = (
            ("gelir", "TOPLAM AKTİF GELİR", RENK["marka"]),
            ("adr", "ADR (ORT. GECELİK)", RENK["marka_yumusak"]),
            ("doluluk_30", "30 GÜNLÜK ORT. DOLULUK", RENK["bronz"]),
            ("onay", "ONAY / İPTAL ORANI", RENK["musait"]),
            ("konaklama", "ORT. KONAKLAMA / TİP", RENK["panel_bg"]),
        )
        for idx, (anahtar, baslik, renk) in enumerate(kpi_tanimlar):
            kart, lbl = kart_olustur(kpi_row, baslik, "-", renk)
            kart.configure(padx=14, pady=12)
            lbl.configure(font=(FONT_AILE, 17, "bold"))
            alt_lbl = tk.Label(
                kart,
                text="",
                bg=RENK["beyaz"],
                fg=RENK["ikincil"],
                font=FONT_KUCUK,
                anchor="w",
            )
            alt_lbl.pack(fill=tk.X, pady=(3, 0))
            kart.grid(
                row=0,
                column=idx,
                sticky="nsew",
                padx=(0 if idx == 0 else 5, 0 if idx == 4 else 5),
            )
            kpi_row.grid_columnconfigure(idx, weight=1, uniform="kpi_sutun")
            self.kartlar[anahtar] = lbl
            self.kart_altlar[anahtar] = alt_lbl

        # 3. Görünüm içerik alanı (seçili sekmeye göre doldurulur)
        self.govde = tk.Frame(self.icerik, bg=RENK["acik_bg"])
        self.govde.pack(fill=tk.BOTH, expand=True, padx=24, pady=(0, 22))

    # ----- Kaydırma & Temizlik -----

    def _on_icerik_configure(self, _event=None):
        try:
            if self.page_canvas.winfo_exists():
                self.page_canvas.configure(scrollregion=self.page_canvas.bbox("all"))
        except tk.TclError:
            pass

    def _on_canvas_configure(self, event):
        try:
            if self.page_canvas.winfo_exists():
                self.page_canvas.itemconfigure(self.icerik_win, width=event.width)
        except tk.TclError:
            pass

    def _on_mousewheel(self, event):
        """Fare tekerleğiyle sayfayı kaydırır (yalnızca bu sayfa açıkken)."""
        if getattr(self.app, "aktif_sayfa_adi", None) != "admin":
            return
        sayfalar = getattr(self.app, "sayfalar", None)
        admin_sayfasi = sayfalar.get("admin") if isinstance(sayfalar, dict) else None
        if getattr(admin_sayfasi, "aktif_sayfa", None) != "istatistik":
            return
        birim = mousewheel_birimi(event)
        if not birim:
            return
        try:
            if self.page_canvas.winfo_exists():
                canvas_kaydir(self.page_canvas, event)
        except tk.TclError:
            pass

    def _grafikleri_temizle(self):
        """Önceki grafikleri kapatarak belleği boşaltır."""
        for canvas, fig in self._grafik_nesneleri:
            try:
                if fig is not None:
                    fig.clear()
            except Exception:
                pass
            try:
                if canvas is not None:
                    widget = canvas.get_tk_widget()
                    if widget.winfo_exists():
                        widget.destroy()
            except tk.TclError:
                pass
        self._grafik_nesneleri = []

    def _govdeyi_temizle(self):
        self._grafikleri_temizle()
        try:
            if self.govde.winfo_exists():
                for cocuk in self.govde.winfo_children():
                    cocuk.destroy()
        except tk.TclError:
            pass

    def _on_destroy(self, event):
        if event.widget is self:
            self._grafikleri_temizle()

    # ----- Sekme Yönetimi -----

    def _sekme_butonlarini_guncelle(self):
        """Seçili sekmenin düğmesini vurgular, diğerlerini normal gösterir."""
        for key, btn in self.gorunum_butonlari.items():
            aktif = key == self._aktif_gorunum
            if aktif:
                btn.configure(
                    bg=RENK["marka"],
                    fg=RENK["marka_fg"],
                    activebackground=RENK["marka_hover"],
                    activeforeground=RENK["marka_fg"],
                )
                hover_bagla(
                    btn,
                    RENK["marka"],
                    RENK["marka_hover"],
                    normal_fg=RENK["marka_fg"],
                    hover_fg=RENK["marka_fg"],
                )
            else:
                btn.configure(
                    bg=RENK["beyaz"],
                    fg=RENK["metin"],
                    activebackground=RENK["yuzey"],
                    activeforeground=RENK["marka"],
                )
                hover_bagla(
                    btn,
                    RENK["beyaz"],
                    RENK["yuzey"],
                    normal_fg=RENK["metin"],
                    hover_fg=RENK["marka"],
                )

    def _gorunum_sec(self, gorunum):
        """Seçilen sekmenin grafiklerini çizer."""
        if gorunum == self._aktif_gorunum and self.govde.winfo_children():
            return
        self._aktif_gorunum = gorunum
        self._sekme_butonlarini_guncelle()
        if self._son_veri is None:
            self.yenile()
            return
        self._icerigi_ciz(self._son_veri)
        try:
            if self.page_canvas.winfo_exists():
                self.page_canvas.yview_moveto(0)
                self.after_idle(self._on_icerik_configure)
        except tk.TclError:
            pass

    # ----- Veri Hesaplama -----

    def _metrikleri_hesapla(self):
        """Kartlar ve grafikler için gereken bütün değerleri tek seferde hesaplar.

        Toplam gelir, aylık ve oda tipine göre gelir, 30 günlük doluluk eğilimi ve oda tipi
        performansı bir sözlükte döndürülür.
        """
        ist = self.app.istatistik
        otel = self.app.otel
        bugun = date.today()

        sayilar = ist.rez_sayilari()
        toplam_gelir = float(ist.toplam_gelir())
        oda_harita = {oda.no: oda for oda in otel.odalar}

        toplam_aktif_gece = 0
        aylik_sayilar = {}
        tip_detay = {}
        for tip in config.ODA_TIPLERI:
            tip_detay[tip] = {
                "aktif_rez": 0,
                "iptal_rez": 0,
                "gece": 0,
                "gelir": 0.0,
            }

        oda_istatistik = {
            oda.no: {
                "oda_no": oda.no,
                "tip": oda.tip,
                "rez_say": 0,
                "gece": 0,
                "gelir": 0.0,
            }
            for oda in otel.odalar
        }

        for rez in otel.rezervasyonlar:
            oda = oda_harita.get(rez.oda_no)
            tip = oda.tip if oda is not None else None
            if tip and tip not in tip_detay:
                tip_detay[tip] = {
                    "aktif_rez": 0,
                    "iptal_rez": 0,
                    "gece": 0,
                    "gelir": 0.0,
                }

            if rez.aktif_mi():
                gece = max(0, int(rez.gece))
                tutar = float(rez.toplam)
                toplam_aktif_gece += gece

                ay_anahtari = rez.giris.strftime("%Y-%m")
                aylik_sayilar[ay_anahtari] = aylik_sayilar.get(ay_anahtari, 0) + 1

                if tip:
                    tip_detay[tip]["aktif_rez"] += 1
                    tip_detay[tip]["gece"] += gece
                    tip_detay[tip]["gelir"] += tutar

                if rez.oda_no in oda_istatistik:
                    oda_istatistik[rez.oda_no]["rez_say"] += 1
                    oda_istatistik[rez.oda_no]["gece"] += gece
                    oda_istatistik[rez.oda_no]["gelir"] += tutar
            else:
                if tip:
                    tip_detay[tip]["iptal_rez"] += 1

        adr = (toplam_gelir / toplam_aktif_gece) if toplam_aktif_gece > 0 else 0.0
        ort_konaklama = (
            (toplam_aktif_gece / sayilar["aktif"]) if sayilar["aktif"] > 0 else 0.0
        )
        onay_orani = (
            (sayilar["aktif"] / sayilar["toplam"] * 100.0)
            if sayilar["toplam"] > 0
            else 0.0
        )

        # 3. kart: bugünden 14 gün öncesi ile 15 gün sonrası arası (30 gün) ortalama doluluk
        kpi_doluluklar = [
            ist.doluluk_orani(bugun + timedelta(days=offset))
            for offset in range(-14, 16)
        ]
        kpi_doluluk_ort = sum(kpi_doluluklar) / len(kpi_doluluklar)
        bugun_doluluk = ist.doluluk_orani(bugun)

        # C grafiği: bugünden 7 gün öncesi ile 22 gün sonrası arası (30 gün) doluluk eğilimi
        doluluk_serisi = []
        for offset in range(-7, 23):
            gun = bugun + timedelta(days=offset)
            doluluk_serisi.append((gun, ist.doluluk_orani(gun)))

        pop_tip = ist.en_populer_oda_tipi() or "-"
        pop_oda = ist.en_cok_rezerve_oda()

        oda_performans = sorted(
            oda_istatistik.values(),
            key=lambda x: (-x["gelir"], -x["gece"], -x["rez_say"], x["oda_no"]),
        )

        return {
            "toplam_gelir": toplam_gelir,
            "sayilar": sayilar,
            "toplam_aktif_gece": toplam_aktif_gece,
            "adr": adr,
            "ort_konaklama": ort_konaklama,
            "onay_orani": onay_orani,
            "kpi_doluluk_ort": kpi_doluluk_ort,
            "bugun_doluluk": bugun_doluluk,
            "oda_sayisi": len(otel.odalar),
            "pop_tip": pop_tip,
            "pop_oda": pop_oda,
            "aylik_gelir": ist.aylik_gelir(),
            "aylik_sayilar": aylik_sayilar,
            "tip_gelir": ist.tipe_gore_gelir(),
            "tip_detay": tip_detay,
            "doluluk_serisi": doluluk_serisi,
            "oda_performans": oda_performans,
        }

    def _kpi_guncelle(self, veri):
        """Üstteki özet kartlarının değerlerini ve alt bilgilerini yazar."""
        sayilar = veri["sayilar"]
        self.kartlar["gelir"].config(text=para_formatla(veri["toplam_gelir"]))
        self.kart_altlar["gelir"].config(
            text=f"{sayilar['aktif']} aktif rezervasyon"
        )

        self.kartlar["adr"].config(text=_kisa_para(veri["adr"]))
        self.kart_altlar["adr"].config(
            text=f"{veri['toplam_aktif_gece']} toplam oda gecesi"
        )

        self.kartlar["doluluk_30"].config(text=f"%{veri['kpi_doluluk_ort']:.1f}")
        self.kart_altlar["doluluk_30"].config(
            text=f"Bugün: %{veri['bugun_doluluk']:.1f} ({veri['oda_sayisi']} oda)"
        )

        self.kartlar["onay"].config(text=f"%{veri['onay_orani']:.1f}")
        self.kart_altlar["onay"].config(
            text=f"{sayilar['aktif']}/{sayilar['toplam']} aktif  •  {sayilar['iptal']} iptal"
        )

        self.kartlar["konaklama"].config(text=f"{veri['ort_konaklama']:.1f} Gece")
        pop_oda_ek = f" • Oda {veri['pop_oda']}" if veri["pop_oda"] else ""
        self.kart_altlar["konaklama"].config(
            text=f"Popüler: {veri['pop_tip']}{pop_oda_ek}"
        )

    # ----- Kart & Grafik Çerçeve Yardımcıları -----

    def _grafik_karti_olustur(self, ebeveyn, baslik, alt_bilgi="", yukseklik=290):
        """Başlıklı bir grafik kartı oluşturur; (kart, grafik alanı) döndürür."""
        kart = kart_cerceve(ebeveyn, padx=18, pady=14)

        baslik_satir = tk.Frame(kart, bg=RENK["beyaz"])
        baslik_satir.pack(fill=tk.X, pady=(0, 8))

        tk.Label(
            baslik_satir,
            text=baslik,
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(side=tk.LEFT)

        if alt_bilgi:
            tk.Label(
                baslik_satir,
                text=alt_bilgi,
                bg=RENK["beyaz"],
                fg=RENK["ikincil"],
                font=FONT_KUCUK,
                anchor="e",
            ).pack(side=tk.RIGHT)

        alan = tk.Frame(kart, bg=RENK["beyaz"], height=yukseklik)
        alan.pack(fill=tk.BOTH, expand=True)
        alan.pack_propagate(False)
        return kart, alan

    def _kanvas_bagla(self, alan, fig):
        canvas = FigureCanvasTkAgg(fig, master=alan)
        widget = canvas.get_tk_widget()
        widget.configure(bg=RENK["beyaz"], highlightthickness=0, bd=0)
        widget.pack(fill=tk.BOTH, expand=True)
        canvas.draw()
        self._grafik_nesneleri.append((canvas, fig))

    @staticmethod
    def _eksen_bicimlendir(ax, izgara_ekseni="y"):
        """Grafik eksenlerini sitenin renklerine ve sade görünümüne uyarlar."""
        ax.set_facecolor(RENK["beyaz"])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(RENK["kenarlik"])
        ax.spines["bottom"].set_color(RENK["kenarlik_koyu"])
        ax.tick_params(colors=RENK["ikincil"], labelsize=8.5, length=3)
        ax.set_axisbelow(True)
        if izgara_ekseni == "y":
            ax.yaxis.grid(True, color=RENK["kenarlik"], linestyle="-", linewidth=0.7)
            ax.xaxis.grid(False)
        elif izgara_ekseni == "x":
            ax.xaxis.grid(True, color=RENK["kenarlik"], linestyle="-", linewidth=0.7)
            ax.yaxis.grid(False)

    @staticmethod
    def _bos_grafik_ciz(ax, mesaj="Görüntülenecek veri bulunmuyor"):
        """Gösterilecek veri yoksa grafiğin yerine bilgi mesajı yazar."""
        ax.set_facecolor(RENK["beyaz"])
        ax.axis("off")
        ax.text(
            0.5,
            0.5,
            mesaj,
            ha="center",
            va="center",
            fontsize=10,
            color=RENK["ikincil"],
            transform=ax.transAxes,
        )

    def _fallback_kutu_ciz(self, alan, baslik_ozet, satirlar):
        """matplotlib yoksa grafik verisini satır satır listeleyen sade bir kutu gösterir."""
        kutu = tk.Frame(
            alan,
            bg=RENK["yuzey"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik"],
            padx=16,
            pady=14,
        )
        kutu.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            kutu,
            text="Grafik motoru (matplotlib) bu ortamda etkin değil.",
            bg=RENK["yuzey"],
            fg=RENK["metin"],
            font=FONT_KUCUK_KALIN,
            anchor="w",
        ).pack(fill=tk.X)

        tk.Label(
            kutu,
            text=baslik_ozet,
            bg=RENK["yuzey"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).pack(fill=tk.X, pady=(2, 10))

        for etiket, deger in satirlar[:6]:
            satir = tk.Frame(kutu, bg=RENK["yuzey"])
            satir.pack(fill=tk.X, pady=2)
            tk.Label(
                satir,
                text=etiket,
                bg=RENK["yuzey"],
                fg=RENK["metin"],
                font=FONT_KUCUK,
                anchor="w",
            ).pack(side=tk.LEFT)
            tk.Label(
                satir,
                text=deger,
                bg=RENK["yuzey"],
                fg=RENK["marka"],
                font=FONT_KUCUK_KALIN,
                anchor="e",
            ).pack(side=tk.RIGHT)

    # ----- Dört matplotlib grafiği -----

    def _grafik_a_aylik_gelir(self, alan, veri, yukseklik_inc=2.95):
        """Son 12 ayın gelirini sütun grafiği olarak çizer."""
        aylik = list(veri["aylik_gelir"].items())
        if len(aylik) > 12:
            aylik = aylik[-12:]

        if not MATPLOTLIB_HAZIR:
            ozet_satirlar = [(_ay_etiketi(k), para_formatla(v)) for k, v in aylik] or [
                ("Durum", "Görüntülenecek veri bulunmuyor")
            ]
            self._fallback_kutu_ciz(alan, "Aylık gelir özeti:", ozet_satirlar)
            return

        fig = Figure(figsize=(5.5, yukseklik_inc), dpi=96, facecolor=RENK["beyaz"])
        ax = fig.add_subplot(111)

        if not aylik or sum(v for _, v in aylik) <= 0:
            self._bos_grafik_ciz(ax, "Görüntülenecek aylık gelir verisi bulunmuyor")
            fig.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.05)
            self._kanvas_bagla(alan, fig)
            return

        etiketler = [_ay_etiketi(k) for k, _ in aylik]
        degerler = [float(v) for _, v in aylik]
        x = list(range(len(etiketler)))
        max_v = max(degerler) or 1.0

        self._eksen_bicimlendir(ax, "y")
        ax.bar(x, degerler, width=0.52, color=RENK["marka"], zorder=3)
        if len(x) > 1:
            ax.plot(
                x,
                degerler,
                color=RENK["bronz"],
                linewidth=2.0,
                marker="o",
                markersize=5.5,
                markerfacecolor=RENK["beyaz"],
                markeredgecolor=RENK["bronz"],
                markeredgewidth=1.8,
                zorder=4,
            )
        else:
            ax.plot(
                x,
                degerler,
                color=RENK["bronz"],
                marker="o",
                markersize=6.0,
                markerfacecolor=RENK["beyaz"],
                markeredgecolor=RENK["bronz"],
                markeredgewidth=1.8,
                zorder=4,
            )

        for xi, val in zip(x, degerler):
            ax.text(
                xi,
                val + max_v * 0.035,
                _kisa_para(val),
                ha="center",
                va="bottom",
                fontsize=8,
                fontweight="bold",
                color=RENK["metin"],
            )

        ax.set_xticks(x)
        ax.set_xticklabels(etiketler, fontsize=8.5, color=RENK["metin"])
        ax.set_ylim(0, max_v * 1.22)
        ax.yaxis.set_major_formatter(
            lambda val, _pos: f"{int(val):,}".replace(",", ".") + " ₺"
        )

        fig.subplots_adjust(left=0.15, right=0.97, top=0.92, bottom=0.14)
        self._kanvas_bagla(alan, fig)

    def _grafik_b_tip_donut(self, alan, veri, yukseklik_inc=2.95):
        """Gelirin oda tiplerine dağılımını halka grafik olarak çizer."""
        tip_gelir = veri["tip_gelir"]
        sirali_tipler = [t for t in config.ODA_TIPLERI if tip_gelir.get(t, 0) > 0]
        for t, val in tip_gelir.items():
            if t not in sirali_tipler and val > 0:
                sirali_tipler.append(t)

        degerler = [float(tip_gelir[t]) for t in sirali_tipler]
        toplam = sum(degerler)

        if not MATPLOTLIB_HAZIR:
            ozet_satirlar = [
                (
                    t,
                    f"%{(tip_gelir[t] / toplam * 100):.1f}  •  {para_formatla(tip_gelir[t])}",
                )
                for t in sirali_tipler
            ] or [("Durum", "Görüntülenecek veri bulunmuyor")]
            self._fallback_kutu_ciz(alan, "Oda tipine göre gelir dağılımı:", ozet_satirlar)
            return

        fig = Figure(figsize=(5.5, yukseklik_inc), dpi=96, facecolor=RENK["beyaz"])
        ax = fig.add_subplot(111)

        if not degerler or toplam <= 0:
            self._bos_grafik_ciz(ax, "Görüntülenecek oda tipi geliri bulunmuyor")
            fig.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.05)
            self._kanvas_bagla(alan, fig)
            return

        palet = _grafik_paleti()
        renkler = [palet[i % len(palet)] for i in range(len(degerler))]
        wedges, _ = ax.pie(
            degerler,
            startangle=90,
            counterclock=False,
            colors=renkler,
            wedgeprops={"width": 0.40, "edgecolor": RENK["beyaz"], "linewidth": 2},
        )
        ax.set_aspect("equal")

        ax.text(
            0,
            0.09,
            "Toplam",
            ha="center",
            va="center",
            fontsize=8.5,
            color=RENK["ikincil"],
        )
        ax.text(
            0,
            -0.11,
            _kisa_para(toplam),
            ha="center",
            va="center",
            fontsize=10.5,
            fontweight="bold",
            color=RENK["metin"],
        )

        legend_etiketleri = [
            f"{t}  %{(v / toplam * 100):.1f} ({_kisa_para(v)})"
            for t, v in zip(sirali_tipler, degerler)
        ]
        ax.legend(
            wedges,
            legend_etiketleri,
            loc="center left",
            bbox_to_anchor=(0.94, 0.5),
            frameon=False,
            fontsize=8.3,
            labelcolor=RENK["metin"],
            handlelength=1.1,
            handletextpad=0.6,
        )

        fig.subplots_adjust(left=0.02, right=0.56, top=0.95, bottom=0.05)
        self._kanvas_bagla(alan, fig)

    def _grafik_c_doluluk_egilimi(self, alan, veri, yukseklik_inc=2.95, genis=False):
        """30 günlük doluluk oranını, ortalama ve bugün çizgileriyle birlikte çizer."""
        serisi = veri["doluluk_serisi"]
        oranlar = [oran for _, oran in serisi]
        ort = sum(oranlar) / len(oranlar) if oranlar else 0.0

        if not MATPLOTLIB_HAZIR:
            if veri["oda_sayisi"] == 0:
                satirlar = [("Durum", "Tanımlı oda bulunmuyor")]
            else:
                satirlar = [
                    ("Ortalama Doluluk (30G)", f"%{ort:.1f}"),
                    ("En Yüksek Doluluk", f"%{max(oranlar):.1f}"),
                    ("En Düşük Doluluk", f"%{min(oranlar):.1f}"),
                    ("Bugün Doluluk", f"%{veri['bugun_doluluk']:.1f}"),
                ]
            self._fallback_kutu_ciz(alan, "30 günlük doluluk özeti:", satirlar)
            return

        fig_w = 10.6 if genis else 5.5
        fig = Figure(figsize=(fig_w, yukseklik_inc), dpi=96, facecolor=RENK["beyaz"])
        ax = fig.add_subplot(111)

        if veri["oda_sayisi"] == 0 or not serisi:
            self._bos_grafik_ciz(ax, "Doluluk eğilimi için tanımlı oda bulunmuyor")
            fig.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.05)
            self._kanvas_bagla(alan, fig)
            return

        x = list(range(len(serisi)))
        y = oranlar

        self._eksen_bicimlendir(ax, "y")
        ax.plot(x, y, color=RENK["marka"], linewidth=2.0, zorder=3)
        ax.fill_between(x, y, 0, color=RENK["marka"], alpha=0.12, zorder=2)

        # Ortalama kesik bronz çizgisi
        ax.axhline(
            ort,
            color=RENK["bronz"],
            linestyle="--",
            linewidth=1.3,
            zorder=2,
        )
        ax.text(
            len(x) - 1,
            min(100.0, ort + 3.5),
            f"Ort: %{ort:.1f}",
            ha="right",
            va="bottom",
            fontsize=8.2,
            fontweight="bold",
            color=RENK["bronz"],
        )

        # Bugün dikey referans çizgisi (indeks 7 = bugun)
        bugun_idx = 7
        ax.axvline(
            bugun_idx,
            color=RENK["mor"],
            linestyle=":",
            linewidth=1.2,
            zorder=2,
        )
        ax.text(
            bugun_idx + 0.35,
            97,
            "Bugün",
            ha="left",
            va="top",
            fontsize=8,
            fontweight="bold",
            color=RENK["mor"],
        )

        tick_indeksleri = [0, 7, 14, 21, 29]
        ax.set_xticks(tick_indeksleri)
        ax.set_xticklabels(
            [_gun_etiketi(serisi[i][0]) for i in tick_indeksleri],
            fontsize=8.3,
            color=RENK["metin"],
        )
        ax.set_xlim(0, len(x) - 1)
        ax.set_ylim(0, 105)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.set_yticklabels(["%0", "%25", "%50", "%75", "%100"])

        fig.subplots_adjust(
            left=0.07 if genis else 0.11,
            right=0.97,
            top=0.92,
            bottom=0.14,
        )
        self._kanvas_bagla(alan, fig)

    def _grafik_d_tip_performans(self, alan, veri, yukseklik_inc=2.95):
        """Oda tiplerini rezervasyon sayısı ve gelire göre yatay çubuklarla karşılaştırır."""
        tip_detay = veri["tip_detay"]
        tipler = list(config.ODA_TIPLERI)
        for t in tip_detay:
            if t not in tipler:
                tipler.append(t)

        toplam_kayit = sum(
            tip_detay[t]["aktif_rez"] + tip_detay[t]["iptal_rez"] for t in tipler
        )

        if not MATPLOTLIB_HAZIR:
            satirlar = [
                (
                    t,
                    f"{tip_detay[t]['aktif_rez']} aktif / {tip_detay[t]['iptal_rez']} iptal",
                )
                for t in tipler
            ]
            self._fallback_kutu_ciz(alan, "Oda tipi rezervasyon durumu:", satirlar)
            return

        fig = Figure(figsize=(5.5, yukseklik_inc), dpi=96, facecolor=RENK["beyaz"])
        ax = fig.add_subplot(111)

        if toplam_kayit == 0:
            self._bos_grafik_ciz(ax, "Henüz rezervasyon kaydı bulunmuyor")
            fig.subplots_adjust(left=0.05, right=0.95, top=0.95, bottom=0.05)
            self._kanvas_bagla(alan, fig)
            return

        # Üstten alta doğru config.ODA_TIPLERI sırası için listeyi ters çeviriyoruz
        tipler_ters = list(reversed(tipler))
        y = list(range(len(tipler_ters)))
        aktifler = [tip_detay[t]["aktif_rez"] for t in tipler_ters]
        iptaller = [tip_detay[t]["iptal_rez"] for t in tipler_ters]
        max_say = max(max(aktifler), max(iptaller), 1)

        self._eksen_bicimlendir(ax, "x")
        bar_h = 0.34
        ax.barh(
            [yi + 0.18 for yi in y],
            aktifler,
            height=bar_h,
            color=RENK["marka"],
            label="Aktif",
            zorder=3,
        )
        ax.barh(
            [yi - 0.18 for yi in y],
            iptaller,
            height=bar_h,
            color=RENK["dolu"],
            alpha=0.85,
            label="İptal",
            zorder=3,
        )

        offset_x = max_say * 0.025
        for yi, a_say, i_say in zip(y, aktifler, iptaller):
            ax.text(
                a_say + offset_x,
                yi + 0.18,
                str(a_say),
                va="center",
                ha="left",
                fontsize=8,
                fontweight="bold",
                color=RENK["marka"],
            )
            ax.text(
                i_say + offset_x,
                yi - 0.18,
                str(i_say),
                va="center",
                ha="left",
                fontsize=8,
                fontweight="bold",
                color=RENK["dolu"],
            )

        ax.set_yticks(y)
        ax.set_yticklabels(tipler_ters, fontsize=8.5, color=RENK["metin"])
        ax.set_xlim(0, max_say * 1.22)
        if MaxNLocator is not None:
            ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.legend(
            loc="upper right",
            frameon=False,
            ncol=2,
            fontsize=8.3,
            labelcolor=RENK["metin"],
        )

        fig.subplots_adjust(left=0.22, right=0.96, top=0.90, bottom=0.13)
        self._kanvas_bagla(alan, fig)

    # ----- Görünüm Yerleşimleri -----

    def _icerigi_ciz(self, veri):
        self._govdeyi_temizle()
        if self._aktif_gorunum == "genel":
            self._gorunum_genel_ciz(veri)
        elif self._aktif_gorunum == "gelir":
            self._gorunum_gelir_ciz(veri)
        else:
            self._gorunum_doluluk_ciz(veri)

    def _gorunum_genel_ciz(self, veri):
        """Genel Bakış sekmesini (dört grafik) çizer."""
        izgara = tk.Frame(self.govde, bg=RENK["acik_bg"])
        izgara.pack(fill=tk.BOTH, expand=True)
        izgara.grid_columnconfigure(0, weight=1, uniform="genel_col")
        izgara.grid_columnconfigure(1, weight=1, uniform="genel_col")

        kart_a, alan_a = self._grafik_karti_olustur(
            izgara,
            "Aylık Gelir Trendi (₺)",
            alt_bilgi="Aktif rezervasyonlar",
            yukseklik=288,
        )
        kart_a.grid(row=0, column=0, sticky="nsew", padx=(0, 7), pady=(0, 14))
        self._grafik_a_aylik_gelir(alan_a, veri, yukseklik_inc=2.95)

        kart_b, alan_b = self._grafik_karti_olustur(
            izgara,
            "Oda Tipine Göre Gelir Payı (%)",
            alt_bilgi="Tip dağılımı",
            yukseklik=288,
        )
        kart_b.grid(row=0, column=1, sticky="nsew", padx=(7, 0), pady=(0, 14))
        self._grafik_b_tip_donut(alan_b, veri, yukseklik_inc=2.95)

        kart_c, alan_c = self._grafik_karti_olustur(
            izgara,
            "30 Günlük Doluluk Eğilimi (%)",
            alt_bilgi="-7 / +22 gün penceresi",
            yukseklik=288,
        )
        kart_c.grid(row=1, column=0, sticky="nsew", padx=(0, 7), pady=0)
        self._grafik_c_doluluk_egilimi(alan_c, veri, yukseklik_inc=2.95, genis=False)

        kart_d, alan_d = self._grafik_karti_olustur(
            izgara,
            "Oda Tipi Performansı & Rezervasyon Durumu",
            alt_bilgi="Aktif vs. İptal",
            yukseklik=288,
        )
        kart_d.grid(row=1, column=1, sticky="nsew", padx=(7, 0), pady=0)
        self._grafik_d_tip_performans(alan_d, veri, yukseklik_inc=2.95)

    def _gorunum_gelir_ciz(self, veri):
        """Gelir Analizi sekmesini: gelir grafikleri ile oda tipi ve aylık gelir tablolarını çizer.
        """
        ust_izgara = tk.Frame(self.govde, bg=RENK["acik_bg"])
        ust_izgara.pack(fill=tk.X, pady=(0, 14))
        ust_izgara.grid_columnconfigure(0, weight=1, uniform="gelir_ust")
        ust_izgara.grid_columnconfigure(1, weight=1, uniform="gelir_ust")

        kart_a, alan_a = self._grafik_karti_olustur(
            ust_izgara,
            "Aylık Gelir Trendi (₺)",
            alt_bilgi="Dönemsel karşılaştırma",
            yukseklik=320,
        )
        kart_a.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        self._grafik_a_aylik_gelir(alan_a, veri, yukseklik_inc=3.25)

        kart_b, alan_b = self._grafik_karti_olustur(
            ust_izgara,
            "Oda Tipine Göre Gelir Payı (%)",
            alt_bilgi="Gelir kompozisyonu",
            yukseklik=320,
        )
        kart_b.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        self._grafik_b_tip_donut(alan_b, veri, yukseklik_inc=3.25)

        alt_izgara = tk.Frame(self.govde, bg=RENK["acik_bg"])
        alt_izgara.pack(fill=tk.BOTH, expand=True)
        alt_izgara.grid_columnconfigure(0, weight=3, uniform="gelir_alt")
        alt_izgara.grid_columnconfigure(1, weight=2, uniform="gelir_alt")

        # Sol tablo: oda tipine göre gelir ve ortalama gecelik fiyat
        sol_kart = kart_cerceve(alt_izgara, padx=18, pady=16)
        sol_kart.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        tk.Label(
            sol_kart,
            text="Oda Tipine Göre Gelir & ADR",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 10))

        tip_tablo = Tablo(
            sol_kart,
            sutunlar=[
                ("tip", "Oda Tipi"),
                ("rez_say", "Aktif Rez."),
                ("gece", "Gece"),
                ("adr", "ADR"),
                ("gelir", "Toplam Gelir"),
                ("pay", "Pay"),
            ],
            genislikler=[120, 75, 60, 90, 115, 65],
            yukseklik=6,
        )
        tip_tablo.pack(fill=tk.BOTH, expand=True)

        toplam_gelir = veri["toplam_gelir"]
        tip_satirlar = []
        for tip, d in veri["tip_detay"].items():
            rez_say = d["aktif_rez"]
            gece = d["gece"]
            gelir = d["gelir"]
            adr = (gelir / gece) if gece > 0 else 0.0
            pay = (gelir / toplam_gelir * 100.0) if toplam_gelir > 0 else 0.0
            tip_satirlar.append(
                (
                    tip,
                    (
                        tip,
                        str(rez_say),
                        str(gece),
                        _kisa_para(adr),
                        para_formatla(gelir),
                        f"%{pay:.1f}",
                    ),
                )
            )
        tip_tablo.doldur(tip_satirlar)

        # Sağ tablo: Aylık Gelir Dağılımı
        sag_kart = kart_cerceve(alt_izgara, padx=18, pady=16)
        sag_kart.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        tk.Label(
            sag_kart,
            text="Aylık Gelir Dağılımı",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 10))

        ay_tablo = Tablo(
            sag_kart,
            sutunlar=[
                ("ay", "Ay"),
                ("rez_say", "Aktif Rez."),
                ("gelir", "Toplam Gelir"),
                ("pay", "Pay"),
            ],
            genislikler=[100, 80, 115, 65],
            yukseklik=6,
        )
        ay_tablo.pack(fill=tk.BOTH, expand=True)

        ay_satirlar = []
        for ay_anahtari, tutar in veri["aylik_gelir"].items():
            ay_rez = veri["aylik_sayilar"].get(ay_anahtari, 0)
            pay = (tutar / toplam_gelir * 100.0) if toplam_gelir > 0 else 0.0
            ay_satirlar.append(
                (
                    ay_anahtari,
                    (
                        f"{_ay_etiketi(ay_anahtari)} ({ay_anahtari})",
                        str(ay_rez),
                        para_formatla(tutar),
                        f"%{pay:.1f}",
                    ),
                )
            )
        ay_tablo.doldur(ay_satirlar)

    def _gorunum_doluluk_ciz(self, veri):
        """Doluluk & Performans sekmesini çizer."""
        kart_c, alan_c = self._grafik_karti_olustur(
            self.govde,
            "30 Günlük Doluluk Eğilimi (%)",
            alt_bilgi=f"Bugün: %{veri['bugun_doluluk']:.1f}  •  30G Ort: %{veri['kpi_doluluk_ort']:.1f}",
            yukseklik=310,
        )
        kart_c.pack(fill=tk.X, pady=(0, 14))
        self._grafik_c_doluluk_egilimi(alan_c, veri, yukseklik_inc=3.15, genis=True)

        alt_izgara = tk.Frame(self.govde, bg=RENK["acik_bg"])
        alt_izgara.pack(fill=tk.BOTH, expand=True)
        alt_izgara.grid_columnconfigure(0, weight=1, uniform="doluluk_alt")
        alt_izgara.grid_columnconfigure(1, weight=1, uniform="doluluk_alt")

        kart_d, alan_d = self._grafik_karti_olustur(
            alt_izgara,
            "Oda Tipi Performansı & Rezervasyon Durumu",
            alt_bilgi="Aktif vs. İptal",
            yukseklik=300,
        )
        kart_d.grid(row=0, column=0, sticky="nsew", padx=(0, 7))
        self._grafik_d_tip_performans(alan_d, veri, yukseklik_inc=3.05)

        oda_kart = kart_cerceve(alt_izgara, padx=18, pady=16)
        oda_kart.grid(row=0, column=1, sticky="nsew", padx=(7, 0))
        tk.Label(
            oda_kart,
            text="Oda Bazlı Performans (En Çok Tercih Edilenler)",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(fill=tk.X, pady=(0, 10))

        oda_tablo = Tablo(
            oda_kart,
            sutunlar=[
                ("oda", "Oda"),
                ("tip", "Tip"),
                ("rez_say", "Aktif Rez."),
                ("gece", "Gece"),
                ("gelir", "Toplam Gelir"),
            ],
            genislikler=[65, 115, 80, 65, 115],
            yukseklik=8,
        )
        oda_tablo.pack(fill=tk.BOTH, expand=True)

        oda_satirlar = [
            (
                f"oda_{satir['oda_no']}",
                (
                    f"Oda {satir['oda_no']}",
                    satir["tip"],
                    str(satir["rez_say"]),
                    str(satir["gece"]),
                    para_formatla(satir["gelir"]),
                ),
            )
            for satir in veri["oda_performans"]
        ]
        oda_tablo.doldur(oda_satirlar)

    # ----- Yenile -----

    def yenile(self):
        """Değerleri yeniden hesaplar, kartları ve açık sekmeyi günceller."""
        veri = self._metrikleri_hesapla()
        self._son_veri = veri
        self._kpi_guncelle(veri)
        self._icerigi_ciz(veri)
        try:
            if self.page_canvas.winfo_exists():
                self.after_idle(self._on_icerik_configure)
        except tk.TclError:
            pass
