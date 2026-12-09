from datetime import datetime

import config
from models.musteri import Musteri

class Rezervasyon:
    def __init__(self, no, musteri, oda_no, giris, cikis, kisi, gece, toplam, durum=config.DURUM_AKTIF, olusturma=""):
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
        return self.durum == config.DURUM_AKTIF

    def iptal_et(self):
        self.durum = config.DURUM_IPTAL

    def tarihte_konakliyor_mu(self, tarih):
        return self.giris <= tarih < self.cikis

    def to_dict(self):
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
        giris = datetime.strptime(d["giris"], config.DOSYA_TARIH_FORMATI).date()
        cikis = datetime.strptime(d["cikis"], config.DOSYA_TARIH_FORMATI).date()
        musteri = Musteri.from_dict(d["musteri"])
        return cls(
            d["no"], musteri, d["oda_no"], giris, cikis, d["kisi"],
            d["gece"], d["toplam"], d["durum"], d.get("olusturma", ""),)

    def __str__(self):
        return (f"{self.no} | {self.musteri.tam_ad} | Oda {self.oda_no} | " f"{self.giris} -> {self.cikis} | {self.durum}")