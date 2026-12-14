"""Tüm sayfaların ortak kullandığı tasarım sistemi ve yardımcı bileşenler.

Renk paleti (gündüz/gece), yazı tipleri, buton/girdi/kart oluşturucuları, Tablo,
TakvimSecici, para ve tarih biçimlendirme ile oda görseli yükleme burada bulunur.
"""

import calendar
import os
import sys
import tkinter as tk
from datetime import date
from tkinter import font as tkfont
from tkinter import ttk

import config
from ui.ceviriler import (
    USD_KURU,
    aktif_dil,
    ay_adlari,
    dil_uygula,
    durum_metni,
    gun_kisa_adlari,
    oda_tipi_metni,
    t,
    tarih_uzun_formatla,
)

# Minimalist Lüks Butik Otel Tasarım Sistemi (Sıcak Taş + Derin Zümrüt + Sıcak Bronz)
ACIK_TEMA = {
    # Ana zemin ve yüzeyler
    "beyaz": "#FFFFFF",
    "acik_bg": "#F7F7F5",       # Sıcak taş / kırık beyaz sayfa zemini
    "yuzey": "#F3F4F2",         # İkincil yumuşak yüzey, pill / readonly arka planı
    "yuzey_hover": "#E9ECE9",   # İkincil / çerçevesiz buton, fare üstündeyken
    "kenarlik": "#E5E7EB",      # İnce yumuşak kart ve ayırıcı çizgisi
    "kenarlik_koyu": "#D1D5DB", # Form girdisi ve belirgin çerçeve çizgisi

    # Metin hiyerarşisi
    "metin": "#18181B",         # Derin antrasit ana metin
    "ikincil": "#6B7280",       # Yumuşak gri açıklama / etiket metni
    "silik": "#9CA3AF",         # İnce alt bilgi metni

    # Marka vurgu renkleri (Gündüz: Derin Zümrüt birincil + Logo Sarısı/Bronz vurgu)
    "marka": "#1B4332",         # Ana vurgu rengi (birincil butonlar, aktif sekmeler)
    "marka_hover": "#143326",   # Ana vurgu rengi, fare üstündeyken
    "marka_fg": "#FFFFFF",      # Birincil vurgu üzerindeki metin rengi
    "marka_fg_ikincil": "#E5E7EB",
    "marka_disabled_fg": "#D1D5DB",
    "marka_acik": "#ECFDF5",    # Çok açık zümrüt (aktif menü/rozet arka planı)
    "marka_kenar": "#A7F3D0",   # Kullanıcı sohbet balonu kenarlığı
    "marka_yumusak": "#2D6A4F", # İkincil zümrüt (grafik / ikincil vurgu)
    "bronz": "#B08D57",         # Logo sarısı / sıcak bronz (sınırlı lüks vurgular)
    "bronz_hover": "#967646",
    "bronz_acik": "#C9A978",
    "bronz_bg": "#F8F4EC",

    # İkincil ve bronz buton renkleri (Gündüz: sade beyaz / sıcak bronz)
    "ikincil_btn_bg": "#FFFFFF",
    "ikincil_btn_hover": "#F3F4F2",
    "ikincil_btn_fg": "#18181B",
    "ikincil_btn_border": "#D1D5DB",
    "bronz_btn_bg": "#B08D57",
    "bronz_btn_hover": "#967646",
    "bronz_btn_fg": "#FFFFFF",

    # Koyu yüzeyler (footer, 3D konteyner, koyu başlık barları)
    "koyu_bg": "#141D1A",
    "panel_bg": "#1B2A24",
    "kart_koyu": "#263931",

    # Durum renkleri (yumuşak, göz yormayan tonlar)
    "musait": "#15803D",
    "musait_bg": "#DCFCE7",
    "dolu": "#B91C1C",
    "dolu_hover": "#991B1B",
    "dolu_bg": "#FEE2E2",
    "dolu_acik_hover": "#FECACA",
    "tehlike_bg": "#B91C1C",
    "tehlike_hover": "#991B1B",
    "uyari": "#B45309",
    "uyari_bg": "#FEF3C7",
    "yetersiz": "#6B7280",
    "yetersiz_bg": "#F3F4F6",

    # Geriye dönük uyumluluk anahtarları (ui/sahne3d.py vb.)
    "altin": "#B08D57",
    "altin_parlak": "#C9A978",
    "altin_yazi": "#F5EBD6",
    "mavi": "#2D6A4F",
    "mor": "#4A5D54",
    "tablo_cift": "#FAFAF8",
    "desen_cizgi": "#EBEBE5",
    "desen_nokta": "#DFDBD0",
    "mekanizma_vurgu": "#D5CBB8",
}

