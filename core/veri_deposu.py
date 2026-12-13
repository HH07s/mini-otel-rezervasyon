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


class VeriDeposu:
    """JSON dosyalarından okuma ve yazma işlemlerini yöneten veri katmanı."""

    def __init__(self, klasor=None):
        if klasor is None:
            self.odalar_yolu = config.ODALAR_DOSYASI
            self.rezervasyonlar_yolu = config.REZERVASYONLAR_DOSYASI
            self.admin_yolu = config.ADMIN_DOSYASI
            self.kullanicilar_yolu = config.KULLANICILAR_DOSYASI
        else:
            self.odalar_yolu = os.path.join(klasor, "odalar.json")
            self.rezervasyonlar_yolu = os.path.join(klasor, "rezervasyonlar.json")
            self.admin_yolu = os.path.join(klasor, "admin.json")
            self.kullanicilar_yolu = os.path.join(klasor, "kullanicilar.json")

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
        veri = [oda.to_dict() for oda in odalar]
        self._json_yaz(self.odalar_yolu, veri)

    def rezervasyonlari_yukle(self):
        ham_veri = self._json_oku(self.rezervasyonlar_yolu)
        if not isinstance(ham_veri, list):
            return []

        try:
            return [Rezervasyon.from_dict(kayit) for kayit in ham_veri]
        except (KeyError, TypeError, ValueError):
            return []

    def rezervasyonlari_kaydet(self, rezervasyonlar):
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
        veri = [kullanici.to_dict() for kullanici in kullanicilar]
        self._json_yaz(self.kullanicilar_yolu, veri)

    def admin_bilgisi_yukle(self):
        ham_veri = self._json_oku(self.admin_yolu)
        if isinstance(ham_veri, dict) and "kullanici" in ham_veri and "sifre" in ham_veri:
            return ham_veri
        return dict(VARSAYILAN_ADMIN)
