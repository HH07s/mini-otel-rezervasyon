"""Rezervasyon motoru (core/otel.py) testleri.

Tarih çakışması, ücret hesabı, oda müsaitliği, rezervasyon numarası, oluşturma,
önizleme, iptal, güncelleme ve arama kuralları kontrol edilir. Gerçek data/ dosyalarına
dokunulmaz: dosyaya yazmayan bellek içi bir TestOteli kullanılır.
Çalıştırma: python -m test.test_algoritma
"""

from datetime import date, timedelta

import config
from core.hatalar import (
    BulunamadiHatasi,
    CakismaHatasi,
    DogrulamaHatasi,
    KapasiteHatasi,
)
from core.otel import Otel
from models.musteri import Musteri
from models.oda import Oda
from models.rezervasyon import Rezervasyon


# Bütün testlerin sonunda "x/y test geçti" yazdırmak için sayaçlar.
gecen_test = 0
toplam_test = 0


def tarih(gun, ay=11, yil=2026):
    """Testlerde kısa yazmak için verilen gün/ay/yıldan date oluşturur (varsayılan Kasım 2026)."""
    return date(yil, ay, gun)


def kontrol(aciklama, sonuc, beklenen):
    """Sonucu beklenen değerle karşılaştırır, sonucu ekrana yazar ve sayaçları günceller."""
    global gecen_test, toplam_test
    toplam_test += 1
    if sonuc == beklenen:
        gecen_test += 1
        print(f"[GEÇTİ] {aciklama}")
        return True
    print(f"[KALDI] {aciklama} -> beklenen: {beklenen}, gelen: {sonuc}")
    return False


def cakisma_testleri():
    """10-15 Kasım rezervasyonuna göre çakışan ve çakışmayan tarih aralıklarını dener."""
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
    """Gece sayısı ve toplam ücret hesabını kontrol eder."""
    print("--- Gece sayısı ve ücret ---")
    oda = Oda(201, "Çift Kişilik", 2, 2700)

    kontrol("10-15 Kasım = 5 gece",
            Otel.gece_sayisi(tarih(10), tarih(15)), 5)
    kontrol("30 Kasım - 2 Aralık = 2 gece (ay geçişi)",
            Otel.gece_sayisi(tarih(30), tarih(2, ay=12)), 2)
    kontrol("Oda 201, 5 gece = 13500 TL",
            Otel.ucret_hesapla(oda, tarih(10), tarih(15)), (5, 13500))
    print()


# ---------------------------------------------------------------------------
# Yeni testler için yardımcılar
# ---------------------------------------------------------------------------

def hata_bekle(aciklama, fonksiyon, hata_sinifi):
    """fonksiyon() çağrılır; beklenen hata fırlarsa test geçer."""
    global gecen_test, toplam_test
    toplam_test += 1
    try:
        fonksiyon()
    except hata_sinifi:
        gecen_test += 1
        print(f"[GEÇTİ] {aciklama}")
        return True
    except Exception as e:
        print(f"[KALDI] {aciklama} -> beklenen: {hata_sinifi.__name__}, "
              f"gelen: {type(e).__name__}")
        return False
    print(f"[KALDI] {aciklama} -> beklenen: {hata_sinifi.__name__}, hata fırlamadı")
    return False


def ileri(gun):
    """Bugünden 'gun' gün sonraki tarih (negatif verilirse geçmiş tarih)."""
    return date.today() + timedelta(days=gun)


class TestOteli(Otel):
    """Testler için Otel'in küçük bir alt sınıfı.

    Gerçek Otel'de __init__ (JSON'dan yükleme), oda_bul ve _kaydet (JSON'a yazma)
    takım arkadaşımız tarafından yazılacak. Burada onların yerine basit sürümler
    koyuyoruz; böylece testler hiçbir dosyaya dokunmadan, sadece bellekteki
    listelerle çalışır. kayit_sayisi ile _kaydet kaç kez çağrıldı görebiliyoruz.
    """

    def __init__(self, odalar, rezervasyonlar):
        self.odalar = list(odalar)
        self.rezervasyonlar = list(rezervasyonlar)
        self.kayit_sayisi = 0

    def oda_bul(self, no):
        """Numarası verilen odayı listeden döndürür."""
        for oda in self.odalar:
            if oda.no == no:
                return oda
        raise BulunamadiHatasi(f"{no} numaralı oda bulunamadı.")

    def _kaydet(self):
        self.kayit_sayisi += 1