# Gece Modu Paleti:
# Karanlıkta yüksek okunabilirlik için birincil (ilgi çeken) butonlar logo sarısına (#D4B06A),
# ikincil renk ve ikincil butonlar/rozetler kapalı yeşile (#1B4332 / #2D6A4F) çevrilir.
KOYU_TEMA = {
    # Ana zemin ve yüzeyler
    "beyaz": "#161F1C",         # Kart, üst bar, yan menü ve form zemini
    "acik_bg": "#0E1412",       # Ana sayfa karanlık zemini
    "yuzey": "#1E2B26",         # İkincil koyu yüzey, tablo başlığı, readonly alan
    "yuzey_hover": "#283932",   # Çerçevesiz buton / satır, fare üstündeyken
    "kenarlik": "#2A3B34",      # Kart ve ayırıcı çizgisi
    "kenarlik_koyu": "#3D544B", # Form girdisi çerçevesi

    # Metin hiyerarşisi
    "metin": "#F3F4F2",         # Yüksek kontrastlı açık ana metin
    "ikincil": "#A7B6AF",       # Okunaklı açık gri-yeşil açıklama metni
    "silik": "#7A8C84",         # Alt bilgi metni

    # Marka vurgu renkleri (Gece: Logo sarısı birincil + Kapalı yeşil ikincil)
    "marka": "#D4B06A",         # Logo sarısı (birincil CTA butonları, aktif sekmeler)
    "marka_hover": "#E2C382",   # Parlak logo sarısı, fare üstündeyken
    "marka_fg": "#141D1A",      # Sarı buton üzerinde yüksek kontrastlı koyu metin
    "marka_fg_ikincil": "#2A3631",
    "marka_disabled_fg": "#6D5E3F",
    "marka_acik": "#1B4332",    # Kapalı yeşil (aktif menü/rozet/seçili satır arka planı)
    "marka_kenar": "#2D6A4F",   # Kapalı yeşil kenarlık
    "marka_yumusak": "#2D6A4F", # İkincil kapalı yeşil vurgu
    "bronz": "#D4B06A",         # Logo yıldızı, yıldız puanları ve lüks etiketler
    "bronz_hover": "#E2C382",   # Kapalı yeşil rozet üstü okunaklı açık sarı
    "bronz_acik": "#E2C382",
    "bronz_bg": "#1B4332",      # Kapalı yeşil ikincil rozet / toplam satırı zemini

    # İkincil ve bronz buton renkleri (Gece: kapalı yeşil + parlak açık metin)
    "ikincil_btn_bg": "#1B4332",
    "ikincil_btn_hover": "#2D6A4F",
    "ikincil_btn_fg": "#F3F4F2",
    "ikincil_btn_border": "#2D6A4F",
    "bronz_btn_bg": "#1B4332",
    "bronz_btn_hover": "#2D6A4F",
    "bronz_btn_fg": "#F3F4F2",

    # Koyu yüzeyler (footer, 3D konteyner, koyu başlık barları)
    "koyu_bg": "#090E0C",
    "panel_bg": "#14201B",
    "kart_koyu": "#22362E",

    # Durum renkleri (koyu zeminlerde yüksek okunabilirlik)
    "musait": "#4ADE80",
    "musait_bg": "#143324",
    "dolu": "#F87171",
    "dolu_hover": "#DC2626",
    "dolu_bg": "#3B1919",
    "dolu_acik_hover": "#4D2020",
    "tehlike_bg": "#B91C1C",
    "tehlike_hover": "#991B1B",
    "uyari": "#FBBF24",
    "uyari_bg": "#362811",
    "yetersiz": "#9CA3AF",
    "yetersiz_bg": "#232C28",

    # Geriye dönük uyumluluk anahtarları (ui/sahne3d.py vb.)
    "altin": "#D4B06A",
    "altin_parlak": "#E2C382",
    "altin_yazi": "#F5EBD6",
    "mavi": "#2D6A4F",
    "mor": "#4A5D54",
    "tablo_cift": "#1C2723",
    "desen_cizgi": "#151F1B",
    "desen_nokta": "#1F2E27",
    "mekanizma_vurgu": "#2B4036",
}

RENK = dict(ACIK_TEMA)
_GECE_MODU = False


def gece_modu_mu():
    """Uygulamanın şu an gece modunda olup olmadığını döndürür."""
    return _GECE_MODU


def tema_uygula(gece_mi):
    """Aktif temayı günceller ve RENK sözlüğünü yeniden oluşturmadan içeriğini değiştirir."""
    global _GECE_MODU
    _GECE_MODU = bool(gece_mi)
    RENK.clear()
    RENK.update(KOYU_TEMA if _GECE_MODU else ACIK_TEMA)
    return _GECE_MODU

if sys.platform.startswith("win"):
    FONT_AILE = "Segoe UI"
    FONT_MONO = "Consolas"
elif sys.platform == "darwin":
    FONT_AILE = "Helvetica Neue"
    FONT_MONO = "Menlo"
else:
    # Linux'ta yaygın olarak kurulu gelen yazı tipleri
    FONT_AILE = "Ubuntu"
    FONT_MONO = "Ubuntu Mono"

