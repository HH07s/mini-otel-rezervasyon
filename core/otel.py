class Otel:
    #Barışın yazdığı metotlar gelcek

    @staticmethod
    def tarihler_cakisiyor_mu(giris1, cikis1, giris2, cikis2):
        return giris1 < cikis2 and giris2 < cikis1

    @staticmethod
    def gece_sayisi(giris, cikis):
        return (cikis - giris).days

    @staticmethod
    def ucret_hesapla(oda, giris, cikis):
        gece = Otel.gece_sayisi(giris, cikis)
        toplam = gece * oda.fiyat
        return gece, toplam