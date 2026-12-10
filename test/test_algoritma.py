from datetime import date

from core.otel import Otel
from models.oda import Oda


def tarih(gun, ay=11, yil=2026):
    return date(yil, ay, gun)


def kontrol(aciklama, sonuc, beklenen):
    if sonuc == beklenen:
        print(f"[GEÇTİ] {aciklama}")
        return True
    print(f"[KALDI] {aciklama} -> beklenen: {beklenen}, gelen: {sonuc}")
    return False


def cakisma_testleri():
    print("--- Tarih çakışması (mevcut rezervasyon: 10-15 Kasım) ---")
    mevcut_giris = tarih(10)
    mevcut_cikis = tarih(15)

    senaryolar = [
        ("12-17 Kasım: kısmen üst üste", tarih(12), tarih(17), True),
        ("15-18 Kasım: çıkış günü giriş", tarih(15), tarih(18), False),
        ("05-10 Kasım: giriş günü çıkış", tarih(5), tarih(10), False),
        ("08-20 Kasım: tamamen kapsıyor", tarih(8), tarih(20), True),
        ("11-13 Kasım: tamamen içinde", tarih(11), tarih(13), True),
        ("01-05 Kasım: tamamen önce", tarih(1), tarih(5), False),
    ]

    gecen = 0
    for aciklama, giris, cikis, beklenen in senaryolar:
        sonuc = Otel.tarihler_cakisiyor_mu(mevcut_giris, mevcut_cikis, giris, cikis)
        if kontrol(aciklama, sonuc, beklenen):
            gecen += 1
    print(f"{gecen}/{len(senaryolar)} test geçti\n")


def ucret_testleri():
    print("--- Gece sayısı ve ücret ---")
    oda = Oda(201, "Çift Kişilik", 2, 2700)

    kontrol("10-15 Kasım = 5 gece",
            Otel.gece_sayisi(tarih(10), tarih(15)), 5)
    kontrol("30 Kasım - 2 Aralık = 2 gece (ay geçişi)",
            Otel.gece_sayisi(tarih(30), tarih(2, ay=12)), 2)
    kontrol("Oda 201, 5 gece = 13500 TL",
            Otel.ucret_hesapla(oda, tarih(10), tarih(15)), (5, 13500))
    print()


if __name__ == "__main__":
    cakisma_testleri()
    ucret_testleri()
