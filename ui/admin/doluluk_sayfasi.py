"""Yönetici paneli Doluluk sayfası.

Solda aylık doluluk takvimi, sağda seçilen günün doluluk oranı, konaklayan müşteriler ve
dolu/boş oda listeleri gösterilir.
"""

import calendar
import tkinter as tk
from datetime import date, timedelta
from tkinter import ttk

import config
from core.hatalar import BulunamadiHatasi
from ui.ortak import (
    FONT_AILE,
    FONT_BASLIK,
    FONT_ETIKET,
    FONT_KALIN,
    FONT_KUCUK,
    FONT_KUCUK_KALIN,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    Tablo,
    buton_olustur,
    hover_bagla,
    kart_cerceve,
    para_formatla,
)

AY_ADLARI = (
    "",
    "Ocak",
    "Şubat",
    "Mart",
    "Nisan",
    "Mayıs",
    "Haziran",
    "Temmuz",
    "Ağustos",
    "Eylül",
    "Ekim",
    "Kasım",
    "Aralık",
)

AY_KISA = (
    "",
    "Oca",
    "Şub",
    "Mar",
    "Nis",
    "May",
    "Haz",
    "Tem",
    "Ağu",
    "Eyl",
    "Eki",
    "Kas",
    "Ara",
)

GUN_ADLARI = (
    "Pazartesi",
    "Salı",
    "Çarşamba",
    "Perşembe",
    "Cuma",
    "Cumartesi",
    "Pazar",
)

HAFTA_KISA = ("Pzt", "Sal", "Çar", "Per", "Cum", "Cmt", "Paz")


