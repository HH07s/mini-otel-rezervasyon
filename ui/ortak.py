import os
import tkinter as tk
from tkinter import ttk

import config

# Lüks Butik Otel Tema Renkleri (Royal Gold & Marble uyumlu)
RENK = {
    "koyu_bg": "#0F172A",
    "panel_bg": "#1E293B",
    "kart_koyu": "#334155",
    "altin": "#C9A25B",
    "altin_parlak": "#D4AF5A",
    "altin_yazi": "#FEF3C7",
    "acik_bg": "#F8F6F1",
    "beyaz": "#FFFFFF",
    "kenarlik": "#E2DDD5",
    "metin": "#1E293B",
    "ikincil": "#64748B",
    "musait": "#10B981",
    "musait_bg": "#D1FAE5",
    "dolu": "#DC2626",
    "dolu_bg": "#FEE2E2",
    "yetersiz": "#64748B",
    "yetersiz_bg": "#E2E8F0",
    "mavi": "#0284C7",
    "mor": "#7C3AED",
}

FONT_BASLIK = ("Segoe UI", 14, "bold")
FONT_ALT_BASLIK = ("Segoe UI", 11, "bold")
FONT_NORMAL = ("Segoe UI", 10)
FONT_KALIN = ("Segoe UI", 10, "bold")
FONT_KUCUK = ("Segoe UI", 9)


def stil_ayarla(root):
    """Uygulama genelindeki ttk bileşen stillerini yapılandırır."""
    stil = ttk.Style(root)
    try:
        stil.theme_use("clam")
    except tk.TclError:
        pass

    stil.configure(
        "Treeview",
        background=RENK["beyaz"],
        foreground=RENK["metin"],
        fieldbackground=RENK["beyaz"],
        rowheight=28,
        font=("Segoe UI", 9),
        borderwidth=0,
    )
    stil.configure(
        "Treeview.Heading",
        background=RENK["panel_bg"],
        foreground="#F8FAFC",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        padding=(6, 6),
    )
    stil.map(
        "Treeview",
        background=[("selected", RENK["altin"])],
        foreground=[("selected", "#0F172A")],
    )
    stil.map(
        "Treeview.Heading",
        background=[("active", RENK["kart_koyu"])],
    )

    stil.configure(
        "TCombobox",
        fieldbackground=RENK["beyaz"],
        background=RENK["beyaz"],
        foreground=RENK["metin"],
        padding=4,
    )
    stil.configure(
        "Otel.Horizontal.TProgressbar",
        troughcolor="#E2E8F0",
        background=RENK["altin"],
        thickness=20,
    )


def para_formatla(tutar):
    """Tutarı Türkçe biçimde yazar: 2700 -> '2.700 ₺', 1234.5 -> '1.234,50 ₺'."""
    tutar = float(tutar)
    if tutar.is_integer():
        metin = f"{int(tutar):,}".replace(",", ".")
    else:
        # İngilizce biçimdeki , ve . işaretlerini yer değiştir: 1,234.50 -> 1.234,50
        metin = f"{tutar:,.2f}".replace(",", "#").replace(".", ",").replace("#", ".")
    return f"{metin} ₺"


def oda_gorsel_yollari(oda_tipi):
    """Oda tipine ait görsel dosyalarının mutlak yollarını sırayla döndürür.

    Tanımsız bir oda tipi için boş liste döner; dosyanın gerçekten var olup
    olmadığı burada değil, görsel yüklenirken kontrol edilir.
    """
    onek = config.ODA_GORSEL_ONEKLERI.get(oda_tipi)
    if onek is None:
        return []
    return [
        os.path.join(config.GORSEL_KLASORU, f"{onek}_{sira}.png")
        for sira in range(1, config.TIP_BASINA_GORSEL + 1)
    ]


