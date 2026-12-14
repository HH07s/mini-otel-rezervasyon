"""JSON dosyalarıyla okuma/yazma yapan veri katmanı (VeriDeposu).

Odalar, rezervasyonlar, yönetici bilgisi, müşteri hesapları ve yorumlar ayrı JSON
dosyalarında tutulur. Dosya yoksa veya bozuksa program çökmez; varsayılan değerlerle açılır.
"""

import json
import os

import config
from models.kullanici import Kullanici
from models.oda import Oda
from models.rezervasyon import Rezervasyon

VARSAYILAN_ADMIN = {
    "kullanici": "admin",
    "sifre": "03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4",
}

VARSAYILAN_YORUMLAR = [
    {
        "id": "YR-0001",
        "rez_no": "RZ-0001",
        "yazar": "Selin & Emre Karaca",
        "telefon": "",
        "bas_harfler": "SK",
        "oda_tipi": "Suit",
        "etiket": "Doğrulanmış Misafir",
        "puan": 5,
        "yorum": "Gün batımında deniz manzaralı suitimizle unutulmaz bir balayı yaşadık.",
        "tarih": "2026-11-18",
        "gorsel": ["assets/gallery/big_03.png", "assets/gallery/small_03.png"],
    },
    {
        "id": "YR-0002",
        "rez_no": "RZ-0002",
        "yazar": "Zeynep Arslan",
        "telefon": "",
        "bas_harfler": "ZA",
        "oda_tipi": "Çift Kişilik",
        "etiket": "Doğrulanmış Misafir",
        "puan": 5,
        "yorum": "Sonsuzluk havuzu ve aromaterapi spa ritüeli tüm yılın yorgunluğunu aldı.",
        "tarih": "2026-12-04",
        "gorsel": ["assets/gallery/big_07.png", "assets/gallery/small_07.png"],
    },
    {
        "id": "YR-0003",
        "rez_no": "RZ-0003",
        "yazar": "Murat Demir",
        "telefon": "",
        "bas_harfler": "MD",
        "oda_tipi": "Aile Odası",
        "etiket": "Doğrulanmış Misafir",
        "puan": 5,
        "yorum": "3D kat planından seçtiğimiz aile odası tatilimizi çok kolaylaştırdı.",
        "tarih": "2026-11-29",
        "gorsel": ["assets/odalar/aile_1.png", "assets/gallery/small_04.png"],
    },
    {
        "id": "YR-0004",
        "rez_no": "RZ-0004",
        "yazar": "Deniz Kaya",
        "telefon": "",
        "bas_harfler": "DK",
        "oda_tipi": "Çift Kişilik",
        "etiket": "Doğrulanmış Misafir",
        "puan": 5,
        "yorum": "Ege mutfağının taze lezzetleri ve 7/24 güler yüzlü resepsiyon harikaydı.",
        "tarih": "2026-11-22",
        "gorsel": ["assets/gallery/big_05.png", "assets/gallery/small_05.png"],
    },
    {
        "id": "YR-0005",
        "rez_no": "RZ-0005",
        "yazar": "Elif Aydın",
        "telefon": "",
        "bas_harfler": "EA",
        "oda_tipi": "Suit",
        "etiket": "Doğrulanmış Misafir",
        "puan": 5,
        "yorum": "Mavi bayraklı sakin kumsalı ve ahşap iskelesiyle huzur arayanlar için birebir.",
        "tarih": "2026-11-12",
        "gorsel": ["assets/gallery/big_06.png", "assets/gallery/small_06.png"],
    },
    {
        "id": "YR-0006",
        "rez_no": "RZ-0006",
        "yazar": "Burak Şahin",
        "telefon": "",
        "bas_harfler": "BŞ",
        "oda_tipi": "Tek Kişilik",
        "etiket": "Doğrulanmış Misafir",
        "puan": 5,
        "yorum": "Sabah kahvemizi panoramik terasta içmek her kuruşuna değen bir ayrıcalıktı.",
        "tarih": "2026-12-03",
        "gorsel": ["assets/gallery/big_08.png", "assets/gallery/small_08.png"],
    },
]


