import math
import tkinter as tk
from tkinter import messagebox

from core.hatalar import OtelHatasi
from ui.ortak import (
    FONT_ETIKET,
    FONT_KUCUK,
    FONT_KUCUK_KALIN,
    FONT_NORMAL,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    buton_olustur,
    girdi_olustur,
    kart_cerceve,
    t,
)


class _YonetimMekanizmaTuvali(tk.Canvas):
    """Yönetici giriş kartını merkez alan, birbirine kenetli mekanik çarklar ve kasa kadranı çizer."""

    YARI_MODUL = 7.0

    # Merkez dişli + sol ve sağ kolda gerçek diş oranlarıyla kenetlenen uydu dişliler
    _DISLI_TANIMLARI = (
        {"ad": "C", "dis": 36, "ebeveyn": None, "aci_deg": 0.0, "kol": 4, "kalinlik": 1.6},
        {"ad": "L1", "dis": 16, "ebeveyn": "C", "aci_deg": 194.0, "kol": 4, "kalinlik": 1.3},
        {"ad": "L2", "dis": 10, "ebeveyn": "L1", "aci_deg": 118.0, "kol": 3, "kalinlik": 1.15},
        {"ad": "L3", "dis": 8, "ebeveyn": "L1", "aci_deg": 248.0, "kol": 3, "kalinlik": 1.15},
        {"ad": "R1", "dis": 18, "ebeveyn": "C", "aci_deg": 14.0, "kol": 4, "kalinlik": 1.3},
        {"ad": "R2", "dis": 11, "ebeveyn": "R1", "aci_deg": 286.0, "kol": 3, "kalinlik": 1.15},
        {"ad": "R3", "dis": 9, "ebeveyn": "R1", "aci_deg": 62.0, "kol": 3, "kalinlik": 1.15},
    )

    def __init__(self, ebeveyn):
        super().__init__(
            ebeveyn,
            bg=RENK["acik_bg"],
            highlightthickness=0,
            bd=0,
        )
        self._genislik = 1280
        self._yukseklik = 760
        self._running = False
        self._anim_id = None
        self._acisal_faz = 0.0

        self._statik_ogeler = []
        self._disliler = []
        self._dis_yaylari = []
        self._dis_cizgileri = []
        self._ic_yaylar = []
        self._karo_ogeleri = []

        self._ogeleri_olustur()
        self.bind("<Configure>", self._boyut_degisti)
        self.bind("<Destroy>", lambda _e: self.durdur(), add="+")

    def _ogeleri_olustur(self):
        """Performans için tüm hareketli Canvas öğelerini başlangıçta bir kez ayırır."""
        kenar_renk = RENK["desen_nokta"]
        ic_renk = RENK["desen_cizgi"]
        vurgu_renk = RENK["mekanizma_vurgu"]

        for tanim in self._DISLI_TANIMLARI:
            poligon = self.create_polygon(
                0, 0, 0, 0, 0, 0,
                fill="",
                outline=kenar_renk,
                width=tanim["kalinlik"],
                joinstyle=tk.MITER,
            )
            ic_cember = self.create_oval(0, 0, 0, 0, outline=ic_renk, width=1)
            gobek = self.create_oval(
                0, 0, 0, 0,
                outline=vurgu_renk if tanim["ad"] == "C" else kenar_renk,
                width=1.2,
            )
            merkez_nokta = self.create_oval(0, 0, 0, 0, fill=vurgu_renk, outline="")
            kollar = [
                self.create_line(0, 0, 0, 0, fill=ic_renk, width=1.1)
                for _ in range(tanim["kol"])
            ]
            self._disliler.append(
                {
                    "tanim": tanim,
                    "poligon": poligon,
                    "ic_cember": ic_cember,
                    "gobek": gobek,
                    "merkez_nokta": merkez_nokta,
                    "kollar": kollar,
                }
            )

        # Dış kasa kadranı (4 yay + 36 radyal işaret)
        for _ in range(4):
            self._dis_yaylari.append(
                self.create_arc(
                    0, 0, 0, 0,
                    start=0,
                    extent=52,
                    style=tk.ARC,
                    outline=vurgu_renk,
                    width=2.0,
                )
            )
        for i in range(36):
            ana_mi = (i % 9) == 0
            self._dis_cizgileri.append(
                (
                    i,
                    ana_mi,
                    self.create_line(
                        0, 0, 0, 0,
                        fill=vurgu_renk if ana_mi else kenar_renk,
                        width=1.6 if ana_mi else 1.0,
                    ),
                )
            )

        # İç kilit halkası (2 ters yönlü yay + 4 kardinal elmas kilit noktası)
        for _ in range(2):
            self._ic_yaylar.append(
                self.create_arc(
                    0, 0, 0, 0,
                    start=0,
                    extent=108,
                    style=tk.ARC,
                    outline=kenar_renk,
                    width=1.4,
                    dash=(6, 4),
                )
            )
        for _ in range(4):
            self._karo_ogeleri.append(
                self.create_polygon(0, 0, 0, 0, 0, 0, 0, 0, fill=vurgu_renk, outline="")
            )

    def _statik_ciz(self):
        """Ekran boyutuna bağlı sabit teknik rehber çizgilerini ve köşe işaretlerini çizer."""
        for oge in self._statik_ogeler:
            self.delete(oge)
        self._statik_ogeler.clear()

        w, h = self._genislik, self._yukseklik
        cx, cy = w / 2.0, h / 2.0
        cizgi = RENK["desen_cizgi"]

        # Merkezden geçen ince teknik artı eksenler
        self._statik_ogeler.append(
            self.create_line(0, cy, w, cy, fill=cizgi, width=1, dash=(4, 8))
        )
        self._statik_ogeler.append(
            self.create_line(cx, 0, cx, h, fill=cizgi, width=1, dash=(4, 8))
        )

        # Dış rehber çemberler
        for r, dsh in ((318.0, (3, 7)), (392.0, (2, 10))):
            self._statik_ogeler.append(
                self.create_oval(
                    cx - r, cy - r, cx + r, cy + r,
                    outline=cizgi,
                    width=1,
                    dash=dsh,
                )
            )

        # Köşe L-nişangah işaretleri
        pay = 28.0
        uz = 18.0
        koseler = (
            ((pay, pay + uz), (pay, pay), (pay + uz, pay)),
            ((w - pay - uz, pay), (w - pay, pay), (w - pay, pay + uz)),
            ((pay, h - pay - uz), (pay, h - pay), (pay + uz, h - pay)),
            ((w - pay - uz, h - pay), (w - pay, h - pay), (w - pay, h - pay - uz)),
        )
        for p1, p2, p3 in koseler:
            self._statik_ogeler.append(
                self.create_line(
                    p1[0], p1[1], p2[0], p2[1], p3[0], p3[1],
                    fill=cizgi,
                    width=1.2,
                )
            )

        for oge in self._statik_ogeler:
            self.tag_lower(oge)

    def _cark_poligonu(self, cx, cy, dis, r_pitch, faz):
        """Verilen merkez, diş sayısı ve faz için trapez diş profili koordinat dizisi üretir."""
        r_kok = r_pitch - 7.5
        r_uc = r_pitch + 5.5
        adim = 2.0 * math.pi / dis
        noktalar = []
        for k in range(dis):
            a = faz + k * adim
            for ofset, yaricap in (
                (-adim * 0.29, r_kok),
                (-adim * 0.14, r_uc),
                (adim * 0.14, r_uc),
                (adim * 0.29, r_kok),
            ):
                ang = a + ofset
                noktalar.append(cx + yaricap * math.cos(ang))
                noktalar.append(cy + yaricap * math.sin(ang))
        return noktalar

    def _kare_ciz(self):
        """Mevcut açısal faza göre tüm dişlileri ve kasa halkalarını yerinde günceller."""
        cx = self._genislik / 2.0
        cy = self._yukseklik / 2.0
        faz = self._acisal_faz

        # Her dişlinin (x, y, faz, r_pitch, dis) konumunu ebeveyninden türet
        durumlar = {}
        for oge in self._disliler:
            tanim = oge["tanim"]
            dis = tanim["dis"]
            r_pitch = dis * self.YARI_MODUL
            if tanim["ebeveyn"] is None:
                gx, gy, g_faz = cx, cy, faz
            else:
                px, py, p_faz, p_rp, p_dis = durumlar[tanim["ebeveyn"]]
                theta = math.radians(tanim["aci_deg"])
                mesafe = p_rp + r_pitch
                gx = px + mesafe * math.cos(theta)
                gy = py + mesafe * math.sin(theta)
                g_faz = (
                    (theta + math.pi)
                    + (p_dis / float(dis)) * (theta - p_faz)
                    - (math.pi / float(dis))
                )
            durumlar[tanim["ad"]] = (gx, gy, g_faz, r_pitch, dis)

            r_kok = r_pitch - 7.5
            r_ic = max(14.0, r_kok - 10.0)
            r_gobek = max(7.0, r_kok * 0.23)

            self.coords(oge["poligon"], *self._cark_poligonu(gx, gy, dis, r_pitch, g_faz))
            self.coords(oge["ic_cember"], gx - r_ic, gy - r_ic, gx + r_ic, gy + r_ic)
            self.coords(oge["gobek"], gx - r_gobek, gy - r_gobek, gx + r_gobek, gy + r_gobek)
            self.coords(oge["merkez_nokta"], gx - 3.0, gy - 3.0, gx + 3.0, gy + 3.0)

            kol_sayisi = len(oge["kollar"])
            for idx, kol_id in enumerate(oge["kollar"]):
                ka = g_faz + idx * (2.0 * math.pi / kol_sayisi)
                cos_a, sin_a = math.cos(ka), math.sin(ka)
                self.coords(
                    kol_id,
                    gx + r_gobek * cos_a,
                    gy + r_gobek * sin_a,
                    gx + r_ic * cos_a,
                    gy + r_ic * sin_a,
                )

        # Dış kasa halkası (R = 318): 4 yay ve 36 işaret
        r_dis = 318.0
        derece = math.degrees(faz)
        for idx, yay_id in enumerate(self._dis_yaylari):
            self.coords(yay_id, cx - r_dis, cy - r_dis, cx + r_dis, cy + r_dis)
            self.itemconfig(yay_id, start=-(derece + idx * 90.0))

        t_faz = faz * 0.5
        for idx, ana_mi, cizgi_id in self._dis_cizgileri:
            ang = t_faz + idx * (2.0 * math.pi / 36.0)
            r0 = 307.0 if ana_mi else 311.0
            r1 = 325.0 if ana_mi else 321.0
            ca, sa = math.cos(ang), math.sin(ang)
            self.coords(cizgi_id, cx + r0 * ca, cy + r0 * sa, cx + r1 * ca, cy + r1 * sa)

        # İç kilit halkası (R = 274): 2 ters yay ve 4 elmas nokta
        r_ic_halka = 274.0
        ters_derece = math.degrees(-faz * 1.4)
        for idx, yay_id in enumerate(self._ic_yaylar):
            self.coords(
                yay_id,
                cx - r_ic_halka,
                cy - r_ic_halka,
                cx + r_ic_halka,
                cy + r_ic_halka,
            )
            self.itemconfig(yay_id, start=-(ters_derece + idx * 180.0))

        for idx, karo_id in enumerate(self._karo_ogeleri):
            ang = t_faz + idx * (math.pi / 2.0)
            kx = cx + r_ic_halka * math.cos(ang)
            ky = cy + r_ic_halka * math.sin(ang)
            s = 4.5
            self.coords(
                karo_id,
                kx, ky - s,
                kx + s, ky,
                kx, ky + s,
                kx - s, ky,
            )

    def _boyut_degisti(self, event):
        if event.width < 20 or event.height < 20:
            return
        self._genislik = event.width
        self._yukseklik = event.height
        self._statik_ciz()
        self._kare_ciz()

    def _adim(self):
        if not self._running or not self.winfo_exists():
            self._anim_id = None
            return
        self._acisal_faz = (self._acisal_faz + 0.0045) % (200.0 * math.pi)
        self._kare_ciz()
        self._anim_id = self.after(33, self._adim)

    def baslat(self):
        if self._running:
            return
        try:
            if not self.winfo_exists():
                return
        except tk.TclError:
            return
        self._running = True
        self._kare_ciz()
        self._anim_id = self.after(33, self._adim)

    def durdur(self):
        self._running = False
        if self._anim_id is not None:
            try:
                self.after_cancel(self._anim_id)
            except tk.TclError:
                pass
            self._anim_id = None