FONT_HERO = (FONT_AILE, 26, "bold")
FONT_SAYFA_BASLIK = (FONT_AILE, 17, "bold")
FONT_BASLIK = (FONT_AILE, 13, "bold")
FONT_ALT_BASLIK = (FONT_AILE, 11, "bold")
FONT_NORMAL = (FONT_AILE, 10)
FONT_KALIN = (FONT_AILE, 10, "bold")
FONT_KUCUK = (FONT_AILE, 9)
FONT_KUCUK_KALIN = (FONT_AILE, 9, "bold")
FONT_ETIKET = (FONT_AILE, 8, "bold")
FONT_KPI = (FONT_AILE, 20, "bold")
FONT_MONO_KUCUK = (FONT_MONO, 9)
FONT_MONO_KALIN = (FONT_MONO, 10, "bold")


def stil_ayarla(root):
    """Uygulama genelindeki ttk bileşen stillerini yapılandırır."""
    aktif_aile = FONT_AILE
    try:
        fams = set(tkfont.families(root))
        if aktif_aile not in fams:
            for aday in ("Inter", "Ubuntu", "Cantarell", "Liberation Sans", "DejaVu Sans", "Helvetica"):
                if aday in fams:
                    aktif_aile = aday
                    break
    except tk.TclError:
        pass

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
        rowheight=34,
        font=(aktif_aile, 9),
        borderwidth=0,
    )
    stil.configure(
        "Treeview.Heading",
        background=RENK["yuzey"],
        foreground=RENK["metin"],
        font=(aktif_aile, 9, "bold"),
        relief="flat",
        padding=(10, 9),
    )
    stil.map(
        "Treeview",
        background=[("selected", RENK["marka_acik"])],
        foreground=[("selected", RENK["marka"])],
    )
    stil.map(
        "Treeview.Heading",
        background=[("active", RENK["yuzey_hover"])],
    )

    stil.configure(
        "TCombobox",
        fieldbackground=RENK["beyaz"],
        background=RENK["yuzey"],
        foreground=RENK["metin"],
        arrowcolor=RENK["metin"],
        bordercolor=RENK["kenarlik_koyu"],
        lightcolor=RENK["beyaz"],
        darkcolor=RENK["kenarlik_koyu"],
        font=(aktif_aile, 9),
        padding=5,
    )
    stil.map(
        "TCombobox",
        fieldbackground=[("readonly", RENK["beyaz"]), ("disabled", RENK["yuzey"])],
        foreground=[("readonly", RENK["metin"]), ("disabled", RENK["silik"])],
        selectbackground=[("readonly", RENK["beyaz"])],
        selectforeground=[("readonly", RENK["metin"])],
    )
    try:
        root.option_add("*TCombobox*Listbox.background", RENK["beyaz"])
        root.option_add("*TCombobox*Listbox.foreground", RENK["metin"])
        root.option_add("*TCombobox*Listbox.selectBackground", RENK["marka_acik"])
        root.option_add("*TCombobox*Listbox.selectForeground", RENK["marka"])
    except tk.TclError:
        pass
    stil.configure(
        "Otel.Horizontal.TProgressbar",
        troughcolor=RENK["kenarlik"],
        background=RENK["marka"],
        thickness=12,
        borderwidth=0,
    )
    stil.configure(
        "Vertical.TScrollbar",
        troughcolor=RENK["acik_bg"],
        background=RENK["kenarlik_koyu"],
        arrowcolor=RENK["metin"],
        borderwidth=0,
        arrowsize=12,
    )
    stil.map(
        "Vertical.TScrollbar",
        background=[("active", RENK["ikincil"])],
    )


def hover_bagla(
    widget,
    normal_bg,
    hover_bg,
    normal_fg=None,
    hover_fg=None,
    normal_border=None,
    hover_border=None,
):
    """Fare widget'ın üstüne gelince ve ayrılınca renk değiştirmesini sağlar."""
    widget._hover_cfg = {
        "normal_bg": normal_bg,
        "hover_bg": hover_bg,
        "normal_fg": normal_fg,
        "hover_fg": hover_fg,
        "normal_border": normal_border,
        "hover_border": hover_border,
    }
    if getattr(widget, "_hover_bagli", False):
        return

    def _uygula(giris):
        """Fare üstündeyken ve ayrılınca widget'ın renklerini değiştirir."""
        try:
            if not widget.winfo_exists():
                return
            if "state" in widget.keys() and str(widget.cget("state")) == "disabled":
                return
            cfg = getattr(widget, "_hover_cfg", None)
            if not cfg:
                return
            ayar = {"bg": cfg["hover_bg"] if giris else cfg["normal_bg"]}
            fg_hedef = cfg["hover_fg"] if giris else cfg["normal_fg"]
            if fg_hedef is not None:
                ayar["fg"] = fg_hedef
            border_hedef = cfg["hover_border"] if giris else cfg["normal_border"]
            if border_hedef is not None:
                ayar["highlightbackground"] = border_hedef
            widget.configure(**ayar)
        except tk.TclError:
            pass

    widget.bind("<Enter>", lambda _e: _uygula(True), add="+")
    widget.bind("<Leave>", lambda _e: _uygula(False), add="+")
    widget._hover_bagli = True