class OdaGaleri(tk.Frame):
    """Seçilen oda tipinin görsellerini ileri/geri butonlarıyla gösteren galeri.

    Görsel dosyası eksik veya bozuksa program çökmez; o görselin yerine
    "Görsel bulunamadı" yazısı gösterilir.
    """

    def __init__(self, ebeveyn, genislik=400, yukseklik=250, bg=None, kucult=1):
        """kucult: 2 verilirse 400x250 görseller 200x125 olarak gösterilir (Pillow gerekmez)."""
        bg = bg or RENK["beyaz"]
        super().__init__(ebeveyn, bg=bg)
        self._kucult = kucult

        # Tkinter, PhotoImage nesnesine Python tarafında referans tutulmazsa
        # görseli bellekten siler ve ekranda boş alan kalır. Bu yüzden yüklenen
        # görseller tip bazında bu sözlükte saklanır (aynı dosya tekrar okunmaz).
        self._onbellek = {}
        self._gorseller = []
        self._sira = 0

        # Görsel yokken de alanın boyutu değişmesin diye sabit piksel boyutlu çerçeve
        cerceve = tk.Frame(
            self, width=genislik, height=yukseklik, bg=RENK["acik_bg"],
            highlightthickness=1, highlightbackground=RENK["kenarlik"],
        )
        cerceve.pack()
        cerceve.pack_propagate(False)

        self.gorsel_etiketi = tk.Label(
            cerceve, bg=RENK["acik_bg"], fg=RENK["ikincil"], font=FONT_KUCUK, wraplength=genislik - 40
        )
        self.gorsel_etiketi.pack(fill="both", expand=True)

        gezinme = tk.Frame(self, bg=bg)
        gezinme.pack(fill="x", pady=(8, 0))

        buton_stili = dict(
            bg=RENK["panel_bg"], fg="#F8FAFC", activebackground=RENK["kart_koyu"],
            activeforeground="white", disabledforeground="#64748B",
            relief=tk.FLAT, padx=12 if kucult == 1 else 6, pady=4 if kucult == 1 else 1,
            font=("Segoe UI", 9 if kucult == 1 else 8, "bold"), cursor="hand2",
        )
        self.geri_buton = tk.Button(gezinme, text="‹ Önceki", command=self.onceki, **buton_stili)
        self.geri_buton.pack(side="left")

        self.sayac_etiketi = tk.Label(gezinme, text="", bg=bg, fg=RENK["metin"], font=FONT_KUCUK)
        self.sayac_etiketi.pack(side="left", expand=True)

        self.ileri_buton = tk.Button(gezinme, text="Sonraki ›", command=self.sonraki, **buton_stili)
        self.ileri_buton.pack(side="right")

        self.temizle()

    def _gorsel_yukle(self, yol):
        """PNG dosyasını PhotoImage olarak yükler; dosya yoksa veya bozuksa None döner."""
        try:
            gorsel = tk.PhotoImage(file=yol)
        except tk.TclError:
            return None
        # subsample(n): her n pikselden birini alarak görseli n kat küçültür
        return gorsel.subsample(self._kucult) if self._kucult > 1 else gorsel

    def goster(self, oda_tipi):
        """Verilen oda tipinin görsellerini yükler ve ilk görseli gösterir."""
        if oda_tipi not in self._onbellek:
            self._onbellek[oda_tipi] = [
                self._gorsel_yukle(yol) for yol in oda_gorsel_yollari(oda_tipi)
            ]
        self._gorseller = self._onbellek[oda_tipi]
        self._sira = 0
        self._ciz()

    def temizle(self, mesaj="Görselini görmek için listeden bir oda seçin."):
        """Galeriyi boşaltır ve yerine bilgilendirme yazısı gösterir."""
        self._gorseller = []
        self._sira = 0
        self.gorsel_etiketi.config(image="", text=mesaj)
        self.sayac_etiketi.config(text="")
        self.geri_buton.config(state=tk.DISABLED)
        self.ileri_buton.config(state=tk.DISABLED)

    def _ciz(self):
        """Sıradaki görseli, sayaç yazısını ve butonların durumunu günceller."""
        if not self._gorseller:
            self.temizle("Bu oda tipi için görsel tanımlı değil.")
            return

        gorsel = self._gorseller[self._sira]
        if gorsel is None:
            self.gorsel_etiketi.config(image="", text="Görsel bulunamadı.")
        else:
            self.gorsel_etiketi.config(image=gorsel, text="")

        self.sayac_etiketi.config(text=f"{self._sira + 1} / {len(self._gorseller)}")
        durum = tk.NORMAL if len(self._gorseller) > 1 else tk.DISABLED
        self.geri_buton.config(state=durum)
        self.ileri_buton.config(state=durum)

    def sonraki(self):
        """Sonraki görsele geçer; sondaysa başa döner."""
        if self._gorseller:
            self._sira = (self._sira + 1) % len(self._gorseller)
            self._ciz()

    def onceki(self):
        """Önceki görsele geçer; baştaysa sona döner."""
        if self._gorseller:
            self._sira = (self._sira - 1) % len(self._gorseller)
            self._ciz()