def ornek_otel(rezervasyonlar=None):
    """Her test grubu için sıfırdan bir otel. Odalar bilerek fiyat sırasında
    değil, böylece uygun_odalari_bul'un sıralama yaptığını görebiliriz."""
    odalar = [
        Oda(301, "Aile Odası", 4, 5000),
        Oda(101, "Tek Kişilik", 1, 1500),
        Oda(201, "Çift Kişilik", 2, 2700),
    ]
    if rezervasyonlar is None:
        rezervasyonlar = []
    return TestOteli(odalar, rezervasyonlar)


def ornek_musteri():
    return Musteri("Ayşe", "Yılmaz", "05551112233")


def rez(no, oda_no, giris, cikis, durum=config.DURUM_AKTIF, musteri=None, kisi=1):
    """Testlerde hazır (önceden var olan) rezervasyon oluşturmak için kısayol."""
    if musteri is None:
        musteri = ornek_musteri()
    gece = (cikis - giris).days
    return Rezervasyon(no, musteri, oda_no, giris, cikis, kisi, gece, 0, durum)


def numaralar(liste):
    """Oda ya da rezervasyon listesinden sadece numaraları çıkarır."""
    return [x.no for x in liste]


# ---------------------------------------------------------------------------
# Yeni testler
# ---------------------------------------------------------------------------

def musaitlik_testleri():
    """Aktif ve iptal edilmiş rezervasyonların oda müsaitliğine etkisini dener."""
    print("--- Oda müsaitliği (201: aktif, 301: iptal edilmiş rezervasyon) ---")
    otel = ornek_otel([
        rez("RZ-0001", 201, ileri(10), ileri(15)),
        rez("RZ-0002", 301, ileri(10), ileri(15), durum=config.DURUM_IPTAL),
    ])

    kontrol("201, aktif rezervasyonla çakışıyor -> dolu",
            otel.oda_musait_mi(201, ileri(12), ileri(17)), False)
    kontrol("201, çıkış günü yeni giriş olabilir -> müsait",
            otel.oda_musait_mi(201, ileri(15), ileri(18)), True)
    kontrol("201, giriş günü çıkış yapılabilir -> müsait",
            otel.oda_musait_mi(201, ileri(5), ileri(10)), True)
    kontrol("101, başka odanın rezervasyonu etkilemez -> müsait",
            otel.oda_musait_mi(101, ileri(12), ileri(13)), True)
    kontrol("301, iptal edilmiş rezervasyon sayılmaz -> müsait",
            otel.oda_musait_mi(301, ileri(11), ileri(13)), True)
    kontrol("201, haric_rez_no ile kendi rezervasyonu yok sayılır -> müsait",
            otel.oda_musait_mi(201, ileri(12), ileri(17), haric_rez_no="RZ-0001"), True)

    kontrol("1 kişi, 201 dolu -> [101, 301] (ucuzdan pahalıya)",
            numaralar(otel.uygun_odalari_bul(ileri(11), ileri(13), 1)), [101, 301])
    kontrol("3 kişi -> sadece [301]",
            numaralar(otel.uygun_odalari_bul(ileri(11), ileri(13), 3)), [301])
    kontrol("1 kişi, boş tarihler -> [101, 201, 301] fiyata göre sıralı",
            numaralar(otel.uygun_odalari_bul(ileri(20), ileri(22), 1)), [101, 201, 301])
    print()


def rez_no_testleri():
    """Yeni rezervasyon numarası üretimini ve numarayla kayıt bulmayı dener."""
    print("--- Rezervasyon numarası ve rezervasyon bulma ---")
    kontrol("Hiç rezervasyon yok -> RZ-0001",
            ornek_otel()._yeni_rez_no(), "RZ-0001")

    otel = ornek_otel([
        rez("RZ-0001", 201, ileri(10), ileri(15)),
        rez("RZ-0007", 101, ileri(10), ileri(15)),
    ])
    kontrol("RZ-0001 ve RZ-0007 var -> RZ-0008 (len'e göre değil)",
            otel._yeni_rez_no(), "RZ-0008")

    iptalli = ornek_otel([rez("RZ-0003", 201, ileri(1), ileri(2), durum=config.DURUM_IPTAL)])
    kontrol("Sadece iptal edilmiş RZ-0003 var -> RZ-0004",
            iptalli._yeni_rez_no(), "RZ-0004")

    kontrol("' rz-0001 ' boşluk/küçük harfle de bulunur",
            otel.rezervasyon_bul(" rz-0001 ").no, "RZ-0001")
    kontrol("RZ-0007 bulunur",
            otel.rezervasyon_bul("RZ-0007").no, "RZ-0007")
    hata_bekle("Olmayan RZ-9999 -> BulunamadiHatasi",
               lambda: otel.rezervasyon_bul("RZ-9999"), BulunamadiHatasi)
    print()


