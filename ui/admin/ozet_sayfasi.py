"""Yönetici paneli Özet sayfası: seçilen tarihin doluluk/gelir kartları ve günlük hareketler."""

from datetime import date
import tkinter as tk
from tkinter import messagebox

import config
from core import dogrulama
from core.hatalar import OtelHatasi
from ui.ortak import (
    FONT_ALT_BASLIK,
    FONT_ETIKET,
    FONT_KUCUK,
    FONT_KUCUK_KALIN,
    FONT_SAYFA_BASLIK,
    RENK,
    Sayfa,
    Tablo,
    buton_olustur,
    girdi_olustur,
    kart_cerceve,
    kart_olustur,
    para_formatla,
)


class OzetSayfasi(Sayfa):
    """Yönetici paneli günlük özet kartları ve operasyon panosu sayfası."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app, bg=RENK["acik_bg"])
        self.kart_degerleri = {}
        self._build_ui()

    def _build_ui(self):
        """Tarih seçiciyi, özet kartlarını, günün giriş/çıkış listesini ve son rezervasyonları kurar.
        """
        ust = tk.Frame(self, bg=RENK["acik_bg"], padx=28)
        ust.pack(fill=tk.X, pady=(18, 10))

        sol_baslik = tk.Frame(ust, bg=RENK["acik_bg"])
        sol_baslik.pack(side=tk.LEFT)

        tk.Label(
            sol_baslik,
            text="Genel Otel Özeti",
            bg=RENK["acik_bg"],
            fg=RENK["metin"],
            font=FONT_SAYFA_BASLIK,
            anchor="w",
        ).pack(anchor="w")

        tk.Label(
            sol_baslik,
            text="Seçilen tarihe göre güncel oda, misafir ve gelir göstergeleri",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK,
            anchor="w",
        ).pack(anchor="w", pady=(2, 0))

        sag = tk.Frame(ust, bg=RENK["acik_bg"])
        sag.pack(side=tk.RIGHT, anchor="s")

        tk.Label(
            sag,
            text="Tarih (GG.AA.YYYY):",
            bg=RENK["acik_bg"],
            fg=RENK["ikincil"],
            font=FONT_KUCUK_KALIN,
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.tarih_entry = girdi_olustur(sag, width=13)
        self.tarih_entry.insert(0, date.today().strftime(config.EKRAN_TARIH_FORMATI))
        self.tarih_entry.pack(side=tk.LEFT, ipady=5, padx=(0, 8))
        self.tarih_entry.bind("<Return>", lambda _e: self.yenile())

        buton_olustur(
            sag,
            text="Güncelle",
            command=self.yenile,
            stil="birincil",
            padx=14,
            pady=6,
        ).pack(side=tk.LEFT, padx=(0, 6))

        buton_olustur(
            sag,
            text="Bugün",
            command=self._bugune_git,
            stil="ikincil",
            padx=12,
            pady=6,
        ).pack(side=tk.LEFT)

        # Üstteki özet kartları (4 + 3 düzeninde)
        izgara = tk.Frame(self, bg=RENK["acik_bg"], padx=22, pady=2)
        izgara.pack(fill=tk.X, pady=(0, 6))

        kart_tanimlari = [
            ("toplam_oda", "Toplam Oda", RENK["marka"], 0, 0, 1),
            ("dolu_oda", "Dolu Oda", RENK["dolu"], 0, 1, 1),
            ("bos_oda", "Boş Oda", RENK["musait"], 0, 2, 1),
            ("doluluk_orani", "Doluluk Oranı", RENK["bronz"], 0, 3, 1),
            ("aktif_rezervasyon", "Aktif Rezervasyon", RENK["marka_yumusak"], 1, 0, 1),
            ("toplam_musteri", "Tekil Müşteri", RENK["panel_bg"], 1, 1, 1),
            ("toplam_gelir", "Toplam Aktif Gelir", RENK["marka"], 1, 2, 2),
        ]

        for anahtar, baslik, renk, r, c, span in kart_tanimlari:
            kart, lbl = kart_olustur(izgara, baslik, "0", renk)
            kart.configure(padx=14, pady=10)
            kart.grid(row=r, column=c, columnspan=span, sticky="nsew", padx=6, pady=5)
            self.kart_degerleri[anahtar] = lbl

        for c in range(4):
            izgara.grid_columnconfigure(c, weight=1)

        # Alt Operasyon Panosu (Seçili Tarihteki Hareketler + Son Rezervasyonlar)
        alt_satir = tk.Frame(self, bg=RENK["acik_bg"], padx=28)
        alt_satir.pack(fill=tk.BOTH, expand=True, pady=(4, 20))

        # Sol Kart: Seçili Tarihteki Hareketler
        sol_kart = kart_cerceve(alt_satir, padx=16, pady=14)
        sol_kart.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))

        sol_baslik_row = tk.Frame(sol_kart, bg=RENK["beyaz"])
        sol_baslik_row.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            sol_baslik_row,
            text="Seçili Tarihteki Hareketler (Giriş / Çıkış)",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(side=tk.LEFT)

        self.hareket_sayac_lbl = tk.Label(
            sol_baslik_row,
            text="0 hareket",
            bg=RENK["yuzey"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            padx=9,
            pady=3,
        )
        self.hareket_sayac_lbl.pack(side=tk.RIGHT)

        self.hareket_tablo = Tablo(
            sol_kart,
            sutunlar=[
                ("tip", "İşlem"),
                ("no", "Rez No"),
                ("musteri", "Müşteri"),
                ("oda", "Oda"),
                ("kisi", "Kişi"),
            ],
            genislikler=[72, 82, 145, 58, 52],
            yukseklik=7,
        )
        self.hareket_tablo.tree.tag_configure("giris", foreground=RENK["musait"])
        self.hareket_tablo.tree.tag_configure("cikis", foreground=RENK["uyari"])
        self.hareket_tablo.pack(fill=tk.BOTH, expand=True)

        # Sağ Kart: Son Rezervasyonlar
        sag_kart = kart_cerceve(alt_satir, padx=16, pady=14)
        sag_kart.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(8, 0))

        sag_baslik_row = tk.Frame(sag_kart, bg=RENK["beyaz"])
        sag_baslik_row.pack(fill=tk.X, pady=(0, 10))

        tk.Label(
            sag_baslik_row,
            text="Son Rezervasyonlar",
            bg=RENK["beyaz"],
            fg=RENK["metin"],
            font=FONT_ALT_BASLIK,
            anchor="w",
        ).pack(side=tk.LEFT)

        self.son_rez_sayac_lbl = tk.Label(
            sag_baslik_row,
            text="Son 8 kayıt",
            bg=RENK["yuzey"],
            fg=RENK["ikincil"],
            font=FONT_ETIKET,
            padx=9,
            pady=3,
        )
        self.son_rez_sayac_lbl.pack(side=tk.RIGHT)

        self.son_rez_tablo = Tablo(
            sag_kart,
            sutunlar=[
                ("no", "Rez No"),
                ("musteri", "Müşteri"),
                ("oda", "Oda"),
                ("tarih", "Tarih"),
                ("toplam", "Toplam"),
                ("durum", "Durum"),
            ],
            genislikler=[76, 125, 50, 118, 82, 65],
            yukseklik=7,
        )
        self.son_rez_tablo.pack(fill=tk.BOTH, expand=True)

    def _bugune_git(self):
        self.tarih_entry.delete(0, tk.END)
        self.tarih_entry.insert(0, date.today().strftime(config.EKRAN_TARIH_FORMATI))
        self.yenile()

    def _hareketleri_doldur(self, secili_tarih):
        """Seçilen tarihte giriş ve çıkış yapacak rezervasyonları listeler."""
        girisler = []
        cikislar = []
        for rez in self.app.otel.rezervasyonlar:
            if not rez.aktif_mi():
                continue
            if rez.giris == secili_tarih:
                girisler.append(rez)
            if rez.cikis == secili_tarih:
                cikislar.append(rez)

        girisler.sort(key=lambda r: (r.oda_no, r.no))
        cikislar.sort(key=lambda r: (r.oda_no, r.no))

        satirlar = []
        etiketler = {}
        for rez in girisler:
            iid = f"g_{rez.no}"
            satirlar.append((iid, ("Giriş", rez.no, rez.musteri.tam_ad, rez.oda_no, rez.kisi)))
            etiketler[iid] = "giris"
        for rez in cikislar:
            iid = f"c_{rez.no}"
            satirlar.append((iid, ("Çıkış", rez.no, rez.musteri.tam_ad, rez.oda_no, rez.kisi)))
            etiketler[iid] = "cikis"

        self.hareket_tablo.doldur(satirlar, etiketler=etiketler)
        self.hareket_sayac_lbl.config(text=f"{len(satirlar)} hareket")

    def _son_rezervasyonlari_doldur(self):
        """En son oluşturulan 8 rezervasyonu tabloya yazar."""
        son_kayitlar = list(reversed(self.app.otel.rezervasyonlar))[:8]
        satirlar = []
        etiketler = {}
        for rez in son_kayitlar:
            tarih_aralik = f"{rez.giris.strftime('%d.%m')} › {rez.cikis.strftime('%d.%m.%y')}"
            satirlar.append(
                (
                    rez.no,
                    (
                        rez.no,
                        rez.musteri.tam_ad,
                        rez.oda_no,
                        tarih_aralik,
                        para_formatla(rez.toplam),
                        rez.durum,
                    ),
                )
            )
            etiketler[rez.no] = "aktif" if rez.aktif_mi() else "iptal"

        self.son_rez_tablo.doldur(satirlar, etiketler=etiketler)
        self.son_rez_sayac_lbl.config(text=f"Son {len(satirlar)} kayıt")

    def yenile(self):
        """Tarih alanını doğrular ve tüm kartları o tarihe göre günceller."""
        try:
            tarih = dogrulama.tarih_coz(self.tarih_entry.get())
            ozet = self.app.istatistik.ozet(tarih)
        except OtelHatasi as e:
            messagebox.showerror("Tarih Hatası", str(e))
            return

        self.kart_degerleri["toplam_oda"].config(text=str(ozet["toplam_oda"]))
        self.kart_degerleri["dolu_oda"].config(text=str(ozet["dolu_oda"]))
        self.kart_degerleri["bos_oda"].config(text=str(ozet["bos_oda"]))
        self.kart_degerleri["doluluk_orani"].config(text=f"%{ozet['doluluk_orani']}")
        self.kart_degerleri["aktif_rezervasyon"].config(text=str(ozet["aktif_rezervasyon"]))
        self.kart_degerleri["toplam_musteri"].config(text=str(ozet["toplam_musteri"]))
        self.kart_degerleri["toplam_gelir"].config(text=para_formatla(ozet["toplam_gelir"]))

        self._hareketleri_doldur(tarih)
        self._son_rezervasyonlari_doldur()
