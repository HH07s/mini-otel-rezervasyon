class Musteri:
    def __init__(self, ad, soyad, telefon):
        self.ad = ad
        self.soyad = soyad
        self.telefon = telefon

    @property
    def tam_ad(self):
        return f"{self.ad} {self.soyad}"

    def to_dict(self):
        return {"ad": self.ad,
                "soyad": self.soyad,
                "telefon": self.telefon,}
    
    @classmethod
    def from_dict(cls, d):
        return cls(d["ad"], d["soyad"], d["telefon"])

    def __str__(self):
        return f"{self.tam_ad} - {self.telefon}"