def olusturma_testleri():
    """Geçerli ve geçersiz girdilerle rezervasyon oluşturmayı dener."""
    print("--- Rezervasyon oluşturma ---")
    otel = ornek_otel()
    musteri = ornek_musteri()

    yeni = otel.rezervasyon_olustur(musteri, 201, ileri(3), ileri(5), 2)
    kontrol("Numara RZ-0001", yeni.no, "RZ-0001")
    kontrol("Durum Aktif", yeni.durum, config.DURUM_AKTIF)
    kontrol("Oda 201", yeni.oda_no, 201)
    kontrol("2 gece", yeni.gece, 2)
    kontrol("Toplam 2 x 2700 = 5400 TL", yeni.toplam, 5400)
    kontrol("Oluşturma zamanı dolduruldu", yeni.olusturma != "", True)
    kontrol("Listeye eklendi", len(otel.rezervasyonlar), 1)
    kontrol("_kaydet bir kez çağrıldı", otel.kayit_sayisi, 1)

    # Hatalı denemeler: hiçbiri listeye eklenmemeli, _kaydet çağrılmamalı.
    # Her denemede sadece tek bir kural bozuluyor.
    otel = ornek_otel([rez("RZ-0001", 201, ileri(10), ileri(15))])

    hata_bekle("Ad boş -> DogrulamaHatasi",
               lambda: otel.rezervasyon_olustur(Musteri("", "Yılmaz", "0555"),
                                                101, ileri(3), ileri(5), 1),
               DogrulamaHatasi)
    hata_bekle("Soyad sadece boşluk -> DogrulamaHatasi",
               lambda: otel.rezervasyon_olustur(Musteri("Ayşe", "   ", "0555"),
                                                101, ileri(3), ileri(5), 1),
               DogrulamaHatasi)
    hata_bekle("Telefon boş -> DogrulamaHatasi",
               lambda: otel.rezervasyon_olustur(Musteri("Ayşe", "Yılmaz", ""),
                                                101, ileri(3), ileri(5), 1),
               DogrulamaHatasi)
    hata_bekle("Telefon harf içeriyor -> DogrulamaHatasi",
               lambda: otel.rezervasyon_olustur(Musteri("Ayşe", "Yılmaz", "abc"),
                                                101, ileri(3), ileri(5), 1),
               DogrulamaHatasi)
    hata_bekle("Telefon çok kısa -> DogrulamaHatasi",
               lambda: otel.rezervasyon_olustur(Musteri("Ayşe", "Yılmaz", "12345"),
                                                101, ileri(3), ileri(5), 1),
               DogrulamaHatasi)
    hata_bekle("Ad rakam içeriyor -> DogrulamaHatasi",
               lambda: otel.rezervasyon_olustur(Musteri("Ay5e", "Yılmaz", "05551112233"),
                                                101, ileri(3), ileri(5), 1),
               DogrulamaHatasi)
    hata_bekle("Çıkış = giriş -> DogrulamaHatasi",
               lambda: otel.rezervasyon_olustur(musteri, 101, ileri(3), ileri(3), 1),
               DogrulamaHatasi)
    hata_bekle("Çıkış girişten önce -> DogrulamaHatasi",
               lambda: otel.rezervasyon_olustur(musteri, 101, ileri(5), ileri(3), 1),
               DogrulamaHatasi)
    hata_bekle("Giriş tarihi geçmişte (dün) -> DogrulamaHatasi",
               lambda: otel.rezervasyon_olustur(musteri, 101, ileri(-1), ileri(2), 1),
               DogrulamaHatasi)
    hata_bekle("Kişi sayısı 0 -> DogrulamaHatasi",
               lambda: otel.rezervasyon_olustur(musteri, 101, ileri(3), ileri(5), 0),
               DogrulamaHatasi)
    hata_bekle("Kişi sayısı -2 -> DogrulamaHatasi",
               lambda: otel.rezervasyon_olustur(musteri, 101, ileri(3), ileri(5), -2),
               DogrulamaHatasi)
    hata_bekle("Olmayan oda 999 -> BulunamadiHatasi",
               lambda: otel.rezervasyon_olustur(musteri, 999, ileri(3), ileri(5), 1),
               BulunamadiHatasi)
    hata_bekle("101'e 2 kişi (kapasite 1) -> KapasiteHatasi",
               lambda: otel.rezervasyon_olustur(musteri, 101, ileri(3), ileri(5), 2),
               KapasiteHatasi)
    hata_bekle("201 dolu tarihlerde -> CakismaHatasi",
               lambda: otel.rezervasyon_olustur(musteri, 201, ileri(12), ileri(14), 1),
               CakismaHatasi)

    kontrol("Hatalı denemelerden sonra liste değişmedi", len(otel.rezervasyonlar), 1)
    kontrol("Hatalı denemelerde _kaydet çağrılmadı", otel.kayit_sayisi, 0)
    print()