class EtiketButon(tk.Label):
    """Renkleri macOS'ta da gösteren buton.

    macOS'ta tk.Button 'bg' rengini yok sayar ve gri sistem butonu çizer.
    Bu sınıf tk.Label'dan türer (Label renkleri her sistemde gösterir) ve
    tk.Button gibi kullanılır: command, state, config(...), invoke().
    """

    def __init__(self, ebeveyn=None, cnf=None, **kw):
        """Label'ı butona çevirir: tıklama, basılı görünüm ve klavye olaylarını bağlar."""
        kw = {**(cnf or {}), **kw}
        self._komut = kw.pop("command", None)
        super().__init__(ebeveyn, **kw)
        self._basili = False
        self._normal_bg = None
        self.bind("<ButtonPress-1>", self._bas, add="+")
        self.bind("<ButtonRelease-1>", self._birak, add="+")
        self.bind("<Enter>", self._uzerine_gel, add="+")
        self.bind("<Leave>", self._ayril, add="+")

    def configure(self, cnf=None, **kw):
        """tk.Button gibi command ve state ayarlarını da kabul eden configure."""
        if isinstance(cnf, dict):           # btn.config({...}) ve btn["command"] = ...
            kw = {**cnf, **kw}
            cnf = None
        if "command" in kw:
            self._komut = kw.pop("command")
            if cnf is None and not kw:
                return None
        return super().configure(cnf, **kw)

    config = configure

    def cget(self, key):
        """command istenirse saklanan fonksiyonu, diğerlerinde Label değerini döndürür."""
        if key == "command":
            return self._komut
        return super().cget(key)

    __getitem__ = cget

    def keys(self):
        return super().keys() + ["command"]

    def _aktif_mi(self):
        return str(super().cget("state")) != "disabled"

    def invoke(self):
        """Buton etkinse bağlı komutu çalıştırır (tk.Button.invoke ile aynı davranış)."""
        if self._aktif_mi() and self._komut is not None:
            return self._komut()
        return None

    def _bas(self, _event):
        self._basili = self._aktif_mi()

    def _birak(self, event):
        if not self._basili:
            return
        self._basili = False
        # Fare butonun üstündeyken bırakıldıysa tıklama sayılır (tk.Button gibi).
        if 0 <= event.x < self.winfo_width() and 0 <= event.y < self.winfo_height():
            self.invoke()

    def _uzerine_gel(self, _event):
        # hover_bagla kullanılmışsa renkleri o yönetir; değilse activebackground'u göster.
        if getattr(self, "_hover_bagli", False) or not self._aktif_mi():
            return
        aktif_bg = super().cget("activebackground")
        if aktif_bg:
            self._normal_bg = super().cget("bg")
            super().configure(bg=aktif_bg)

    def _ayril(self, _event):
        if self._normal_bg is not None:
            try:
                super().configure(bg=self._normal_bg)
            except tk.TclError:
                pass
            self._normal_bg = None


# macOS'ta renkli Label tabanlı buton, diğer sistemlerde normal tk.Button.
Buton = EtiketButon if sys.platform == "darwin" else tk.Button


