# Yönetici gelir ve istatistik ekranı.
# Rezervasyon sayıları, iptaller hariç toplam aktif gelir, popüler oda/tip ve aylık/tiplere göre gelir gösterilir.

import tkinter as tk
from tkinter import ttk

from ui.ortak import ARKA_PLAN, Sayfa, Tablo


class IstatistikSayfasi(Sayfa):
    """Genel gelir özetini, en popüler oda/tipleri ve gruplanmış gelir tablolarını sunar."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app)
        self.ozet_degerleri = {}

        # Üst başlık ve sağ üst Yenile butonu
        ust_satir = tk.Frame(self, bg=ARKA_PLAN)
        ust_satir.pack(fill="x", padx=10, pady=(6, 8))

        tk.Label(
            ust_satir,
            text="Gelir ve İstatistikler",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 13, "bold"),
            anchor="w",
        ).pack(side="left")

        ttk.Button(
            ust_satir,
            text="Yenile",
            command=self.yenile,
        ).pack(side="right")

        # Üst özet bölümü
        ozet_cerceve = tk.LabelFrame(
            self,
            text="Rezervasyon ve Gelir Özeti",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 10, "bold"),
            padx=12,
            pady=10,
        )
        ozet_cerceve.pack(fill="x", padx=10, pady=(0, 10))
        for sutun in range(3):
            ozet_cerceve.grid_columnconfigure(sutun, weight=1)

        ozet_alanlari = [
            ("toplam", "Toplam Rezervasyon"),
            ("aktif", "Aktif Rezervasyon"),
            ("iptal", "İptal Edilen Rezervasyon"),
            ("gelir", "Toplam Aktif Gelir (İptaller Hariç)"),
            ("populer_tip", "En Çok Tercih Edilen Oda Tipi"),
            ("populer_oda", "En Fazla Rezervasyon Yapılan Oda"),
        ]

        for indeks, (anahtar, etiket_metni) in enumerate(ozet_alanlari):
            satir = indeks // 3
            sutun = indeks % 3
            kutu = tk.Frame(ozet_cerceve, bg=ARKA_PLAN, bd=1, relief="solid", padx=10, pady=8)
            kutu.grid(row=satir, column=sutun, sticky="nsew", padx=5, pady=5)

            tk.Label(
                kutu,
                text=etiket_metni,
                bg=ARKA_PLAN,
                fg="#000000",
                font=("Sans", 9),
                anchor="w",
            ).pack(fill="x")

            degisken = tk.StringVar(value="-")
            self.ozet_degerleri[anahtar] = degisken
            tk.Label(
                kutu,
                textvariable=degisken,
                bg=ARKA_PLAN,
                fg="#000000",
                font=("Sans", 12, "bold"),
                anchor="w",
            ).pack(fill="x", pady=(4, 0))

        # Alt iki yan yana gruplama tablosu
        alt_cerceve = tk.Frame(self, bg=ARKA_PLAN)
        alt_cerceve.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        alt_cerceve.grid_columnconfigure(0, weight=1)
        alt_cerceve.grid_columnconfigure(1, weight=1)
        alt_cerceve.grid_rowconfigure(0, weight=1)

        tip_kutu = tk.LabelFrame(
            alt_cerceve,
            text="Oda Türlerine Göre Gelir",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 10, "bold"),
            padx=8,
            pady=8,
        )
        tip_kutu.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        self.tip_tablo = Tablo(
            tip_kutu,
            sutunlar=("tip", "gelir"),
            basliklar=("Oda Tipi", "Toplam Gelir (TL)"),
            genislikler=(160, 140),
            yukseklik=12,
        )
        self.tip_tablo.pack(fill="both", expand=True)

        aylik_kutu = tk.LabelFrame(
            alt_cerceve,
            text="Aylık Gelir Raporu",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 10, "bold"),
            padx=8,
            pady=8,
        )
        aylik_kutu.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        self.aylik_tablo = Tablo(
            aylik_kutu,
            sutunlar=("ay", "gelir"),
            basliklar=("Ay (YYYY-AA)", "Toplam Gelir (TL)"),
            genislikler=(160, 140),
            yukseklik=12,
        )
        self.aylik_tablo.pack(fill="both", expand=True)

    def yenile(self):
        """IstatistikServisi metotlarını çağırıp özet kutularını ve iki tabloyu günceller."""
        sayilar = self.app.istatistik.rez_sayilari()
        gelir = self.app.istatistik.toplam_gelir()
        populer_tip = self.app.istatistik.en_populer_oda_tipi()
        populer_oda = self.app.istatistik.en_cok_rezerve_oda()

        self.ozet_degerleri["toplam"].set(str(sayilar["toplam"]))
        self.ozet_degerleri["aktif"].set(str(sayilar["aktif"]))
        self.ozet_degerleri["iptal"].set(str(sayilar["iptal"]))
        self.ozet_degerleri["gelir"].set(f"{gelir} TL")
        self.ozet_degerleri["populer_tip"].set(populer_tip or "Henüz veri yok")
        self.ozet_degerleri["populer_oda"].set(
            f"Oda {populer_oda}" if populer_oda is not None else "Henüz veri yok"
        )

        tipe_gore = self.app.istatistik.tipe_gore_gelir()
        self.tip_tablo.doldur(
            [(tip, f"{tutar} TL") for tip, tutar in tipe_gore.items()],
            iidler=list(tipe_gore.keys()),
        )

        aylik = self.app.istatistik.aylik_gelir()
        self.aylik_tablo.doldur(
            [(ay, f"{tutar} TL") for ay, tutar in aylik.items()],
            iidler=list(aylik.keys()),
        )