def onizleme_testleri():
    """Onay ekranı önizlemesinin doğru özet verdiğini ve kayıt yapmadığını kontrol eder."""
    print("--- Rezervasyon önizleme ---")
    otel = ornek_otel([rez("RZ-0001", 201, ileri(10), ileri(15))])

    onizleme = otel.rezervasyon_onizle(301, ileri(3), ileri(6), 3)
    beklenen_anahtarlar = {"oda_no", "oda_tipi", "giris", "cikis", "kisi",
                           "gece", "gecelik_fiyat", "toplam"}
    kontrol("Sözlükte bütün anahtarlar var", set(onizleme.keys()), beklenen_anahtarlar)
    kontrol("Oda 301", onizleme["oda_no"], 301)
    kontrol("Oda tipi Aile Odası", onizleme["oda_tipi"], "Aile Odası")
    kontrol("3 kişi", onizleme["kisi"], 3)
    kontrol("3 gece", onizleme["gece"], 3)
    kontrol("Gecelik 5000 TL", onizleme["gecelik_fiyat"], 5000)
    kontrol("Toplam 15000 TL", onizleme["toplam"], 15000)
    kontrol("Önizleme rezervasyon eklemedi", len(otel.rezervasyonlar), 1)
    kontrol("Önizleme _kaydet çağırmadı", otel.kayit_sayisi, 0)

    hata_bekle("Çıkış girişten önce -> DogrulamaHatasi",
               lambda: otel.rezervasyon_onizle(301, ileri(6), ileri(3), 1),
               DogrulamaHatasi)
    hata_bekle("Olmayan oda 999 -> BulunamadiHatasi",
               lambda: otel.rezervasyon_onizle(999, ileri(3), ileri(6), 1),
               BulunamadiHatasi)
    hata_bekle("101'e 2 kişi -> KapasiteHatasi",
               lambda: otel.rezervasyon_onizle(101, ileri(3), ileri(6), 2),
               KapasiteHatasi)
    hata_bekle("201 dolu tarihlerde -> CakismaHatasi",
               lambda: otel.rezervasyon_onizle(201, ileri(12), ileri(14), 1),
               CakismaHatasi)
    print()


def iptal_testleri():
    """İptal işlemini ve iptal edilmiş kaydın tekrar iptal edilememesini dener."""
    print("--- Rezervasyon iptali ---")
    otel = ornek_otel([rez("RZ-0001", 201, ileri(10), ileri(15))])

    iptal_edilen = otel.rezervasyon_iptal("RZ-0001")
    kontrol("Durum İptal oldu", iptal_edilen.durum, config.DURUM_IPTAL)
    kontrol("_kaydet çağrıldı", otel.kayit_sayisi, 1)
    kontrol("İptalden sonra oda o tarihlerde müsait",
            otel.oda_musait_mi(201, ileri(10), ileri(15)), True)

    yeni = otel.rezervasyon_olustur(ornek_musteri(), 201, ileri(11), ileri(13), 1)
    kontrol("Aynı odaya aynı tarihlerde yeni rezervasyon yapılabildi", yeni.no, "RZ-0002")

    hata_bekle("Zaten iptal edilmiş -> DogrulamaHatasi",
               lambda: otel.rezervasyon_iptal("RZ-0001"), DogrulamaHatasi)
    hata_bekle("Olmayan RZ-9999 -> BulunamadiHatasi",
               lambda: otel.rezervasyon_iptal("RZ-9999"), BulunamadiHatasi)
    print()


