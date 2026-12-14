"""Rezervasyon yapan müşterinin bilgilerini tutan veri modeli."""

class Musteri:
    """Müşterinin adı, soyadı ve telefon numarası."""
    def __init__(self, ad, soyad, telefon):
        """Müşteri bilgilerini saklar."""
        self.ad = ad
        self.soyad = soyad
        self.telefon = telefon

    @property
    def tam_ad(self):
        """'Ad Soyad' biçiminde tam adı döndürür."""
        return f"{self.ad} {self.soyad}"

    def to_dict(self):
        """JSON'a yazmak için müşteriyi sözlüğe çevirir."""
        return {"ad": self.ad,
                "soyad": self.soyad,
                "telefon": self.telefon,}
    
    @classmethod
    def from_dict(cls, d):
        """JSON'dan okunan sözlükten Musteri nesnesi oluşturur."""
        return cls(d["ad"], d["soyad"], d["telefon"])

    def __str__(self):
        """Müşteriyi 'Ad Soyad - telefon' biçiminde gösterir."""
        return f"{self.tam_ad} - {self.telefon}"
