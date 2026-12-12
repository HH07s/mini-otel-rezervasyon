# Tüm ekranların paylaştığı ortak Tkinter bileşenleri, stil ayarları ve yardımcı fonksiyonlar.
# Kod tekrarını önlemek için taban sayfa sınıfı (Sayfa) ve tablo bileşeni (Tablo) burada tanımlanır.

import os
import tkinter as tk
from tkinter import ttk

import config

# Sade ve okunaklı arayüz için sabit beyaz arka plan rengi
ARKA_PLAN = "#FFFFFF"


def stil_ayarla(kok):
    """Uygulama genelindeki ttk bileşenlerinin görünümünü ayarlar.

    Linux ve diğer sistemlerde beyaz arka planın düzgün görünmesi için
    uygunsa 'clam' temasını seçer ve okunaklı temel fontları uygular.
    """
    stil = ttk.Style(kok)
    if "clam" in stil.theme_names():
        stil.theme_use("clam")

    temel_font = ("Sans", 10)
    baslik_font = ("Sans", 10, "bold")

    # Çerçeve ve etiketlerin tamamını beyaz arka plana sabitliyoruz
    stil.configure("TFrame", background=ARKA_PLAN)
    stil.configure("TLabel", background=ARKA_PLAN, foreground="#000000", font=temel_font)
    stil.configure("TLabelframe", background=ARKA_PLAN)
    stil.configure("TLabelframe.Label", background=ARKA_PLAN, foreground="#000000", font=baslik_font)

    # Sekme ve buton görünümleri
    stil.configure("TNotebook", background=ARKA_PLAN)
    stil.configure("TNotebook.Tab", font=temel_font, padding=(10, 4))
    stil.configure("TButton", font=temel_font, padding=(8, 4))

    # Tablo (Treeview) satır yüksekliği ve renk ayarları
    stil.configure(
        "Treeview",
        background=ARKA_PLAN,
        fieldbackground=ARKA_PLAN,
        foreground="#000000",
        font=temel_font,
        rowheight=26,
    )
    stil.configure("Treeview.Heading", font=baslik_font)


class Sayfa(tk.Frame):
    """Tüm ekranların türediği ortak taban sınıf (kalıtım ve polimorfizm).

    App sınıfı hangi sayfanın açık olduğunu bilmeden her ekran değişiminde
    bu sınıftan miras alınan `yenile()` metodunu çağırır.
    """

    def __init__(self, ebeveyn, app):
        super().__init__(ebeveyn, bg=ARKA_PLAN)
        self.app = app

    def yenile(self):
        """Sayfa ekrana getirildiğinde güncel verileri yüklemek için alt sınıflarca ezilir."""
        pass


