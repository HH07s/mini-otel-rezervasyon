"""Otel odasını temsil eden veri modeli."""

class Oda:
    """Oda numarası, tipi (Tek/Çift/Aile/Suit), kişi kapasitesi ve gecelik fiyatı."""
    def __init__(self, no, tip, kapasite, fiyat):
        """Oda bilgilerini saklar."""
        self.no = no
        self.tip = tip
        self.kapasite = kapasite
        self.fiyat = fiyat

    def to_dict(self):
        """JSON'a yazmak için odayı sözlüğe çevirir."""
        return {"no": self.no,
                "tip": self.tip,
                "kapasite": self.kapasite,
                "fiyat": self.fiyat,}

    @classmethod
    def from_dict(cls, d):
            """JSON'dan okunan sözlükten Oda nesnesi oluşturur."""
            return cls(d["no"], d["tip"], d["kapasite"], d["fiyat"])

    def __str__(self):
        """Odayı 'no - tip - (kapasite) - (fiyat)' biçiminde gösterir."""
        return f"{self.no} - {self.tip} - ({self.kapasite} kişi) - ({self.fiyat} TL)"
        