def buton_olustur(ebeveyn, text, command, stil="birincil", padx=16, pady=8, font=None, bg=None, **kwargs):
    """Sitenin renklerine uygun, fare üstündeyken renk değiştiren buton oluşturur (macOS'ta EtiketButon)."""
    stiller = {
        "birincil": {
            "bg": RENK["marka"],
            "fg": RENK["marka_fg"],
            "hover_bg": RENK["marka_hover"],
            "hover_fg": RENK["marka_fg"],
            "disabledforeground": RENK["marka_disabled_fg"],
        },
        "ikincil": {
            "bg": RENK["ikincil_btn_bg"],
            "fg": RENK["ikincil_btn_fg"],
            "hover_bg": RENK["ikincil_btn_hover"],
            "hover_fg": RENK["ikincil_btn_fg"],
            "highlightthickness": 1,
            "highlightbackground": RENK["ikincil_btn_border"],
            "highlightcolor": RENK["marka"],
            "disabledforeground": RENK["silik"],
        },
        "hayalet": {
            "bg": bg or RENK["beyaz"],
            "fg": RENK["metin"],
            "hover_bg": RENK["yuzey"],
            "hover_fg": RENK["marka"],
            "disabledforeground": RENK["silik"],
        },
        "bronz": {
            "bg": RENK["bronz_btn_bg"],
            "fg": RENK["bronz_btn_fg"],
            "hover_bg": RENK["bronz_btn_hover"],
            "hover_fg": RENK["bronz_btn_fg"],
            "disabledforeground": RENK["silik"],
        },
        "tehlike": {
            "bg": RENK["tehlike_bg"],
            "fg": "#FFFFFF",
            "hover_bg": RENK["tehlike_hover"],
            "hover_fg": "#FFFFFF",
            "disabledforeground": "#FCA5A5",
        },
        "tehlike_acik": {
            "bg": RENK["dolu_bg"],
            "fg": RENK["dolu"],
            "hover_bg": RENK["dolu_acik_hover"],
            "hover_fg": RENK["dolu"],
            "disabledforeground": RENK["silik"],
        },
        "koyu": {
            "bg": RENK["panel_bg"],
            "fg": "#FFFFFF",
            "hover_bg": RENK["kart_koyu"],
            "hover_fg": "#FFFFFF",
            "disabledforeground": "#9CA3AF",
        },
    }
    secilen = stiller.get(stil, stiller["birincil"])
    normal_bg = bg if (bg is not None and stil == "hayalet") else secilen["bg"]
    if bg is not None and stil != "hayalet":
        normal_bg = bg
    normal_fg = secilen["fg"]
    hover_bg = secilen["hover_bg"]
    hover_fg = secilen.get("hover_fg", normal_fg)

    btn_kwargs = {
        "text": text,
        "command": command,
        "bg": normal_bg,
        "fg": normal_fg,
        "activebackground": hover_bg,
        "activeforeground": hover_fg,
        "disabledforeground": secilen.get("disabledforeground", RENK["silik"]),
        "relief": tk.FLAT,
        "bd": 0,
        "cursor": "hand2",
        "padx": padx,
        "pady": pady,
        "font": font or FONT_KUCUK_KALIN,
    }
    for anahtar in ("highlightthickness", "highlightbackground", "highlightcolor"):
        if anahtar in secilen:
            btn_kwargs[anahtar] = secilen[anahtar]
    btn_kwargs.update(kwargs)

    btn = Buton(ebeveyn, **btn_kwargs)
    hover_bagla(btn, normal_bg, hover_bg, normal_fg=normal_fg, hover_fg=hover_fg)
    return btn


def girdi_olustur(ebeveyn, textvariable=None, show="", width=None, font=None, readonly=False, **kwargs):
    """Temiz 1px çerçeveli modern tk.Entry oluşturur."""
    girdi_kwargs = {
        "relief": tk.FLAT,
        "bd": 0,
        "highlightthickness": 1,
        "highlightbackground": RENK["kenarlik_koyu"],
        "highlightcolor": RENK["marka"],
        "bg": RENK["beyaz"],
        "fg": RENK["metin"],
        "insertbackground": RENK["marka"],
        "font": font or FONT_NORMAL,
        "show": show,
    }
    if textvariable is not None:
        girdi_kwargs["textvariable"] = textvariable
    if width is not None:
        girdi_kwargs["width"] = width
    girdi_kwargs.update(kwargs)

    girdi = tk.Entry(ebeveyn, **girdi_kwargs)
    if readonly:
        girdi.configure(state="readonly", readonlybackground=RENK["yuzey"])
    return girdi


def kart_cerceve(ebeveyn, bg=None, padx=20, pady=18, kenar_renk=None, **kwargs):
    """Yumuşak kenarlıklı minimalist beyaz kart çerçevesi oluşturur."""
    frame_kwargs = {
        "bg": bg or RENK["beyaz"],
        "highlightthickness": 1,
        "highlightbackground": kenar_renk or RENK["kenarlik"],
        "padx": padx,
        "pady": pady,
    }
    frame_kwargs.update(kwargs)
    return tk.Frame(ebeveyn, **frame_kwargs)


def touchpad_olayi_mi(event):
    """Tk 9'da macOS trackpad'i <MouseWheel> değil <TouchpadScroll> (tip 39) gönderir."""
    return str(getattr(event, "type", "")) in ("39", "TouchpadScroll")


def touchpad_dy(event):
    """<TouchpadScroll> olayının dikey kaymasını piksel olarak döndürür.

    Tk iki yönü tek sayıya paketler: üst 16 bit yatay, alt 16 bit dikey
    (işaretli). Bu, Tk'nin tk::PreciseScrollDeltas komutunun Python karşılığıdır.
    """
    dy = (getattr(event, "delta", 0) or 0) & 0xFFFF
    if dy >= 0x8000:
        dy -= 0x10000
    return dy


def canvas_piksel_kaydir(canvas, piksel):
    """Canvas'ı piksel cinsinden kaydırır (Tk canvas'ı 'pixels' birimini desteklemez)."""
    bolge = canvas.cget("scrollregion")
    if bolge:
        parcalar = [float(x) for x in canvas.tk.splitlist(bolge)]
        y0, y1 = parcalar[1], parcalar[3]
    else:
        kutu = canvas.bbox("all")
        if not kutu:
            return
        y0, y1 = kutu[1], kutu[3]
    yukseklik = y1 - y0
    if yukseklik <= 0:
        return
    ust, alt = canvas.yview()
    gorunen = alt - ust
    if gorunen >= 1:
        return
    yeni = min(max(ust + piksel / yukseklik, 0.0), 1.0 - gorunen)
    canvas.yview_moveto(yeni)