class Tablo(tk.Frame):
    """Tekrar kullanılabilir ttk.Treeview + dikey kaydırma çubuğu bileşeni."""

    def __init__(
        self,
        ebeveyn,
        sutunlar,
        basliklar,
        genislikler=None,
        yukseklik=12,
        secim_komutu=None,
    ):
        super().__init__(ebeveyn, bg=ARKA_PLAN)

        self.agac = ttk.Treeview(
            self,
            columns=sutunlar,
            show="headings",
            height=yukseklik,
            selectmode="browse",
        )

        # Her sütunun başlığını ve piksel genişliğini ayarlıyoruz
        for indeks, (sutun, baslik) in enumerate(zip(sutunlar, basliklar)):
            genislik = genislikler[indeks] if genislikler and indeks < len(genislikler) else 120
            self.agac.heading(sutun, text=baslik)
            self.agac.column(sutun, width=genislik, minwidth=60, anchor="center")

        # Dikey kaydırma çubuğu (Scrollbar) ile tabloyu yan yana paketliyoruz
        self.kaydirma = ttk.Scrollbar(self, orient="vertical", command=self.agac.yview)
        self.agac.configure(yscrollcommand=self.kaydirma.set)

        self.agac.pack(side="left", fill="both", expand=True)
        self.kaydirma.pack(side="right", fill="y")

        # Satır seçildiğinde dışarıdan verilen geri çağırma fonksiyonunu çalıştırıyoruz
        if secim_komutu is not None:
            self.agac.bind("<<TreeviewSelect>>", lambda _olay: secim_komutu())

    def temizle(self):
        """Tablodaki tüm mevcut satırları siler."""
        for kayit_id in self.agac.get_children():
            self.agac.delete(kayit_id)

    def _benzersiz_iid_uret(self, aday_iid, sira):
        """Treeview içinde aynı iid iki kez gelirse çakışmayı önler."""
        if not self.agac.exists(aday_iid):
            return aday_iid
        yedek = str(sira)
        while self.agac.exists(yedek):
            yedek = f"{yedek}_"
        return yedek

    def doldur(self, satirlar, iidler=None):
        """Tabloyu temizleyip yeni satırları ekler.

        Not: Treeview.item(id)['values'] telefon gibi başı sıfırlı metinleri
        sayıya çevirebildiği için satır kimliği `iid` olarak saklanır.
        """
        self.temizle()

        if iidler is not None:
            for sira, (satir, iid) in enumerate(zip(satirlar, iidler)):
                gercek_iid = self._benzersiz_iid_uret(str(iid), sira)
                self.agac.insert("", "end", iid=gercek_iid, values=satir)
            return

        for sira, satir in enumerate(satirlar):
            if isinstance(satir, dict):
                aday_iid = str(satir["iid"])
                degerler = satir["degerler"]
            else:
                degerler = satir
                aday_iid = str(satir[0]) if len(satir) > 0 else str(sira)

            gercek_iid = self._benzersiz_iid_uret(aday_iid, sira)
            self.agac.insert("", "end", iid=gercek_iid, values=degerler)

    def secili_iid(self):
        """Seçili satırın metin kimliğini (iid) döndürür; seçim yoksa None döner."""
        secim = self.agac.selection()
        return secim[0] if secim else None

    def secili_degerler(self):
        """Seçili satırın hücre değerlerini demet (tuple) olarak döndürür."""
        iid = self.secili_iid()
        if iid is None:
            return None
        return self.agac.item(iid, "values")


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

    def __init__(self, ebeveyn, genislik=400, yukseklik=250):
        super().__init__(ebeveyn, bg=ARKA_PLAN)

        # Tkinter, PhotoImage nesnesine Python tarafında referans tutulmazsa
        # görseli bellekten siler ve ekranda boş alan kalır. Bu yüzden yüklenen
        # görseller tip bazında bu sözlükte saklanır (aynı dosya tekrar okunmaz).
        self._onbellek = {}
        self._gorseller = []
        self._sira = 0

        # Görsel yokken de alanın boyutu değişmesin diye sabit piksel boyutlu çerçeve
        cerceve = tk.Frame(
            self, width=genislik, height=yukseklik, bg="#F2F2F2",
            highlightthickness=1, highlightbackground="#CCCCCC",
        )
        cerceve.pack()
        cerceve.pack_propagate(False)

        self.gorsel_etiketi = tk.Label(cerceve, bg="#F2F2F2", fg="#666666", font=("Sans", 10))
        self.gorsel_etiketi.pack(fill="both", expand=True)

        gezinme = tk.Frame(self, bg=ARKA_PLAN)
        gezinme.pack(fill="x", pady=(6, 0))

        self.geri_buton = ttk.Button(gezinme, text="◀ Önceki", command=self.onceki)
        self.geri_buton.pack(side="left")

        self.sayac_etiketi = tk.Label(gezinme, text="", bg=ARKA_PLAN, fg="#000000")
        self.sayac_etiketi.pack(side="left", expand=True)

        self.ileri_buton = ttk.Button(gezinme, text="Sonraki ▶", command=self.sonraki)
        self.ileri_buton.pack(side="right")

        self.temizle()

    def _gorsel_yukle(self, yol):
        """PNG dosyasını PhotoImage olarak yükler; dosya yoksa veya bozuksa None döner."""
        try:
            return tk.PhotoImage(file=yol)
        except tk.TclError:
            return None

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
        self.geri_buton.state(["disabled"])
        self.ileri_buton.state(["disabled"])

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
        durum = ["!disabled"] if len(self._gorseller) > 1 else ["disabled"]
        self.geri_buton.state(durum)
        self.ileri_buton.state(durum)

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


def form_alani(ebeveyn, etiket, satir, varsayilan="", gizli=False, genislik=25):
    """Verilen satırda solda Label, sağda Entry oluşturur ve Entry bileşenini döndürür."""
    etiket_bileseni = tk.Label(ebeveyn, text=etiket, bg=ARKA_PLAN, anchor="w")
    etiket_bileseni.grid(row=satir, column=0, sticky="w", padx=6, pady=4)

    girdi = tk.Entry(
        ebeveyn,
        width=genislik,
        show="*" if gizli else "",
        bg=ARKA_PLAN,
    )
    girdi.grid(row=satir, column=1, sticky="ew", padx=6, pady=4)

    if varsayilan is not None and str(varsayilan) != "":
        girdi.insert(0, str(varsayilan))

    return girdi


def tarih_formatla(tarih_nesnesi):
    """datetime.date nesnesini ekranda gösterilecek 'GG.AA.YYYY' metnine çevirir."""
    if tarih_nesnesi is None:
        return ""
    return tarih_nesnesi.strftime(config.EKRAN_TARIH_FORMATI)
