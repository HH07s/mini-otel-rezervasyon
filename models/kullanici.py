from models.musteri import Musteri


class Kullanici:
    """Sisteme kayıt olmuş müşteri hesabı.

    Telefon numarası kullanıcı adı olarak kullanılır (her telefonla tek hesap açılabilir).
    Şifrenin kendisi değil, rastgele "tuz" eklenmiş SHA-256 özeti saklanır.
    """

    def __init__(self, ad, soyad, telefon, sifre_ozeti, tuz, olusturma=""):
        self.ad = ad
        self.soyad = soyad
        self.telefon = telefon
        self.sifre_ozeti = sifre_ozeti
        self.tuz = tuz
        self.olusturma = olusturma

    @property
    def tam_ad(self):
        return f"{self.ad} {self.soyad}"

    def musteri(self):
        """Rezervasyona yazılacak Musteri nesnesini hesap bilgilerinden üretir."""
        return Musteri(self.ad, self.soyad, self.telefon)

    def to_dict(self):
        return {
            "ad": self.ad,
            "soyad": self.soyad,
            "telefon": self.telefon,
            "sifre_ozeti": self.sifre_ozeti,
            "tuz": self.tuz,
            "olusturma": self.olusturma,
        }

    @classmethod
    def from_dict(cls, d):
        return cls(d["ad"], d["soyad"], d["telefon"], d["sifre_ozeti"], d["tuz"], d.get("olusturma", ""))

    def __str__(self):
        return f"{self.tam_ad} - {self.telefon}"