def guncelleme_testleri():
    """Oda, tarih ve kişi sayısı güncellemesini ve ücretin yeniden hesaplanmasını dener."""
    print("--- Rezervasyon güncelleme ---")
    otel = ornek_otel([
        rez("RZ-0001", 201, ileri(10), ileri(15), kisi=2),
        rez("RZ-0002", 201, ileri(20), ileri(25)),
        rez("RZ-0003", 101, ileri(10), ileri(12), durum=config.DURUM_IPTAL),
    ])

    # Kendi tarihlerini 1 gün uzatmak kendisiyle çakışma sayılmamalı.
    guncel = otel.rezervasyon_guncelle("RZ-0001", 201, ileri(10), ileri(16), 2)
    kontrol("Kendi tarihini 1 gün uzattı: çıkış güncellendi", guncel.cikis, ileri(16))
    kontrol("Gece 6 oldu", guncel.gece, 6)
    kontrol("Toplam 6 x 2700 = 16200 TL", guncel.toplam, 16200)
    kontrol("_kaydet çağrıldı", otel.kayit_sayisi, 1)

    guncel = otel.rezervasyon_guncelle("RZ-0001", 301, ileri(10), ileri(12), 3)
    kontrol("Oda 301'e taşındı", guncel.oda_no, 301)
    kontrol("Yeni oda fiyatıyla: 2 x 5000 = 10000 TL", guncel.toplam, 10000)
    kontrol("Kişi 3 oldu", guncel.kisi, 3)

    hata_bekle("Başka aktif rezervasyonla (RZ-0002) çakışıyor -> CakismaHatasi",
               lambda: otel.rezervasyon_guncelle("RZ-0001", 201, ileri(19), ileri(21), 1),
               CakismaHatasi)
    hata_bekle("101'e 2 kişi -> KapasiteHatasi",
               lambda: otel.rezervasyon_guncelle("RZ-0001", 101, ileri(10), ileri(12), 2),
               KapasiteHatasi)
    hata_bekle("Çıkış = giriş -> DogrulamaHatasi",
               lambda: otel.rezervasyon_guncelle("RZ-0001", 301, ileri(10), ileri(10), 1),
               DogrulamaHatasi)
    hata_bekle("İptal edilmiş RZ-0003 güncellenemez -> DogrulamaHatasi",
               lambda: otel.rezervasyon_guncelle("RZ-0003", 101, ileri(10), ileri(12), 1),
               DogrulamaHatasi)
    hata_bekle("Olmayan RZ-9999 -> BulunamadiHatasi",
               lambda: otel.rezervasyon_guncelle("RZ-9999", 101, ileri(10), ileri(12), 1),
               BulunamadiHatasi)

    kontrol("Hatalı denemelerden sonra RZ-0001 hâlâ oda 301'de",
            otel.rezervasyon_bul("RZ-0001").oda_no, 301)
    kontrol("Hatalı denemelerde _kaydet çağrılmadı", otel.kayit_sayisi, 2)
    print()