class Sayfa(tk.Frame):
    """Tüm ekranların türediği ortak taban sınıf."""

    def __init__(self, ebeveyn, app, **kwargs):
        super().__init__(ebeveyn, **kwargs)
        self.app = app

    def yenile(self):
        """Sayfa öne getirildiğinde verileri tazeler."""
        pass

    def gizlendi(self):
        """Sayfadan çıkıldığında arka plan animasyonlarını durdurmak için kullanılır."""
        pass


class Tablo(tk.Frame):
    """Dikey kaydırma çubuklu, string iid tabanlı güvenli Treeview tablosu."""

    def __init__(self, ebeveyn, sutunlar, genislikler=None, yukseklik=10):
        super().__init__(ebeveyn, bg=RENK["beyaz"], bd=1, relief=tk.SOLID)

        sutun_idleri = [c[0] for c in sutunlar]
        self.tree = ttk.Treeview(
            self,
            columns=sutun_idleri,
            show="headings",
            selectmode="browse",
            height=yukseklik,
        )

        for idx, (cid, baslik) in enumerate(sutunlar):
            self.tree.heading(cid, text=baslik)
            gen = genislikler[idx] if genislikler and idx < len(genislikler) else 100
            anchor = "center" if gen <= 95 else "w"
            self.tree.column(cid, width=gen, minwidth=50, anchor=anchor)

        kaydirma = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=kaydirma.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        kaydirma.pack(side=tk.RIGHT, fill=tk.Y)

    def temizle(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def doldur(self, satirlar):
        """satirlar: [(iid, (deger1, deger2, ...)), ...]"""
        self.temizle()
        for iid, degerler in satirlar:
            self.tree.insert("", tk.END, iid=str(iid), values=degerler)

    def secili_id(self):
        """Seçili satırın string iid değerini döndürür; yoksa None."""
        secim = self.tree.selection()
        return str(secim[0]) if secim else None

    def secili_degerler(self):
        secim = self.tree.selection()
        if not secim:
            return None
        return self.tree.item(secim[0]).get("values")

    def secim_bagla(self, callback):
        self.tree.bind("<<TreeviewSelect>>", lambda _e: callback())


def form_alani(ebeveyn, etiket, satir, varsayilan="", gizli=False, bg=RENK["beyaz"]):
    """Etiket + Entry çifti oluşturur ve Entry widget'ını döndürür."""
    tk.Label(
        ebeveyn,
        text=etiket,
        bg=bg,
        fg=RENK["metin"],
        font=FONT_KUCUK,
        anchor="w",
    ).grid(row=satir, column=0, sticky="w", padx=(0, 8), pady=4)

    girdi = tk.Entry(
        ebeveyn,
        font=FONT_NORMAL,
        bg="#FFFFFF",
        fg=RENK["metin"],
        relief=tk.SOLID,
        bd=1,
        show="*" if gizli else "",
    )
    if varsayilan:
        girdi.insert(0, str(varsayilan))
    girdi.grid(row=satir, column=1, sticky="ew", pady=4, ipady=3)
    ebeveyn.grid_columnconfigure(1, weight=1)
    return girdi


def kart_olustur(ebeveyn, baslik, deger="0", renk=RENK["altin"]):
    """Yönetici özet ve istatistik ekranları için KPI kartı oluşturur; değer Label'ını döner."""
    kart = tk.Frame(
        ebeveyn,
        bg=RENK["beyaz"],
        highlightbackground=RENK["kenarlik"],
        highlightthickness=1,
        padx=14,
        pady=12,
    )
    serit = tk.Frame(kart, bg=renk, height=4)
    serit.pack(fill=tk.X, side=tk.TOP, pady=(0, 8))

    tk.Label(
        kart,
        text=baslik,
        bg=RENK["beyaz"],
        fg=RENK["ikincil"],
        font=("Segoe UI", 9, "bold"),
        anchor="w",
    ).pack(fill=tk.X)

    deger_lbl = tk.Label(
        kart,
        text=str(deger),
        bg=RENK["beyaz"],
        fg=RENK["metin"],
        font=("Segoe UI", 17, "bold"),
        anchor="w",
    )
    deger_lbl.pack(fill=tk.X, pady=(4, 0))
    return kart, deger_lbl