def canvas_kaydir(canvas, event):
    """Fare tekerleğinde satır satır, dokunmatik yüzeyde parmağı izleyerek piksel piksel kaydırır."""
    if touchpad_olayi_mi(event):
        piksel = -touchpad_dy(event)
        if piksel:
            canvas_piksel_kaydir(canvas, piksel)
        return
    birim = mousewheel_birimi(event)
    if birim:
        canvas.yview_scroll(birim, "units")


def mousewheel_birimi(event):
    """Linux, Windows ve macOS'taki fare tekerleği / dokunmatik yüzey olayını -1, 0 veya 1'e çevirir."""
    if touchpad_olayi_mi(event):
        dy = touchpad_dy(event)
        return -1 if dy > 0 else (1 if dy < 0 else 0)
    if getattr(event, "num", None) == 4:
        return -1
    if getattr(event, "num", None) == 5:
        return 1
    delta = getattr(event, "delta", 0) or 0
    if delta > 0:
        return -1
    if delta < 0:
        return 1
    return 0


def para_formatla(tutar):
    """Tutarı aktif dile ve para birimine göre biçimler ('2.700 ₺' veya '$77.14')."""
    tutar = float(tutar)
    if aktif_dil() == "en":
        usd = round(tutar / USD_KURU, 2)
        if usd.is_integer():
            return f"${int(usd):,}"
        return f"${usd:,.2f}"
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
            self,
            width=genislik,
            height=yukseklik,
            bg=RENK["yuzey"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik"],
        )
        cerceve.pack()
        cerceve.pack_propagate(False)

        self.gorsel_etiketi = tk.Label(
            cerceve,
            bg=RENK["yuzey"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            wraplength=genislik - 40,
        )
        self.gorsel_etiketi.pack(fill="both", expand=True)

        gezinme = tk.Frame(self, bg=bg)
        gezinme.pack(fill="x", pady=(8, 0))

        btn_padx = 12 if kucult == 1 else 8
        btn_pady = 4 if kucult == 1 else 2
        btn_font = FONT_KUCUK_KALIN if kucult == 1 else FONT_ETIKET

        self.geri_buton = buton_olustur(
            gezinme,
            text="‹ Önceki",
            command=self.onceki,
            stil="ikincil",
            padx=btn_padx,
            pady=btn_pady,
            font=btn_font,
        )
        self.geri_buton.pack(side="left")

        self.sayac_etiketi = tk.Label(gezinme, text="", bg=bg, fg=RENK["ikincil"], font=FONT_KUCUK)
        self.sayac_etiketi.pack(side="left", expand=True)

        self.ileri_buton = buton_olustur(
            gezinme,
            text="Sonraki ›",
            command=self.sonraki,
            stil="ikincil",
            padx=btn_padx,
            pady=btn_pady,
            font=btn_font,
        )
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
        """Kenarlıklı çerçeve içinde kaydırma çubuklu bir Treeview oluşturur."""
        super().__init__(
            ebeveyn,
            bg=RENK["beyaz"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik"],
            bd=0,
            relief=tk.FLAT,
        )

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

        self.tree.tag_configure("tek", background=RENK["beyaz"])
        self.tree.tag_configure("cift", background=RENK["tablo_cift"])
        self.tree.tag_configure("iptal", foreground=RENK["ikincil"])
        self.tree.tag_configure("aktif", foreground=RENK["metin"])

        kaydirma = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=kaydirma.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        kaydirma.pack(side=tk.RIGHT, fill=tk.Y)

    def temizle(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

    def doldur(self, satirlar, etiketler=None):
        """satirlar: [(iid, (deger1, deger2, ...)), ...]"""
        self.temizle()
        for idx, (iid, degerler) in enumerate(satirlar):
            iid_str = str(iid)
            satir_etiketleri = ["tek" if idx % 2 == 0 else "cift"]
            if etiketler:
                ek = etiketler.get(iid_str)
                if ek is None and iid != iid_str:
                    ek = etiketler.get(iid)
                if isinstance(ek, (tuple, list)):
                    satir_etiketleri.extend(ek)
                elif ek:
                    satir_etiketleri.append(ek)
            self.tree.insert("", tk.END, iid=iid_str, values=degerler, tags=tuple(satir_etiketleri))

    def secili_id(self):
        """Seçili satırın string iid değerini döndürür; yoksa None."""
        secim = self.tree.selection()
        return str(secim[0]) if secim else None

    def secili_degerler(self):
        """Seçili satırın değerlerini döndürür; seçim yoksa None."""
        secim = self.tree.selection()
        if not secim:
            return None
        return self.tree.item(secim[0]).get("values")

    def secim_bagla(self, callback):
        self.tree.bind("<<TreeviewSelect>>", lambda _e: callback())


def form_alani(ebeveyn, etiket, satir, varsayilan="", gizli=False, bg=None):
    """Etiket + Entry çifti oluşturur ve Entry widget'ını döndürür."""
    bg = bg or RENK["beyaz"]
    tk.Label(
        ebeveyn,
        text=etiket,
        bg=bg,
        fg=RENK["metin"],
        font=FONT_KUCUK_KALIN,
        anchor="w",
    ).grid(row=satir, column=0, sticky="w", padx=(0, 10), pady=5)

    girdi = girdi_olustur(
        ebeveyn,
        show="*" if gizli else "",
        bg=RENK["beyaz"],
    )
    if varsayilan:
        girdi.insert(0, str(varsayilan))
    girdi.grid(row=satir, column=1, sticky="ew", pady=5, ipady=5)
    ebeveyn.grid_columnconfigure(1, weight=1)
    return girdi


def kart_olustur(ebeveyn, baslik, deger="0", renk=None):
    """Yönetici özet ve istatistik ekranları için özet kartı oluşturur; değer etiketini döndürür."""
    renk = renk or RENK["marka"]
    kart = tk.Frame(
        ebeveyn,
        bg=RENK["beyaz"],
        highlightbackground=RENK["kenarlik"],
        highlightthickness=1,
        padx=18,
        pady=16,
    )
    serit = tk.Frame(kart, bg=renk, height=3)
    serit.pack(fill=tk.X, side=tk.TOP, pady=(0, 10))

    tk.Label(
        kart,
        text=baslik,
        bg=RENK["beyaz"],
        fg=RENK["ikincil"],
        font=FONT_ETIKET,
        anchor="w",
    ).pack(fill=tk.X)

    deger_lbl = tk.Label(
        kart,
        text=str(deger),
        bg=RENK["beyaz"],
        fg=RENK["metin"],
        font=FONT_KPI,
        anchor="w",
    )
    deger_lbl.pack(fill=tk.X, pady=(4, 0))
    return kart, deger_lbl


class TakvimSecici(tk.Toplevel):
    """Tema ve dil destekli açılır tarih seçici takvim penceresi."""

    def __init__(self, ebeveyn, anchor_widget, on_sec, secili_tarih=None, min_tarih=None):
        """Açılır takvim penceresini kurar ve verilen tarih alanının altına yerleştirir."""
        super().__init__(ebeveyn)
        self.on_sec = on_sec
        self.secili_tarih = secili_tarih
        self.min_tarih = min_tarih
        self._bugun = date.today()
        baslangic = secili_tarih or min_tarih or self._bugun
        self.yil = baslangic.year
        self.ay = baslangic.month
        self._kapaniyor = False

        self.overrideredirect(True)
        self.configure(
            bg=RENK["beyaz"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik_koyu"],
        )
        try:
            self.attributes("-topmost", True)
        except tk.TclError:
            pass

        dis = tk.Frame(self, bg=RENK["beyaz"], padx=12, pady=10)
        dis.pack(fill=tk.BOTH, expand=True)

        # Üst ay/yıl gezinme satırı
        ust = tk.Frame(dis, bg=RENK["beyaz"])
        ust.pack(fill=tk.X, pady=(0, 8))

        btn_prev = buton_olustur(
            ust,
            text="‹",
            command=lambda: self._ay_degistir(-1),
            stil="ikincil",
            padx=8,
            pady=2,
            font=FONT_KALIN,
        )
        btn_prev.pack(side=tk.LEFT)

        self.ay_lbl = tk.Label(
            ust,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_KUCUK_KALIN,
        )
        self.ay_lbl.pack(side=tk.LEFT, expand=True)

        btn_next = buton_olustur(
            ust,
            text="›",
            command=lambda: self._ay_degistir(1),
            stil="ikincil",
            padx=8,
            pady=2,
            font=FONT_KALIN,
        )
        btn_next.pack(side=tk.RIGHT)

        # Haftanın günleri başlığı
        baslik_izgara = tk.Frame(dis, bg=RENK["beyaz"])
        baslik_izgara.pack(fill=tk.X, pady=(0, 4))
        for c, gun_ad in enumerate(gun_kisa_adlari()):
            baslik_izgara.grid_columnconfigure(c, weight=1, minsize=34)
            tk.Label(
                baslik_izgara,
                text=gun_ad,
                bg=RENK["beyaz"],
                fg=RENK["ikincil"],
                font=FONT_ETIKET,
                width=4,
            ).grid(row=0, column=c)

        self.gun_izgara = tk.Frame(dis, bg=RENK["beyaz"])
        self.gun_izgara.pack(fill=tk.BOTH, expand=True)
        for c in range(7):
            self.gun_izgara.grid_columnconfigure(c, weight=1, minsize=34)

        self._takvimi_ciz()
        self.update_idletasks()
        self._konumlan(anchor_widget)

        self.bind("<Escape>", lambda _e: self.kapat())
        self.bind("<FocusOut>", self._odak_cikti)
        try:
            self.focus_set()
        except tk.TclError:
            pass

    def _konumlan(self, anchor_widget):
        """Takvimi bağlı olduğu alanın altına, ekrandan taşmayacak şekilde yerleştirir."""
        try:
            ax = anchor_widget.winfo_rootx()
            ay = anchor_widget.winfo_rooty() + anchor_widget.winfo_height() + 4
            w = self.winfo_reqwidth()
            h = self.winfo_reqheight()
            ekran_w = self.winfo_screenwidth()
            ekran_h = self.winfo_screenheight()
            if ax + w > ekran_w - 8:
                ax = max(8, ekran_w - w - 8)
            if ay + h > ekran_h - 8:
                ay = max(8, anchor_widget.winfo_rooty() - h - 4)
            self.geometry(f"+{ax}+{ay}")
        except tk.TclError:
            pass

    def _odak_cikti(self, _event=None):
        """Takvim dışında bir yere tıklanınca takvimi kapatır."""
        if self._kapaniyor:
            return

        def _kontrol():
            if self._kapaniyor:
                return
            try:
                if not self.winfo_exists():
                    return
                odak = self.focus_displayof()
                if odak is None or odak.winfo_toplevel() is not self:
                    self.kapat()
            except tk.TclError:
                pass

        self.after(60, _kontrol)

    def kapat(self):
        """Takvim penceresini güvenli şekilde kapatır (iki kez kapatmayı önler)."""
        if self._kapaniyor:
            return
        self._kapaniyor = True
        try:
            if self.winfo_exists():
                self.destroy()
        except tk.TclError:
            pass

    def _ay_degistir(self, delta):
        """Gösterilen ayı ileri ya da geri alır, gerekirse yılı da değiştirir."""
        yeni_ay = self.ay + delta
        if yeni_ay < 1:
            self.ay = 12
            self.yil -= 1
        elif yeni_ay > 12:
            self.ay = 1
            self.yil += 1
        else:
            self.ay = yeni_ay
        self._takvimi_ciz()

    def _takvimi_ciz(self):
        """Seçili ayın günlerini ızgaraya çizer.

        Bugünden önceki (veya en küçük tarihten önceki) günler seçilemez gösterilir.
        """
        for cocuk in self.gun_izgara.winfo_children():
            cocuk.destroy()

        adlar = ay_adlari()
        self.ay_lbl.config(text=f"{adlar[self.ay]} {self.yil}")

        haftalar = calendar.Calendar(firstweekday=0).monthdatescalendar(self.yil, self.ay)
        for r, hafta in enumerate(haftalar):
            for c, gun in enumerate(hafta):
                ay_ici = gun.month == self.ay
                engelli = (self.min_tarih is not None) and (gun < self.min_tarih)
                secili = (self.secili_tarih is not None) and (gun == self.secili_tarih)
                bugun_mu = gun == self._bugun

                if secili:
                    bg, fg = RENK["marka"], RENK["marka_fg"]
                    hover_bg, hover_fg = RENK["marka_hover"], RENK["marka_fg"]
                elif bugun_mu and not engelli:
                    bg, fg = RENK["marka_acik"], RENK["marka"]
                    hover_bg, hover_fg = RENK["yuzey_hover"], RENK["marka"]
                elif engelli or not ay_ici:
                    bg, fg = RENK["beyaz"], RENK["silik"]
                    hover_bg, hover_fg = RENK["beyaz"], RENK["silik"]
                else:
                    bg, fg = RENK["beyaz"], RENK["metin"]
                    hover_bg, hover_fg = RENK["yuzey"], RENK["marka"]

                btn = Buton(
                    self.gun_izgara,
                    text=str(gun.day),
                    command=(lambda g=gun: self._gun_tiklandi(g)) if not engelli else (lambda: None),
                    bg=bg,
                    fg=fg,
                    activebackground=hover_bg,
                    activeforeground=hover_fg,
                    disabledforeground=RENK["silik"],
                    state=tk.DISABLED if engelli else tk.NORMAL,
                    relief=tk.FLAT,
                    bd=0,
                    width=3,
                    pady=4,
                    font=FONT_KUCUK_KALIN if (secili or bugun_mu) else FONT_KUCUK,
                    cursor="arrow" if engelli else "hand2",
                )
                btn.grid(row=r, column=c, padx=1, pady=1, sticky="nsew")
                if not engelli:
                    hover_bagla(btn, bg, hover_bg, normal_fg=fg, hover_fg=hover_fg)

    def _gun_tiklandi(self, gun):
        on_sec = self.on_sec
        self.kapat()
        if on_sec:
            on_sec(gun)