class VeriDeposu:
    """JSON dosyalarından okuma ve yazma işlemlerini yöneten veri katmanı."""

    def __init__(self, klasor=None):
        """Dosya yollarını belirler.

        klasor verilmezse config.py'deki gerçek veri dosyaları, verilirse (testlerde)
        o klasördeki dosyalar kullanılır.
        """
        if klasor is None:
            self.odalar_yolu = config.ODALAR_DOSYASI
            self.rezervasyonlar_yolu = config.REZERVASYONLAR_DOSYASI
            self.admin_yolu = config.ADMIN_DOSYASI
            self.kullanicilar_yolu = config.KULLANICILAR_DOSYASI
            self.yorumlar_yolu = config.YORUMLAR_DOSYASI
        else:
            self.odalar_yolu = os.path.join(klasor, "odalar.json")
            self.rezervasyonlar_yolu = os.path.join(klasor, "rezervasyonlar.json")
            self.admin_yolu = os.path.join(klasor, "admin.json")
            self.kullanicilar_yolu = os.path.join(klasor, "kullanicilar.json")
            self.yorumlar_yolu = os.path.join(klasor, "yorumlar.json")

    @staticmethod
    def _varsayilan_odalar():
        """Oda dosyası yoksa veya bozuksa kullanılacak 20 varsayılan oda."""
        return [
            Oda(101, "Tek Kişilik", 1, 1500),
            Oda(102, "Tek Kişilik", 1, 1500),
            Oda(103, "Tek Kişilik", 1, 1500),
            Oda(104, "Tek Kişilik", 1, 1500),
            Oda(105, "Tek Kişilik", 1, 1500),
            Oda(201, "Çift Kişilik", 2, 2700),
            Oda(202, "Çift Kişilik", 2, 2700),
            Oda(203, "Çift Kişilik", 2, 2700),
            Oda(204, "Çift Kişilik", 2, 2700),
            Oda(205, "Çift Kişilik", 2, 2700),
            Oda(206, "Çift Kişilik", 2, 2700),
            Oda(207, "Çift Kişilik", 2, 2700),
            Oda(301, "Aile Odası", 4, 5000),
            Oda(302, "Aile Odası", 4, 5000),
            Oda(303, "Aile Odası", 4, 5000),
            Oda(304, "Aile Odası", 4, 5000),
            Oda(305, "Aile Odası", 4, 5000),
            Oda(401, "Suit", 3, 7000),
            Oda(402, "Suit", 3, 7000),
            Oda(403, "Suit", 3, 7000),
        ]

    @staticmethod
    def _json_oku(yol):
        """JSON dosyasını okur; dosya yoksa veya JSON bozuksa None döndürür."""
        try:
            with open(yol, "r", encoding="utf-8") as dosya:
                return json.load(dosya)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return None

    @staticmethod
    def _json_yaz(yol, veri):
        """Veriyi Türkçe karakterleri koruyarak JSON dosyasına yazar."""
        klasor = os.path.dirname(yol)
        if klasor:
            os.makedirs(klasor, exist_ok=True)
        with open(yol, "w", encoding="utf-8") as dosya:
            json.dump(veri, dosya, ensure_ascii=False, indent=2)

    def odalari_yukle(self):
        """Odaları okur; dosya yoksa veya bozuksa 20 varsayılan odayı oluşturup kaydeder."""
        ham_veri = self._json_oku(self.odalar_yolu)
        if isinstance(ham_veri, list):
            try:
                return [Oda.from_dict(kayit) for kayit in ham_veri]
            except (KeyError, TypeError, ValueError):
                pass

        # Dosya yoksa ya da bozuksa 20 varsayılan odayla açılır ve dosyayı oluşturur.
        odalar = self._varsayilan_odalar()
        self.odalari_kaydet(odalar)
        return odalar

    def odalari_kaydet(self, odalar):
        """Oda listesini odalar.json dosyasına yazar."""
        veri = [oda.to_dict() for oda in odalar]
        self._json_yaz(self.odalar_yolu, veri)

    def rezervasyonlari_yukle(self):
        """Rezervasyonları okur; dosya yoksa veya bozuksa boş liste döndürür."""
        ham_veri = self._json_oku(self.rezervasyonlar_yolu)
        if not isinstance(ham_veri, list):
            return []

        try:
            return [Rezervasyon.from_dict(kayit) for kayit in ham_veri]
        except (KeyError, TypeError, ValueError):
            return []

    def rezervasyonlari_kaydet(self, rezervasyonlar):
        """Rezervasyon listesini rezervasyonlar.json dosyasına yazar."""
        veri = [rez.to_dict() for rez in rezervasyonlar]
        self._json_yaz(self.rezervasyonlar_yolu, veri)

    def kullanicilari_yukle(self):
        """Müşteri hesaplarını okur; dosya yoksa veya bozuksa boş liste döner."""
        ham_veri = self._json_oku(self.kullanicilar_yolu)
        if not isinstance(ham_veri, list):
            return []
        try:
            return [Kullanici.from_dict(kayit) for kayit in ham_veri]
        except (KeyError, TypeError, ValueError):
            return []

    def kullanicilari_kaydet(self, kullanicilar):
        """Müşteri hesaplarını kullanicilar.json dosyasına yazar."""
        veri = [kullanici.to_dict() for kullanici in kullanicilar]
        self._json_yaz(self.kullanicilar_yolu, veri)

    def admin_bilgisi_yukle(self):
        """Yönetici kullanıcı adı ve şifre özetini okur; yoksa varsayılan bilgiyi döndürür."""
        ham_veri = self._json_oku(self.admin_yolu)
        if isinstance(ham_veri, dict) and "kullanici" in ham_veri and "sifre" in ham_veri:
            return ham_veri
        return dict(VARSAYILAN_ADMIN)

    def yorumlari_yukle(self):
        """Misafir yorumlarını okur; dosya yoksa veya bozuksa başlangıç yorumlarını oluşturur."""
        ham_veri = self._json_oku(self.yorumlar_yolu)
        if isinstance(ham_veri, list) and all(isinstance(k, dict) and "yorum" in k for k in ham_veri):
            return ham_veri
        baslangic = [dict(y) for y in VARSAYILAN_YORUMLAR]
        self.yorumlari_kaydet(baslangic)
        return baslangic

    def yorumlari_kaydet(self, yorumlar):
        """Misafir yorumlarını yorumlar.json dosyasına yazar."""
        self._json_yaz(self.yorumlar_yolu, list(yorumlar))
