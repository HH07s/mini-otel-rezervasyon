class Oda:
    def __init__(self, no, tip, kapasite, fiyat):
        self.no = no
        self.tip = tip
        self.kapasite = kapasite
        self.fiyat = fiyat

    def to_dict(self):
        return {"no": self.no,
                "tip": self.tip,
                "kapasite": self.kapasite,
                "fiyat": self.fiyat,}

    @classmethod
    def from_dict(cls, d):
            return cls(d["no"], d["tip"], d["kapasite"], d["fiyat"])

    def __str__(self):
        return f"{self.no} - {self.tip} - ({self.kapasite} kişi) - ({self.fiyat} TL)"
        