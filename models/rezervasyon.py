"""Rezervasyon kaydını temsil eden veri modeli."""

from datetime import datetime

import config
from models.musteri import Musteri

class Rezervasyon:
    """Bir müşterinin belirli bir odayı belirli tarihler için ayırdığı kayıt.

    Gece sayısı ve toplam ücret, rezervasyon oluşturulurken Otel sınıfı tarafından hesaplanır.
    Durum 'Aktif' veya 'İptal' olabilir.
    """
    def __init__(self, no, musteri, oda_no, giris, cikis, kisi, gece, toplam, durum=config.DURUM_AKTIF, olusturma=""):
        """Rezervasyon bilgilerini saklar."""
        self.no = no
        self.musteri = musteri
        self.oda_no = oda_no
        self.giris = giris
        self.cikis = cikis
        self.kisi = kisi
        self.gece = gece
        self.toplam = toplam
        self.durum = durum
        self.olusturma = olusturma

    def aktif_mi(self):
        """Rezervasyon iptal edilmemişse True döndürür."""
        return self.durum == config.DURUM_AKTIF

    def iptal_et(self):
        """Rezervasyonun durumunu 'İptal' yapar."""
        self.durum = config.DURUM_IPTAL

    def tarihte_konakliyor_mu(self, tarih):
        """Müşteri verilen gece otelde kalıyorsa True döndürür (çıkış günü hariç)."""
        return self.giris <= tarih < self.cikis

    def to_dict(self):
        """JSON'a yazmak için rezervasyonu sözlüğe çevirir; tarihler metne dönüştürülür."""
        return { "no": self.no,
                 "musteri": self.musteri.to_dict(),
                 "oda_no": self.oda_no,
                 "giris": self.giris.strftime(config.DOSYA_TARIH_FORMATI),
                 "cikis": self.cikis.strftime(config.DOSYA_TARIH_FORMATI),
                 "kisi": self.kisi,
                 "gece": self.gece,
                 "toplam": self.toplam,
                 "durum": self.durum,
                 "olusturma": self.olusturma, }

    @classmethod
    def from_dict(cls, d):
        """JSON'dan okunan sözlükten Rezervasyon nesnesi oluşturur; tarihleri date'e çevirir."""
        giris = datetime.strptime(d["giris"], config.DOSYA_TARIH_FORMATI).date()
        cikis = datetime.strptime(d["cikis"], config.DOSYA_TARIH_FORMATI).date()
        musteri = Musteri.from_dict(d["musteri"])
        return cls(
            d["no"], musteri, d["oda_no"], giris, cikis, d["kisi"],
            d["gece"], d["toplam"], d["durum"], d.get("olusturma", ""),)

    def __str__(self):
        """Rezervasyonun tek satırlık özetini döndürür."""
        return (f"{self.no} | {self.musteri.tam_ad} | Oda {self.oda_no} | " f"{self.giris} -> {self.cikis} | {self.durum}")