# Yönetici günlük doluluk ve konaklayan müşteriler ekranı.
# Seçilen tarihteki dolu/boş odalar, doluluk yüzdesi ve oteldeki müşteriler IstatistikServisi'nden alınır.

from datetime import date
import tkinter as tk
from tkinter import messagebox, ttk

from core import dogrulama
from core.hatalar import OtelHatasi
from ui.ortak import ARKA_PLAN, Sayfa, Tablo, tarih_formatla


class DolulukSayfasi(Sayfa):
    """Belirli bir tarihteki oda doluluk durumunu ve konaklayan misafirleri listeler."""

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, app)

        baslik = tk.Label(
            self,
            text="Günlük Doluluk Durumu",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 13, "bold"),
            anchor="w",
        )
        baslik.pack(fill="x", padx=10, pady=(6, 8))

        # Üst tarih sorgu çubuğu
        ust_cubuk = tk.Frame(self, bg=ARKA_PLAN, bd=1, relief="solid", padx=10, pady=8)
        ust_cubuk.pack(fill="x", padx=10, pady=(0, 8))

        tk.Label(
            ust_cubuk,
            text="Tarih (GG.AA.YYYY):",
            bg=ARKA_PLAN,
            fg="#000000",
        ).pack(side="left", padx=(0, 6))

        self.tarih_girdi = tk.Entry(ust_cubuk, width=14, bg=ARKA_PLAN)
        self.tarih_girdi.insert(0, tarih_formatla(date.today()))
        self.tarih_girdi.pack(side="left", padx=(0, 8))
        self.tarih_girdi.bind("<Return>", lambda _olay: self._sorgula())

        ttk.Button(
            ust_cubuk,
            text="Sorgula",
            command=self._sorgula,
        ).pack(side="left", padx=(0, 6))

        ttk.Button(
            ust_cubuk,
            text="Bugün",
            command=self._bugune_git,
        ).pack(side="left")

        # Doluluk oranı göstergesi (etiket + ilerleme çubuğu)
        gosterge_cerceve = tk.Frame(self, bg=ARKA_PLAN, bd=1, relief="solid", padx=10, pady=8)
        gosterge_cerceve.pack(fill="x", padx=10, pady=(0, 8))

        self.oran_etiketi = tk.Label(
            gosterge_cerceve,
            text="Doluluk Oranı: %0.0",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 10, "bold"),
            anchor="w",
        )
        self.oran_etiketi.pack(fill="x", pady=(0, 4))

        self.ilerleme = ttk.Progressbar(
            gosterge_cerceve,
            orient="horizontal",
            mode="determinate",
            maximum=100,
        )
        self.ilerleme.pack(fill="x")

        # Orta bölüm: Dolu Odalar (sol) ve Boş Odalar (sağ) yan yana
        orta_cerceve = tk.Frame(self, bg=ARKA_PLAN)
        orta_cerceve.pack(fill="both", expand=True, padx=10, pady=(0, 8))
        orta_cerceve.grid_columnconfigure(0, weight=1)
        orta_cerceve.grid_columnconfigure(1, weight=1)
        orta_cerceve.grid_rowconfigure(0, weight=1)

        dolu_kutu = tk.LabelFrame(
            orta_cerceve,
            text="Dolu Odalar",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 10, "bold"),
            padx=6,
            pady=6,
        )
        dolu_kutu.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        self.dolu_tablo = Tablo(
            dolu_kutu,
            sutunlar=("no", "tip", "kapasite", "fiyat"),
            basliklar=("Oda No", "Oda Tipi", "Kapasite", "Fiyat (TL)"),
            genislikler=(70, 120, 70, 95),
            yukseklik=7,
        )
        self.dolu_tablo.pack(fill="both", expand=True)

        bos_kutu = tk.LabelFrame(
            orta_cerceve,
            text="Boş Odalar",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 10, "bold"),
            padx=6,
            pady=6,
        )
        bos_kutu.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        self.bos_tablo = Tablo(
            bos_kutu,
            sutunlar=("no", "tip", "kapasite", "fiyat"),
            basliklar=("Oda No", "Oda Tipi", "Kapasite", "Fiyat (TL)"),
            genislikler=(70, 120, 70, 95),
            yukseklik=7,
        )
        self.bos_tablo.pack(fill="both", expand=True)

        # Alt bölüm: Seçili tarihte otelde konaklayan müşteriler
        musteri_kutu = tk.LabelFrame(
            self,
            text="Seçili Tarihte Otelde Konaklayan Müşteriler",
            bg=ARKA_PLAN,
            fg="#000000",
            font=("Sans", 10, "bold"),
            padx=6,
            pady=6,
        )
        musteri_kutu.pack(fill="both", expand=True, padx=10, pady=(0, 8))

        self.musteri_tablo = Tablo(
            musteri_kutu,
            sutunlar=("rez_no", "musteri", "telefon", "oda_no", "giris", "cikis", "kisi"),
            basliklar=("Rez No", "Müşteri", "Telefon", "Oda No", "Giriş", "Çıkış", "Kişi"),
            genislikler=(80, 140, 110, 65, 95, 95, 55),
            yukseklik=7,
        )
        self.musteri_tablo.pack(fill="both", expand=True)

    def _bugune_git(self):
        """Tarih girişini bugüne çevirir ve doluluk verilerini yeniden sorgular."""
        self.tarih_girdi.delete(0, "end")
        self.tarih_girdi.insert(0, tarih_formatla(date.today()))
        self._sorgula()

    def _sorgula(self):
        """Girilen tarihi çözer, istatistik servisinden doluluk bilgilerini alıp tabloları günceller."""
        try:
            tarih = dogrulama.tarih_coz(self.tarih_girdi.get())
            dolu = self.app.istatistik.dolu_odalar(tarih)
            bos = self.app.istatistik.bos_odalar(tarih)
            oran = self.app.istatistik.doluluk_orani(tarih)
            musteriler = self.app.istatistik.oteldeki_musteriler(tarih)
        except OtelHatasi as e:
            messagebox.showerror("Hata", str(e))
            return

        toplam_oda = len(dolu) + len(bos)
        self.oran_etiketi.config(
            text=f"Doluluk Oranı: %{oran}  (Dolu: {len(dolu)} / Toplam: {toplam_oda} Oda)"
        )
        self.ilerleme["value"] = oran

        self.dolu_tablo.doldur(
            [(oda.no, oda.tip, oda.kapasite, f"{oda.fiyat} TL") for oda in dolu],
            iidler=[str(oda.no) for oda in dolu],
        )
        self.bos_tablo.doldur(
            [(oda.no, oda.tip, oda.kapasite, f"{oda.fiyat} TL") for oda in bos],
            iidler=[str(oda.no) for oda in bos],
        )
        self.musteri_tablo.doldur(
            [
                (
                    rez.no,
                    rez.musteri.tam_ad,
                    rez.musteri.telefon,
                    rez.oda_no,
                    tarih_formatla(rez.giris),
                    tarih_formatla(rez.cikis),
                    rez.kisi,
                )
                for rez in musteriler
            ],
            iidler=[rez.no for rez in musteriler],
        )

    def yenile(self):
        """Sayfa açıldığında mevcut tarihe göre (boşsa bugüne düşerek) tabloları günceller."""
        if not self.tarih_girdi.get().strip():
            self.tarih_girdi.insert(0, tarih_formatla(date.today()))
        self._sorgula()