class AdminGiris(Sayfa):
    """Yönetici kimlik doğrulama ekranı (YetkiServisi üzerinden SHA-256 + 30 sn kilit)."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])

        self.arkaplan = _YonetimMekanizmaTuvali(self)
        self.arkaplan.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        tk.Misc.lower(self.arkaplan)
        self.bind("<Destroy>", lambda _e: self.arkaplan.durdur(), add="+")

        kart = kart_cerceve(self, bg=RENK["beyaz"], padx=0, pady=0)
        kart.place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        # Üstte ince 3px zümrüt vurgu şeridi
        tk.Frame(kart, bg=RENK["marka"], height=3).pack(fill=tk.X)

        ic = tk.Frame(kart, bg=RENK["beyaz"], padx=38, pady=32)
        ic.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            ic,
            text=t("admin_yonetim"),
            bg=RENK["beyaz"],
            fg=RENK["bronz"],
            font=FONT_ETIKET,
        ).pack()

        tk.Label(
            ic,
            text=t("admin_giris"),
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
        ).pack(pady=(6, 4))

        tk.Label(
            ic,
            text=t("admin_alt"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
        ).pack(pady=(0, 20))

        form = tk.Frame(ic, bg=RENK["beyaz"])
        form.pack(fill=tk.X)

        tk.Label(
            form,
            text=t("admin_kullanici"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(fill=tk.X)
        self.kullanici_entry = girdi_olustur(form, width=32, font=FONT_NORMAL)
        self.kullanici_entry.pack(fill=tk.X, pady=(4, 14), ipady=6)

        tk.Label(
            form,
            text=t("admin_sifre"),
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(fill=tk.X)
        self.sifre_entry = girdi_olustur(form, show="*", width=32, font=FONT_NORMAL)
        self.sifre_entry.pack(fill=tk.X, pady=(4, 10), ipady=6)

        self.kullanici_entry.bind("<Return>", lambda _e: self.sifre_entry.focus_set())
        self.sifre_entry.bind("<Return>", lambda _e: self.giris_yap())

        self.durum_lbl = tk.Label(
            ic,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["dolu"],
            font=FONT_KUCUK_KALIN,
            wraplength=280,
            justify=tk.CENTER,
        )
        self.durum_lbl.pack(pady=(4, 12))

        buton_olustur(
            ic,
            text=t("giris_yap"),
            command=self.giris_yap,
            stil="birincil",
            pady=10,
            font=FONT_NORMAL,
        ).pack(fill=tk.X, pady=(0, 8))

        buton_olustur(
            ic,
            text=t("ana_sayfaya_don"),
            command=lambda: app.goster("musteri"),
            stil="ikincil",
            pady=8,
            font=FONT_KUCUK_KALIN,
        ).pack(fill=tk.X)

    def giris_yap(self):
        kullanici = self.kullanici_entry.get()
        sifre = self.sifre_entry.get()
        try:
            self.app.yetki.giris_yap(kullanici, sifre)
        except OtelHatasi as e:
            self.durum_lbl.config(text=str(e))
            messagebox.showerror("Giriş Başarısız", str(e))
            return

        self.durum_lbl.config(text="")
        self.sifre_entry.delete(0, tk.END)
        self.app.admin_girisli = True
        self.app.goster("admin")

    def yenile(self):
        self.durum_lbl.config(text="")
        self.sifre_entry.delete(0, tk.END)
        self.kullanici_entry.focus_set()
        self.arkaplan.baslat()

    def gizlendi(self):
        self.arkaplan.durdur()