def arama_testleri():
    """Ad, telefon, oda ve rezervasyon numarasıyla aramayı ve müşteri listesini dener."""
    print("--- Rezervasyon arama ve müşteri listesi ---")
    otel = ornek_otel([
        rez("RZ-0001", 201, ileri(10), ileri(15),
            musteri=Musteri("Ayşe", "Yılmaz", "05551112233")),
        rez("RZ-0002", 101, ileri(10), ileri(12),
            musteri=Musteri("Mehmet", "Demir", "05329998877")),
        rez("RZ-0003", 301, ileri(20), ileri(22), durum=config.DURUM_IPTAL,
            musteri=Musteri("Ali", "Kaya", "05445556677")),
    ])

    kontrol("'ayşe' (küçük harf) -> RZ-0001",
            numaralar(otel.rezervasyon_ara("ayşe")), ["RZ-0001"])
    kontrol("Tam ad parçası 'mehmet dem' -> RZ-0002",
            numaralar(otel.rezervasyon_ara("mehmet dem")), ["RZ-0002"])
    kontrol("Rezervasyon no 'rz-0003' -> RZ-0003 (iptaller de aranır)",
            numaralar(otel.rezervasyon_ara("rz-0003")), ["RZ-0003"])
    kontrol("Telefon parçası '0532' -> RZ-0002",
            numaralar(otel.rezervasyon_ara("0532")), ["RZ-0002"])
    kontrol("Oda no '301' -> RZ-0003",
            numaralar(otel.rezervasyon_ara("301")), ["RZ-0003"])
    kontrol("Eşleşme yok 'xyz' -> boş liste",
            numaralar(otel.rezervasyon_ara("xyz")), [])
    kontrol("Boş/boşluk anahtar -> hepsi",
            numaralar(otel.rezervasyon_ara("   ")), ["RZ-0001", "RZ-0002", "RZ-0003"])

    musteriler = otel.musterileri_getir()
    kontrol("Her rezervasyon için bir satır (iptal dahil)", len(musteriler), 3)
    kontrol("Satırdaki anahtarlar", set(musteriler[0].keys()),
            {"ad", "soyad", "telefon", "rez_no", "oda_no", "giris", "cikis", "durum"})
    kontrol("İlk satır: Ayşe, RZ-0001, oda 201",
            (musteriler[0]["ad"], musteriler[0]["rez_no"], musteriler[0]["oda_no"]),
            ("Ayşe", "RZ-0001", 201))
    kontrol("İptal edilen satırın durumu İptal",
            musteriler[2]["durum"], config.DURUM_IPTAL)
    print()


def kenar_durum_testleri():
    """Kod incelemesinde bulunan uç durumların (ters tarih, 0 kişi vb.) doğru reddedildiğini dener.
    """
    print("--- Kenar durumlar (kod incelemesinde bulunanlar) ---")
    otel = ornek_otel([
        rez("RZ-0001", 201, ileri(10), ileri(15),
            musteri=Musteri("İlker", "IŞIK", "05321010101")),
        rez("RZ-0002", 101, ileri(10), ileri(12)),
    ])

    # Türkçe büyük İ / I harfleri
    kontrol("'ilker' -> İlker bulunur",
            numaralar(otel.rezervasyon_ara("ilker")), ["RZ-0001"])
    kontrol("'ışık' -> IŞIK bulunur",
            numaralar(otel.rezervasyon_ara("ışık")), ["RZ-0001"])
    kontrol("'İLKER' (büyük harf) -> İlker bulunur",
            numaralar(otel.rezervasyon_ara("İLKER")), ["RZ-0001"])

    # Oda numarası tam eşleşir
    kontrol("'10' araması 101 numaralı odayı getirmez",
            numaralar(otel.rezervasyon_ara("10")), ["RZ-0001"])

    # uygun_odalari_bul hatalı girdiyi reddeder
    hata_bekle("Arama: çıkış girişten önce",
               lambda: otel.uygun_odalari_bul(ileri(15), ileri(12), 1), DogrulamaHatasi)
    hata_bekle("Arama: 0 kişi",
               lambda: otel.uygun_odalari_bul(ileri(12), ileri(15), 0), DogrulamaHatasi)
    hata_bekle("Arama: geçmiş tarih",
               lambda: otel.uygun_odalari_bul(ileri(-3), ileri(2), 1), DogrulamaHatasi)

    # Bozuk numaralı kayıt yeni numara üretmeyi çökertmez
    otel.rezervasyonlar.append(rez("BOZUK", 301, ileri(30), ileri(31)))
    kontrol("Bozuk numara atlanır -> RZ-0003", otel._yeni_rez_no(), "RZ-0003")
    print()


if __name__ == "__main__":
    cakisma_testleri()
    ucret_testleri()
    musaitlik_testleri()
    rez_no_testleri()
    olusturma_testleri()
    onizleme_testleri()
    iptal_testleri()
    guncelleme_testleri()
    arama_testleri()
    kenar_durum_testleri()
    print(f"=== TOPLAM: {gecen_test}/{toplam_test} test geçti ===")