class DolulukSayfasi(Sayfa):
    """İnteraktif aylık doluluk takvimi ve seçili gün canlı detay denetleyicisi."""

    def __init__(self, ebeveyn, app):
        """Seçili tarihi ve gösterilen ayı bugüne ayarlar, arayüzü kurar."""
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        bugun = date.today()
        self.secili_tarih = bugun
        self.gosterilen_yil = bugun.year
        self.gosterilen_ay = bugun.month
        self.aktif_oda_sekme = "dolu"

        self._takvim = calendar.Calendar(firstweekday=0)
        self._cizilen_ay = None
        self._gun_kareleri = {}
        self._ay_verisi = {}
        self._toplam_oda = 0
        self._konaklayan_harita = {}

        self._build_ui()

    def _build_ui(self):
        """Sayfa başlığını ve takvim/ayrıntı panellerinden oluşan iki sütunlu alanı kurar."""
        # Sayfa üst başlığı
        ust = tk.Frame(self, bg=RENK["acik_bg"], padx=24)
        ust.pack(fill=tk.X, pady=(18, 10))

        sol_baslik = tk.Frame(ust, bg=RENK["acik_bg"])
        sol_baslik.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Label(
            sol_baslik,
            text="Doluluk Takvimi & Günlük Durum",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            sol_baslik,
            text=(
                "Ay genelindeki doluluğu inceleyin; o günkü oda ve misafir detayları "
                "için takvimden bir güne tıklayın"
            ),
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        sag_butonlar = tk.Frame(ust, bg=RENK["acik_bg"])
        sag_butonlar.pack(side=tk.RIGHT, anchor="s")

        buton_olustur(
            sag_butonlar,
            text="Bugüne Git",
            command=self._bugune_git,
            stil="ikincil",
            padx=12,
            pady=6,
        ).pack(side=tk.LEFT, padx=(0, 8))

        buton_olustur(
            sag_butonlar,
            text="Yenile",
            command=self.yenile,
            stil="birincil",
            padx=14,
            pady=6,
        ).pack(side=tk.LEFT)

        # 2 sütunlu ana çalışma alanı
        govde = tk.Frame(self, bg=RENK["acik_bg"], padx=24)
        govde.pack(fill=tk.BOTH, expand=True, pady=(0, 18))
        govde.grid_rowconfigure(0, weight=1)
        govde.grid_columnconfigure(0, weight=46, minsize=440)
        govde.grid_columnconfigure(1, weight=54, minsize=460)

        self._sol_paneli_kur(govde)
        self._sag_paneli_kur(govde)

    def _sol_paneli_kur(self, ebeveyn):
        """Ay gezinme çubuğunu, aylık özet kutularını, takvimi ve renk açıklamasını kurar."""
        sol_kart = kart_cerceve(ebeveyn, padx=18, pady=16)
        sol_kart.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Ay gezinti çubuğu
        nav = tk.Frame(sol_kart, bg=RENK["beyaz"])
        nav.pack(fill=tk.X, pady=(0, 12))

        buton_olustur(
            nav,
            text="‹ Önceki Ay",
            command=lambda: self._ay_degistir(-1),
            stil="ikincil",
            padx=10,
            pady=4,
        ).pack(side=tk.LEFT)

        self.ay_baslik_lbl = tk.Label(
            nav,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_BASLIK,
            anchor="center",
        )
        self.ay_baslik_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

        buton_olustur(
            nav,
            text="Sonraki Ay ›",
            command=lambda: self._ay_degistir(1),
            stil="ikincil",
            padx=10,
            pady=4,
        ).pack(side=tk.RIGHT)

        # Aylık özet şeridi (3 kompakt metrik kutusu)
        ozet_satir = tk.Frame(sol_kart, bg=RENK["beyaz"])
        ozet_satir.pack(fill=tk.X, pady=(0, 12))
        for c in range(3):
            ozet_satir.grid_columnconfigure(c, weight=1, uniform="ay_ozet")

        self.ozet_ort_lbl = self._metrik_kutusu_olustur(
            ozet_satir, 0, "AYLIK ORT. DOLULUK", padx=(0, 6)
        )
        self.ozet_rez_gun_lbl = self._metrik_kutusu_olustur(
            ozet_satir, 1, "REZERVASYONLU GÜN", padx=(3, 3)
        )
        self.ozet_en_yogun_lbl = self._metrik_kutusu_olustur(
            ozet_satir, 2, "EN YOĞUN GÜN", padx=(6, 0)
        )

        # 7 sütunlu haftalık başlık + takvim konteyneri
        self.takvim_kapsayici = tk.Frame(sol_kart, bg=RENK["beyaz"])
        self.takvim_kapsayici.pack(fill=tk.BOTH, expand=True)

        baslik_satir = tk.Frame(self.takvim_kapsayici, bg=RENK["beyaz"])
        baslik_satir.pack(fill=tk.X, pady=(0, 6))
        for idx, gun_kisa in enumerate(HAFTA_KISA):
            baslik_satir.grid_columnconfigure(idx, weight=1, uniform="gun_baslik")
            tk.Label(
                baslik_satir,
                text=gun_kisa,
                bg=RENK["beyaz"],
                fg=RENK["ikincil"],
                font=FONT_ETIKET,
                anchor="center",
            ).grid(row=0, column=idx, sticky="ew")

        self.takvim_izgara = tk.Frame(self.takvim_kapsayici, bg=RENK["beyaz"])
        self.takvim_izgara.pack(fill=tk.BOTH, expand=True)
        for idx in range(7):
            self.takvim_izgara.grid_columnconfigure(idx, weight=1, uniform="gun")

        # Alt renk açıklaması (legend)
        aciklama = tk.Frame(sol_kart, bg=RENK["beyaz"])
        aciklama.pack(fill=tk.X, pady=(12, 0))

        ornekler = (
            ("Boş", RENK["beyaz"], RENK["kenarlik_koyu"]),
            ("%1–49", RENK["marka_acik"], RENK["marka"]),
            ("%50–84", RENK["bronz_bg"], RENK["bronz"]),
            ("%85+ Dolu", RENK["dolu_bg"], RENK["dolu"]),
        )
        for etiket, kutu_bg, kenar in ornekler:
            oge = tk.Frame(aciklama, bg=RENK["beyaz"])
            oge.pack(side=tk.LEFT, padx=(0, 12))

            kutu = tk.Frame(
                oge,
                width=11,
                height=11,
                bg=kutu_bg,
                highlightthickness=1,
                highlightbackground=kenar,
            )
            kutu.pack(side=tk.LEFT, padx=(0, 5))
            kutu.pack_propagate(False)

            tk.Label(
                oge,
                text=etiket,
                bg=RENK["beyaz"],
                fg=RENK["ikincil"],
                font=(FONT_AILE, 8),
            ).pack(side=tk.LEFT)

        bugun_oge = tk.Frame(aciklama, bg=RENK["beyaz"])
        bugun_oge.pack(side=tk.RIGHT)
        tk.Label(
            bugun_oge,
            text="●",
            bg=RENK["beyaz"],
            fg=RENK["marka"],
            font=(FONT_AILE, 8, "bold"),
        ).pack(side=tk.LEFT, padx=(0, 4))
        tk.Label(
            bugun_oge,
            text="Bugün",
            bg=RENK["beyaz"],
            fg=RENK["ikincil"],
            font=(FONT_AILE, 8),
        ).pack(side=tk.LEFT)

    def _metrik_kutusu_olustur(self, ebeveyn, sutun, baslik, padx):
        """Aylık özet şeridine başlık-değer kutusu ekler ve değer etiketini döndürür."""
        kutu = tk.Frame(
            ebeveyn,
            bg=RENK["acik_bg"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik"],
            padx=10,
            pady=8,
        )
        kutu.grid(row=0, column=sutun, sticky="ew", padx=padx)

        tk.Label(
            kutu,
            text=baslik,
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            anchor="w",
        ).pack(fill=tk.X)

        deger_lbl = tk.Label(
            kutu,
            text="—",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_KUCUK_KALIN,
            anchor="w",
        )
        deger_lbl.pack(fill=tk.X, pady=(2, 0))
        return deger_lbl

    def _sag_paneli_kur(self, ebeveyn):
        """Seçili günün başlığını, doluluk çubuğunu, müşteri tablosunu ve oda sekmelerini kurar."""
        sag_kart = kart_cerceve(ebeveyn, padx=18, pady=16)
        sag_kart.grid(row=0, column=1, sticky="nsew", padx=(10, 0))

        # Seçili gün başlığı + doluluk rozeti
        ust_satir = tk.Frame(sag_kart, bg=RENK["beyaz"])
        ust_satir.pack(fill=tk.X, pady=(0, 10))

        self.secili_gun_lbl = tk.Label(
            ust_satir,
            text="",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_BASLIK,
            anchor="w",
        )
        self.secili_gun_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.secili_oran_pill = tk.Label(
            ust_satir,
            text="0 / 0 Oda Dolu  •  %0.0",
            bg=RENK["marka_acik"],
            fg=RENK["marka"],
            font=FONT_KUCUK_KALIN,
            padx=10,
            pady=4,
        )
        self.secili_oran_pill.pack(side=tk.RIGHT)

        # İnce Progressbar
        self.progress = ttk.Progressbar(
            sag_kart,
            style="Otel.Horizontal.TProgressbar",
            orient=tk.HORIZONTAL,
            mode="determinate",
            maximum=100,
        )
        self.progress.pack(fill=tk.X, pady=(0, 14))

        # Üst bölüm: Seçili günde konaklayan müşteriler
        self.musteri_baslik_lbl = tk.Label(
            sag_kart,
            text="Seçili Günde Konaklayan Müşteriler (0)",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_KALIN,
            anchor="w",
        )
        self.musteri_baslik_lbl.pack(fill=tk.X, pady=(0, 6))

        self.musteri_tablo = Tablo(
            sag_kart,
            sutunlar=[
                ("rez", "Rez No"),
                ("oda", "Oda"),
                ("ad", "Misafir"),
                ("tel", "Telefon"),
                ("tarih", "Konaklama"),
                ("kisi", "Kişi"),
            ],
            genislikler=[68, 48, 118, 96, 98, 42],
            yukseklik=6,
        )
        self.musteri_tablo.pack(fill=tk.BOTH, expand=True)
        self.musteri_tablo.secim_bagla(self._musteri_secildi)

        # Seçili misafir & oda özet çubuğu
        self.detay_kutu = tk.Frame(
            sag_kart,
            bg=RENK["acik_bg"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik"],
            padx=12,
            pady=8,
        )
        self.detay_kutu.pack(fill=tk.X, pady=(8, 14))

        self.detay_lbl = tk.Label(
            self.detay_kutu,
            text="Detaylarını görmek için yukarıdaki listeden bir misafir seçin.",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
            justify=tk.LEFT,
            wraplength=460,
        )
        self.detay_lbl.pack(fill=tk.X)
        self.detay_kutu.bind("<Configure>", self._detay_genislik_ayarla)

        # Alt bölüm: Dolu / Boş oda sekmeli geçiş çubuğu
        sekme_satir = tk.Frame(sag_kart, bg=RENK["beyaz"])
        sekme_satir.pack(fill=tk.X, pady=(0, 8))

        anahtar_kutu = tk.Frame(
            sekme_satir,
            bg=RENK["yuzey"],
            highlightthickness=1,
            highlightbackground=RENK["kenarlik"],
            padx=3,
            pady=3,
        )
        anahtar_kutu.pack(side=tk.LEFT)

        self.btn_dolu_tab = buton_olustur(
            anahtar_kutu,
            text="Dolu Odalar (0)",
            command=lambda: self._oda_sekmesi_sec("dolu"),
            stil="birincil",
            padx=12,
            pady=5,
            font=FONT_KUCUK_KALIN,
        )
        self.btn_dolu_tab.pack(side=tk.LEFT, padx=(0, 3))

        self.btn_bos_tab = buton_olustur(
            anahtar_kutu,
            text="Boş / Müsait Odalar (0)",
            command=lambda: self._oda_sekmesi_sec("bos"),
            stil="hayalet",
            bg=RENK["yuzey"],
            padx=12,
            pady=5,
            font=FONT_KUCUK_KALIN,
        )
        self.btn_bos_tab.pack(side=tk.LEFT)

        self.oda_tablo_alani = tk.Frame(sag_kart, bg=RENK["beyaz"])
        self.oda_tablo_alani.pack(fill=tk.BOTH, expand=True)

        self.dolu_tablo = Tablo(
            self.oda_tablo_alani,
            sutunlar=[
                ("no", "Oda No"),
                ("tip", "Oda Tipi"),
                ("misafir", "Konaklayan Misafir"),
                ("cikis", "Çıkış Tarihi"),
            ],
            genislikler=[64, 115, 160, 96],
            yukseklik=5,
        )

        self.bos_tablo = Tablo(
            self.oda_tablo_alani,
            sutunlar=[
                ("no", "Oda No"),
                ("tip", "Oda Tipi"),
                ("kap", "Kapasite"),
                ("fiyat", "Gecelik Fiyat"),
            ],
            genislikler=[64, 145, 76, 105],
            yukseklik=5,
        )

        self._oda_sekmesi_guncelle()

    def _detay_genislik_ayarla(self, event):
        try:
            if not self.detay_lbl.winfo_exists():
                return
            hedef = max(240, event.width - 24)
            self.detay_lbl.configure(wraplength=hedef)
        except tk.TclError:
            pass

    def _ay_degistir(self, yon):
        """Takvimde bir önceki ya da sonraki aya geçer."""
        yeni_ay = self.gosterilen_ay + yon
        yeni_yil = self.gosterilen_yil
        if yeni_ay < 1:
            yeni_ay = 12
            yeni_yil -= 1
        elif yeni_ay > 12:
            yeni_ay = 1
            yeni_yil += 1

        self.gosterilen_yil = yeni_yil
        self.gosterilen_ay = yeni_ay

        # Seçili günü yeni ayın geçerli bir gününe taşı
        ay_gun_sayisi = calendar.monthrange(yeni_yil, yeni_ay)[1]
        hedef_gun = min(self.secili_tarih.day, ay_gun_sayisi)
        self.secili_tarih = date(yeni_yil, yeni_ay, hedef_gun)
        self.yenile()

    def _bugune_git(self):
        bugun = date.today()
        self.secili_tarih = bugun
        self.gosterilen_yil = bugun.year
        self.gosterilen_ay = bugun.month
        self.yenile()

    def _gun_sec(self, gun):
        """Takvimde tıklanan günü seçer; gerekirse ayı da değiştirir."""
        ay_degisti = (
            gun.year != self.gosterilen_yil or gun.month != self.gosterilen_ay
        )
        onceki = self.secili_tarih
        self.secili_tarih = gun

        if ay_degisti:
            self.gosterilen_yil = gun.year
            self.gosterilen_ay = gun.month
            self.yenile()
            return

        # Aynı ay içinde sadece seçim çerçevesini ve sağ denetleyiciyi güncelle
        for g in (onceki, gun):
            self._gun_kutu_kenarlik_guncelle(g)
        self._gun_detay_guncelle()

    def _ay_verisini_hesapla(self, yil, ay):
        """Ayın tüm görünen günleri için doluluk sayımını tek geçişte hesaplar."""
        haftalar = self._takvim.monthdatescalendar(yil, ay)
        gorunen_gunler = [g for hafta in haftalar for g in hafta]
        ilk_gun = gorunen_gunler[0]
        son_gun = gorunen_gunler[-1]
        sinir_bitis = son_gun + timedelta(days=1)

        mevcut_oda_nolari = {oda.no for oda in self.app.otel.odalar}
        self._toplam_oda = len(mevcut_oda_nolari)

        gun_odalari = {g: set() for g in gorunen_gunler}
        for rez in self.app.otel.rezervasyonlar:
            if not rez.aktif_mi() or rez.oda_no not in mevcut_oda_nolari:
                continue
            if rez.cikis <= ilk_gun or rez.giris > son_gun:
                continue
            bas = rez.giris if rez.giris >= ilk_gun else ilk_gun
            bit = rez.cikis if rez.cikis <= sinir_bitis else sinir_bitis
            imlec = bas
            while imlec < bit:
                gun_odalari[imlec].add(rez.oda_no)
                imlec += timedelta(days=1)

        self._ay_verisi = {}
        for g in gorunen_gunler:
            dolu = len(gun_odalari[g])
            oran = (
                round((dolu / self._toplam_oda) * 100, 1)
                if self._toplam_oda > 0
                else 0.0
            )
            self._ay_verisi[g] = (dolu, oran)

        return haftalar

    def _gun_renkleri(self, gun, dolu, oran):
        """Seçilen gün için palete uygun ısı tonu renklerini döndürür."""
        if gun.month != self.gosterilen_ay:
            return RENK["yuzey"], RENK["silik"], RENK["silik"]
        if dolu == 0:
            return RENK["beyaz"], RENK["ikincil"], RENK["ikincil"]
        if oran < 50:
            return RENK["marka_acik"], RENK["metin"], RENK["marka"]
        if oran < 85:
            return RENK["bronz_bg"], RENK["metin"], RENK["bronz_hover"]
        return RENK["dolu_bg"], RENK["metin"], RENK["dolu"]

    def _takvimi_guncelle(self):
        """Gösterilen ayın doluluk verisini hesaplar ve takvimi, özeti yeniden çizer."""
        yil = self.gosterilen_yil
        ay = self.gosterilen_ay
        self.ay_baslik_lbl.config(text=f"{AY_ADLARI[ay]} {yil}")

        haftalar = self._ay_verisini_hesapla(yil, ay)
        self._ay_ozetini_guncelle(yil, ay)

        hedef_ay = (yil, ay, len(haftalar))
        if self._cizilen_ay != hedef_ay:
            self._takvim_izgarasini_olustur(haftalar)
            self._cizilen_ay = hedef_ay

        bugun = date.today()
        for hafta in haftalar:
            for gun in hafta:
                bilesen = self._gun_kareleri.get(gun)
                if not bilesen:
                    continue
                dolu, oran = self._ay_verisi.get(gun, (0, 0.0))
                bg, num_fg, rozet_fg = self._gun_renkleri(gun, dolu, oran)
                kutu = bilesen["kutu"]

                kutu.configure(bg=bg)
                bilesen["ust"].configure(bg=bg)
                bilesen["gun_lbl"].configure(text=str(gun.day), bg=bg, fg=num_fg)
                bilesen["bugun_lbl"].configure(
                    text="●" if gun == bugun else "",
                    bg=bg,
                    fg=RENK["marka"] if gun.month == ay else RENK["silik"],
                )

                if self._toplam_oda == 0:
                    rozet_metin = "Oda yok"
                elif dolu == 0:
                    rozet_metin = "Boş"
                else:
                    rozet_metin = f"{dolu}/{self._toplam_oda}  %{int(round(oran))}"

                bilesen["rozet_lbl"].configure(text=rozet_metin, bg=bg, fg=rozet_fg)
                self._gun_kutu_kenarlik_guncelle(gun)

    def _takvim_izgarasini_olustur(self, haftalar):
        """Ayın günlerini, doluluk oranına göre renklendirilmiş kutular olarak çizer."""
        for cocuk in self.takvim_izgara.winfo_children():
            cocuk.destroy()
        self._gun_kareleri.clear()

        # Eski satır ağırlıklarını sıfırla, aktif haftalar için uniform ağırlık ata
        for r in range(6):
            self.takvim_izgara.grid_rowconfigure(r, weight=0, uniform="")
        for r in range(len(haftalar)):
            self.takvim_izgara.grid_rowconfigure(r, weight=1, uniform="hafta")

        for r, hafta in enumerate(haftalar):
            for c, gun in enumerate(hafta):
                kutu = tk.Frame(
                    self.takvim_izgara,
                    bg=RENK["beyaz"],
                    highlightthickness=1,
                    highlightbackground=RENK["kenarlik"],
                    cursor="hand2",
                    padx=6,
                    pady=5,
                )
                kutu.grid(row=r, column=c, sticky="nsew", padx=2, pady=2)

                ust = tk.Frame(kutu, bg=RENK["beyaz"])
                ust.pack(fill=tk.X)

                gun_lbl = tk.Label(
                    ust,
                    text=str(gun.day),
                    bg=RENK["beyaz"],
                    fg=RENK["metin"],
                    font=FONT_KUCUK_KALIN,
                    anchor="w",
                    cursor="hand2",
                )
                gun_lbl.pack(side=tk.LEFT)

                bugun_lbl = tk.Label(
                    ust,
                    text="",
                    bg=RENK["beyaz"],
                    fg=RENK["marka"],
                    font=(FONT_AILE, 8, "bold"),
                    anchor="e",
                    cursor="hand2",
                )
                bugun_lbl.pack(side=tk.RIGHT)

                rozet_lbl = tk.Label(
                    kutu,
                    text="Boş",
                    bg=RENK["beyaz"],
                    fg=RENK["ikincil"],
                    font=(FONT_AILE, 8),
                    anchor="w",
                    cursor="hand2",
                )
                rozet_lbl.pack(fill=tk.X, side=tk.BOTTOM, pady=(4, 0))

                self._gun_kareleri[gun] = {
                    "kutu": kutu,
                    "ust": ust,
                    "gun_lbl": gun_lbl,
                    "bugun_lbl": bugun_lbl,
                    "rozet_lbl": rozet_lbl,
                }

                self._gun_olaylarini_bagla(kutu, [kutu, ust, gun_lbl, bugun_lbl, rozet_lbl], gun)

    def _gun_olaylarini_bagla(self, kutu, bilesenler, gun):
        for w in bilesenler:
            w.bind("<Button-1>", lambda _e, g=gun: self._gun_sec(g))
            w.bind("<Enter>", lambda _e, k=kutu, g=gun: self._gun_hover_ayarla(k, g, True))
        kutu.bind("<Leave>", lambda e, k=kutu, g=gun: self._gun_leave(e, k, g))

    def _gun_hover_ayarla(self, kutu, gun, giris):
        """Fare bir gün kutusunun üstündeyken kutunun kenarını vurgular."""
        try:
            if not kutu.winfo_exists():
                return
            if gun == self.secili_tarih:
                kutu.configure(highlightthickness=2, highlightbackground=RENK["marka"])
                return
            hedef = RENK["marka_yumusak"] if giris else RENK["kenarlik"]
            kutu.configure(highlightthickness=1, highlightbackground=hedef)
        except tk.TclError:
            pass

    def _gun_leave(self, event, kutu, gun):
        """Fare gün kutusundan gerçekten çıktıysa vurguyu kaldırır."""
        try:
            if not kutu.winfo_exists():
                return
            imlec_widget = kutu.winfo_containing(event.x_root, event.y_root)
            while imlec_widget is not None:
                if imlec_widget == kutu:
                    return
                imlec_widget = imlec_widget.master
        except (tk.TclError, AttributeError):
            pass
        self._gun_hover_ayarla(kutu, gun, False)

    def _gun_kutu_kenarlik_guncelle(self, gun):
        """Gün kutusunun kenarını seçili olup olmamasına göre çizer."""
        bilesen = self._gun_kareleri.get(gun)
        if not bilesen:
            return
        kutu = bilesen["kutu"]
        try:
            if not kutu.winfo_exists():
                return
            if gun == self.secili_tarih:
                kutu.configure(highlightthickness=2, highlightbackground=RENK["marka"])
            else:
                kutu.configure(highlightthickness=1, highlightbackground=RENK["kenarlik"])
        except tk.TclError:
            pass

    def _ay_ozetini_guncelle(self, yil, ay):
        """Ayın ortalama doluluğunu, rezervasyonlu gün sayısını ve en yoğun gününü gösterir."""
        ay_gunleri = sorted(g for g in self._ay_verisi if g.month == ay and g.year == yil)
        if not ay_gunleri:
            self.ozet_ort_lbl.config(text="%0.0")
            self.ozet_rez_gun_lbl.config(text="0 / 0 gün")
            self.ozet_en_yogun_lbl.config(text="—")
            return

        oranlar = [self._ay_verisi[g][1] for g in ay_gunleri]
        dolu_gun_sayisi = sum(1 for g in ay_gunleri if self._ay_verisi[g][0] > 0)
        ort_oran = round(sum(oranlar) / len(ay_gunleri), 1)

        self.ozet_ort_lbl.config(text=f"%{ort_oran:.1f}")
        self.ozet_rez_gun_lbl.config(text=f"{dolu_gun_sayisi} / {len(ay_gunleri)} gün")

        if dolu_gun_sayisi == 0:
            self.ozet_en_yogun_lbl.config(text="Kayıt yok", fg=RENK["ikincil"])
        else:
            en_yogun = max(ay_gunleri, key=lambda g: (self._ay_verisi[g][0], -g.day))
            _, en_yogun_oran = self._ay_verisi[en_yogun]
            self.ozet_en_yogun_lbl.config(
                text=f"{en_yogun.day} {AY_KISA[en_yogun.month]} (%{int(round(en_yogun_oran))})",
                fg=RENK["metin"],
            )

    def _gun_detay_guncelle(self):
        """Seçili günün doluluk oranını, konaklayan müşterileri ve dolu/boş odaları gösterir."""
        tarih = self.secili_tarih
        oran = self.app.istatistik.doluluk_orani(tarih)
        dolular = self.app.istatistik.dolu_odalar(tarih)
        boslar = self.app.istatistik.bos_odalar(tarih)
        konaklayanlar = sorted(
            self.app.istatistik.oteldeki_musteriler(tarih),
            key=lambda r: (str(r.oda_no), str(r.no)),
        )

        toplam_oda = len(dolular) + len(boslar)
        self.secili_gun_lbl.config(
            text=f"{tarih.day} {AY_ADLARI[tarih.month]} {tarih.year}, {GUN_ADLARI[tarih.weekday()]}"
        )

        if len(dolular) == 0:
            pill_bg, pill_fg = RENK["yuzey"], RENK["ikincil"]
        elif oran < 50:
            pill_bg, pill_fg = RENK["marka_acik"], RENK["marka"]
        elif oran < 85:
            pill_bg, pill_fg = RENK["bronz_bg"], RENK["bronz_hover"]
        else:
            pill_bg, pill_fg = RENK["dolu_bg"], RENK["dolu"]

        self.secili_oran_pill.config(
            text=f"{len(dolular)} / {toplam_oda} Oda Dolu  •  %{oran:.1f}",
            bg=pill_bg,
            fg=pill_fg,
        )
        self.progress["value"] = oran

        # Konaklayan müşteriler tablosu
        self.musteri_baslik_lbl.config(
            text=f"Seçili Günde Konaklayan Müşteriler ({len(konaklayanlar)})"
        )
        self._konaklayan_harita = {str(r.no): r for r in konaklayanlar}
        self.musteri_tablo.doldur(
            [
                (
                    r.no,
                    (
                        r.no,
                        r.oda_no,
                        r.musteri.tam_ad,
                        r.musteri.telefon,
                        f"{r.giris.strftime('%d.%m')} - {r.cikis.strftime('%d.%m')}",
                        r.kisi,
                    ),
                )
                for r in konaklayanlar
            ]
        )

        if konaklayanlar:
            self.detay_lbl.config(
                text="Detaylarını görmek için yukarıdaki listeden bir misafir seçin.",
                fg=RENK["ikincil"],
            )
        else:
            self.detay_lbl.config(
                text="Seçili günde konaklayan misafir bulunmuyor.",
                fg=RENK["ikincil"],
            )

        # Dolu / boş oda tabloları
        oda_rez_harita = {r.oda_no: r for r in konaklayanlar}
        self.btn_dolu_tab.config(text=f"Dolu Odalar ({len(dolular)})")
        self.btn_bos_tab.config(text=f"Boş / Müsait Odalar ({len(boslar)})")

        dolu_satirlar = []
        for o in dolular:
            rez = oda_rez_harita.get(o.no)
            misafir_ad = rez.musteri.tam_ad if rez else "—"
            cikis_str = rez.cikis.strftime(config.EKRAN_TARIH_FORMATI) if rez else "—"
            dolu_satirlar.append((o.no, (o.no, o.tip, misafir_ad, cikis_str)))
        self.dolu_tablo.doldur(dolu_satirlar)

        self.bos_tablo.doldur(
            [
                (o.no, (o.no, o.tip, f"{o.kapasite} Kişi", para_formatla(o.fiyat)))
                for o in boslar
            ]
        )

    def _musteri_secildi(self):
        """Tablodan seçilen misafirin oda ve konaklama özetini gösterir."""
        secili_id = self.musteri_tablo.secili_id()
        if not secili_id:
            return
        rez = self._konaklayan_harita.get(secili_id)
        if not rez:
            return

        try:
            oda = self.app.otel.oda_bul(rez.oda_no)
            oda_bilgi = f"Oda {oda.no} ({oda.tip}, {rez.kisi} Kişi)"
        except BulunamadiHatasi:
            oda_bilgi = f"Oda {rez.oda_no} ({rez.kisi} Kişi)"

        metin = (
            f"{oda_bilgi}  •  Misafir: {rez.musteri.tam_ad} ({rez.musteri.telefon})  •  "
            f"{rez.gece} Gece  •  Toplam: {para_formatla(rez.toplam)}"
        )
        self.detay_lbl.config(text=metin, fg=RENK["metin"])

    def _oda_sekmesi_sec(self, sekme):
        if sekme == self.aktif_oda_sekme:
            return
        self.aktif_oda_sekme = sekme
        self._oda_sekmesi_guncelle()

    def _oda_sekmesi_guncelle(self):
        """Dolu ve boş oda tabloları arasında geçiş yapar."""
        dolu_aktif = self.aktif_oda_sekme == "dolu"

        if dolu_aktif:
            self.bos_tablo.pack_forget()
            self.dolu_tablo.pack(fill=tk.BOTH, expand=True)
        else:
            self.dolu_tablo.pack_forget()
            self.bos_tablo.pack(fill=tk.BOTH, expand=True)

        self._sekme_buton_stil(self.btn_dolu_tab, dolu_aktif)
        self._sekme_buton_stil(self.btn_bos_tab, not dolu_aktif)

    def _sekme_buton_stil(self, btn, aktif):
        """Sekme düğmesini aktif ya da pasif görünüme getirir."""
        if aktif:
            normal_bg, hover_bg = RENK["marka"], RENK["marka_hover"]
            normal_fg, hover_fg = RENK["marka_fg"], RENK["marka_fg"]
        else:
            normal_bg, hover_bg = RENK["yuzey"], RENK["yuzey_hover"]
            normal_fg, hover_fg = RENK["ikincil"], RENK["metin"]

        btn.configure(
            bg=normal_bg,
            fg=normal_fg,
            activebackground=hover_bg,
            activeforeground=hover_fg,
        )
        hover_bagla(
            btn,
            normal_bg,
            hover_bg,
            normal_fg=normal_fg,
            hover_fg=hover_fg,
        )

    def yenile(self):
        self._takvimi_guncelle()
        self._gun_detay_guncelle()
