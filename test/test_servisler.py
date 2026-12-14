# YetkiServisi, IstatistikServisi, dogrulama ve VeriDeposu entegrasyon testleri.
# Gerçek data/ klasöründeki JSON dosyalarına kesinlikle dokunmaz; bellek içi TestOteli,
# SahteDepo ve geçici klasörler (tempfile.TemporaryDirectory) kullanır.

from datetime import date, datetime, timedelta
import hashlib
import json
import os
import tempfile
import time

import config
from core import dogrulama
from core.hatalar import BulunamadiHatasi, DogrulamaHatasi, YetkiHatasi
from core.istatistik import IstatistikServisi
from core.otel import Otel
from core.veri_deposu import VARSAYILAN_ADMIN, VeriDeposu
from core.yetki import YetkiServisi
from models.musteri import Musteri
from models.oda import Oda
from models.rezervasyon import Rezervasyon


# Bütün testlerin sonunda "x/y test geçti" yazdırmak için sayaçlar.
gecen_test = 0
toplam_test = 0


def tarih(gun, ay=12, yil=2026):
    """Testlerde okunabilir tarih nesnesi üretmek için kısayol."""
    return date(yil, ay, gun)


def ileri(gun):
    """Bugünden 'gun' gün sonraki tarih (negatif verilirse geçmiş tarih)."""
    return date.today() + timedelta(days=gun)


def kontrol(aciklama, sonuc, beklenen):
    """Beklenen değerle gerçek sonucu karşılaştırıp test sonucunu yazdırır."""
    global gecen_test, toplam_test
    toplam_test += 1
    if sonuc == beklenen:
        gecen_test += 1
        print(f"[GEÇTİ] {aciklama}")
        return True
    print(f"[KALDI] {aciklama} -> beklenen: {beklenen}, gelen: {sonuc}")
    return False


def hata_bekle(aciklama, fonksiyon, hata_sinifi, iceren_metin=None):
    """fonksiyon() çağrılır; beklenen hata (ve varsa metin) fırlarsa test geçer."""
    global gecen_test, toplam_test
    toplam_test += 1
    try:
        fonksiyon()
    except hata_sinifi as e:
        if iceren_metin is not None and iceren_metin not in str(e):
            print(f"[KALDI] {aciklama} -> beklenen metin: '{iceren_metin}', "
                  f"gelen mesaj: '{e}'")
            return False
        gecen_test += 1
        print(f"[GEÇTİ] {aciklama}")
        return True
    except Exception as e:
        print(f"[KALDI] {aciklama} -> beklenen: {hata_sinifi.__name__}, "
              f"gelen: {type(e).__name__}")
        return False
    print(f"[KALDI] {aciklama} -> beklenen: {hata_sinifi.__name__}, hata fırlamadı")
    return False


class TestOteli(Otel):
    """Testler için gerçek JSON dosyalarına yazmayan bellek içi Otel alt sınıfı."""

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


class SahteDepo:
    """YetkiServisi testleri için dosya okumadan sabit admin bilgisi döndüren depo."""

    def __init__(self, kullanici="admin", sifre="1234"):
        self._admin = {
            "kullanici": kullanici,
            "sifre": hashlib.sha256(sifre.encode("utf-8")).hexdigest(),
        }

    def admin_bilgisi_yukle(self):
        return dict(self._admin)


def ornek_odalar(adet=3):
    """Testlerde kullanılmak üzere istenen sayıda örnek oda listesi üretir."""
    if adet == 20:
        return VeriDeposu._varsayilan_odalar()
    temel = [
        Oda(101, "Tek Kişilik", 1, 1500),
        Oda(201, "Çift Kişilik", 2, 2700),
        Oda(301, "Aile Odası", 4, 5000),
        Oda(401, "Suit", 3, 7000),
    ]
    return temel[:adet]


def ornek_musteri(ad="Ayşe", soyad="Yılmaz", telefon="05551112233"):
    """Testlerde hızlıca Musteri nesnesi oluşturmak için yardımcı."""
    return Musteri(ad, soyad, telefon)


def rez(no, oda_no, giris, cikis, durum=config.DURUM_AKTIF, musteri=None, kisi=1, toplam=0):
    """Testlerde hazır Rezervasyon nesnesi oluşturmak için kısayol."""
    if musteri is None:
        musteri = ornek_musteri()
    gece = (cikis - giris).days
    return Rezervasyon(no, musteri, oda_no, giris, cikis, kisi, gece, toplam, durum)


def numaralar(liste):
    """Oda ya da rezervasyon listesinden sadece numaraları çıkarır."""
    return [x.no for x in liste]


# ---------------------------------------------------------------------------
# Test grupları
# ---------------------------------------------------------------------------

def yetki_testleri():
    """YetkiServisi giriş doğrulama, kilitleme ve VeriDeposu admin yükleme testleri."""
    print("--- YetkiServisi testleri (doğrulama, sayaç ve 30 sn kilit) ---")

    # 1. SahteDepo ile bellek içi doğrulama ve kilit testleri
    yetki = YetkiServisi(SahteDepo())

    kontrol("Doğru kullanıcı adı ve şifre -> True",
            yetki.giris_yap("admin", "1234"), True)
    kontrol("Başarılı girişte hatalı sayaç 0",
            yetki.hatali_giris_sayisi, 0)
    kontrol("Başında/sonunda boşluklu kullanıcı adı -> True",
            yetki.giris_yap("  admin  ", "1234"), True)

    # Boş veya metin olmayan girdiler DogrulamaHatasi fırlatır, sayacı artırmaz
    hata_bekle("Boş kullanıcı adı -> DogrulamaHatasi",
               lambda: yetki.giris_yap("", "1234"), DogrulamaHatasi)
    hata_bekle("Sadece boşluk kullanıcı adı -> DogrulamaHatasi",
               lambda: yetki.giris_yap("   ", "1234"), DogrulamaHatasi)
    hata_bekle("Boş şifre -> DogrulamaHatasi",
               lambda: yetki.giris_yap("admin", ""), DogrulamaHatasi)
    hata_bekle("None kullanıcı adı -> DogrulamaHatasi",
               lambda: yetki.giris_yap(None, "1234"), DogrulamaHatasi)
    hata_bekle("Sayısal şifre tipi -> DogrulamaHatasi",
               lambda: yetki.giris_yap("admin", 1234), DogrulamaHatasi)
    kontrol("Doğrulama hataları hatalı giriş sayacını artırmadı",
            yetki.hatali_giris_sayisi, 0)

    # Hatalı denemeler sayacı 1 -> 2 artırır; ardından doğru giriş sayacı sıfırlar
    hata_bekle("1. hatalı şifre -> YetkiHatasi",
               lambda: yetki.giris_yap("admin", "yanlis"), YetkiHatasi)
    kontrol("1. hata sonrası sayaç = 1", yetki.hatali_giris_sayisi, 1)

    hata_bekle("2. hatalı kullanıcı adı -> YetkiHatasi",
               lambda: yetki.giris_yap("yanlis_kullanici", "1234"), YetkiHatasi)
    kontrol("2. hata sonrası sayaç = 2", yetki.hatali_giris_sayisi, 2)
    kontrol("2. hata sonrası henüz kilitli değil", yetki.kilitli_mi(), False)

    kontrol("2 hatadan sonra doğru giriş başarılı -> True",
            yetki.giris_yap("admin", "1234"), True)
    kontrol("Başarılı giriş sayacı tekrar 0 yaptı",
            yetki.hatali_giris_sayisi, 0)

    # 3 ardışık hatalı girişte hesap 30 saniye kilitlenir
    hata_bekle("Kilit testi - 1. yanlış deneme",
               lambda: yetki.giris_yap("admin", "0000"), YetkiHatasi)
    hata_bekle("Kilit testi - 2. yanlış deneme",
               lambda: yetki.giris_yap("admin", "0000"), YetkiHatasi)
    hata_bekle("3. yanlış deneme -> 30 saniye kilit mesajı",
               lambda: yetki.giris_yap("admin", "0000"),
               YetkiHatasi,
               iceren_metin="saniye sonra tekrar deneyin")

    kontrol("3 hata sonrası kilitli_mi() == True", yetki.kilitli_mi(), True)
    kontrol("Kalan kilit süresi > 0", yetki.kalan_kilit_suresi() > 0, True)

    # Kilitliyken doğru şifre girilse bile giriş engellenir
    hata_bekle("Kilitliyken doğru şifre bile YetkiHatasi fırlatır",
               lambda: yetki.giris_yap("admin", "1234"),
               YetkiHatasi,
               iceren_metin="saniye sonra tekrar deneyin")

    # time.sleep(30) beklemeden kilit_bitis_zamani manipüle edilerek süre dolumu simüle edilir
    yetki.kilit_bitis_zamani = time.time() - 1
    kontrol("Süre dolunca kilitli_mi() == False", yetki.kilitli_mi(), False)
    kontrol("Süre dolunca kalan_kilit_suresi() == 0", yetki.kalan_kilit_suresi(), 0)
    kontrol("Kilit açıldıktan sonra doğru şifre -> True",
            yetki.giris_yap("admin", "1234"), True)
    kontrol("Kilit açılıp giriş yapılınca sayaç sıfırlandı",
            yetki.hatali_giris_sayisi, 0)

    # 2. VeriDeposu(gecici_klasor) ile dosya eksik/bozuk/özel admin senaryoları
    with tempfile.TemporaryDirectory() as gecici_klasor:
        depo = VeriDeposu(gecici_klasor)
        yetki_eksik = YetkiServisi(depo)
        kontrol("admin.json yokken VARSAYILAN_ADMIN ile giriş başarılı",
                yetki_eksik.giris_yap(VARSAYILAN_ADMIN["kullanici"], "1234"), True)

        # Bozuk JSON içeriğinde de VARSAYILAN_ADMIN'e düşmeli
        with open(depo.admin_yolu, "w", encoding="utf-8") as f:
            f.write("{bozuk_json")
        yetki_bozuk = YetkiServisi(depo)
        kontrol("admin.json bozukken VARSAYILAN_ADMIN'e düşüp giriş yapar",
                yetki_bozuk.giris_yap("admin", "1234"), True)

        # Geçerli özel admin.json varsa o kullanıcıyla giriş yapılabilmeli
        ozel_admin = {
            "kullanici": "yonetici",
            "sifre": hashlib.sha256(b"gizli99").hexdigest(),
        }
        with open(depo.admin_yolu, "w", encoding="utf-8") as f:
            json.dump(ozel_admin, f)
        yetki_ozel = YetkiServisi(depo)
        kontrol("Geçerli özel admin.json ile giriş başarılı",
                yetki_ozel.giris_yap("yonetici", "gizli99"), True)
    print()


def doluluk_testleri():
    """IstatistikServisi doluluk oranı, dolu/boş odalar ve tarih aralığı testleri."""
    print("--- Doluluk ve günlük durum testleri ---")

    # 1. PDF örneği: 20 oda toplam, 15'i belirli bir günde dolu -> %75.0
    yirmi_oda = ornek_odalar(20)
    secilen_tarih = tarih(12, 12, 2026)
    on_bes_rez = [
        rez(f"RZ-{i + 1:04d}", oda.no, tarih(10, 12), tarih(15, 12))
        for i, oda in enumerate(yirmi_oda[:15])
    ]
    otel_20 = TestOteli(yirmi_oda, on_bes_rez)
    istatistik_20 = IstatistikServisi(otel_20)

    kontrol("PDF örneği: 20 odanın 15'i dolu -> doluluk oranı %75.0",
            istatistik_20.doluluk_orani(secilen_tarih), 75.0)
    kontrol("PDF örneği: 75.0 == 75 eşitliği sağlanır",
            istatistik_20.doluluk_orani(secilen_tarih) == 75, True)
    kontrol("PDF örneği: dolu oda sayısı = 15",
            len(istatistik_20.dolu_odalar(secilen_tarih)), 15)
    kontrol("PDF örneği: boş oda sayısı = 5",
            len(istatistik_20.bos_odalar(secilen_tarih)), 5)

    # 2. 0 oda kenar durumu (ZeroDivisionError vermemeli)
    bos_otel = TestOteli([], [])
    bos_istatistik = IstatistikServisi(bos_otel)
    kontrol("0 oda varken doluluk_orani -> 0.0 (ZeroDivisionError yok)",
            bos_istatistik.doluluk_orani(secilen_tarih), 0.0)
    kontrol("0 oda varken dolu_odalar -> []",
            bos_istatistik.dolu_odalar(secilen_tarih), [])
    kontrol("0 oda varken bos_odalar -> []",
            bos_istatistik.bos_odalar(secilen_tarih), [])

    # 3. Yarı açık aralık [giris, cikis) ve iptal edilmiş rezervasyon kontrolü
    otel = TestOteli(
        ornek_odalar(3),
        [
            rez("RZ-0001", 101, tarih(10, 12), tarih(15, 12), durum=config.DURUM_AKTIF),
            rez("RZ-0002", 201, tarih(10, 12), tarih(15, 12), durum=config.DURUM_IPTAL),
        ],
    )
    istatistik = IstatistikServisi(otel)

    kontrol("9 Aralık (girişten 1 gün önce): oda 101 boş -> []",
            numaralar(istatistik.dolu_odalar(tarih(9, 12))), [])
    kontrol("10 Aralık (giriş günü dahil): oda 101 dolu -> [101]",
            numaralar(istatistik.dolu_odalar(tarih(10, 12))), [101])
    kontrol("14 Aralık (çıkıştan 1 gün önce): oda 101 dolu -> [101]",
            numaralar(istatistik.dolu_odalar(tarih(14, 12))), [101])
    kontrol("15 Aralık (çıkış günü hariç): oda 101 boş -> []",
            numaralar(istatistik.dolu_odalar(tarih(15, 12))), [])
    kontrol("10 Aralık boş odalar (201 iptalli olduğu için boş sayılır) -> [201, 301]",
            numaralar(istatistik.bos_odalar(tarih(10, 12))), [201, 301])
    kontrol("10 Aralık oteldeki müşteriler sadece aktif rezervasyonu içerir -> ['RZ-0001']",
            numaralar(istatistik.oteldeki_musteriler(tarih(10, 12))), ["RZ-0001"])
    kontrol("15 Aralık oteldeki müşteriler -> []",
            istatistik.oteldeki_musteriler(tarih(15, 12)), [])
    kontrol("datetime nesnesi de tarih olarak kabul edilir",
            numaralar(istatistik.dolu_odalar(datetime(2026, 12, 12, 14, 30))), [101])

    # 4. Geçersiz tarih argümanı DogrulamaHatasi fırlatır
    hata_bekle("doluluk_orani string tarih -> DogrulamaHatasi",
               lambda: istatistik.doluluk_orani("2026-12-10"), DogrulamaHatasi)
    hata_bekle("dolu_odalar None -> DogrulamaHatasi",
               lambda: istatistik.dolu_odalar(None), DogrulamaHatasi)
    hata_bekle("bos_odalar sayı -> DogrulamaHatasi",
               lambda: istatistik.bos_odalar(20261210), DogrulamaHatasi)
    hata_bekle("oteldeki_musteriler string -> DogrulamaHatasi",
               lambda: istatistik.oteldeki_musteriler("10.12.2026"), DogrulamaHatasi)
    hata_bekle("ozet None -> DogrulamaHatasi",
               lambda: istatistik.ozet(None), DogrulamaHatasi)
    print()


def gelir_ve_ozet_testleri():
    """rez_sayilari, toplam_gelir, toplam_musteri ve ozet testleri."""
    print("--- Gelir, müşteri, rezervasyon sayıları ve özet testleri ---")

    # Boş rezervasyonlu otel kontrolleri
    bos_otel = TestOteli(ornek_odalar(4), [])
    bos_ist = IstatistikServisi(bos_otel)
    kontrol("Boş otel rez_sayilari -> hepsi 0",
            bos_ist.rez_sayilari(), {"toplam": 0, "aktif": 0, "iptal": 0})
    kontrol("Boş otel toplam_gelir -> 0", bos_ist.toplam_gelir(), 0)
    kontrol("Boş otel toplam_musteri -> 0", bos_ist.toplam_musteri(), 0)

    # Aynı telefon numarasına sahip müşterinin 2 rezervasyonu tek müşteri sayılmalı;
    # iptal edilmiş rezervasyonlar toplam gelire dahil edilmemeli.
    ayse = ornek_musteri("Ayşe", "Yılmaz", "05551112233")
    ayse_bosluklu = ornek_musteri("Ayşe", "Yılmaz", " 05551112233 ")
    mehmet = ornek_musteri("Mehmet", "Demir", "05329998877")
    ali = ornek_musteri("Ali", "Kaya", "05445556677")

    otel = TestOteli(
        ornek_odalar(4),  # 4 oda: 101, 201, 301, 401
        [
            rez("RZ-0001", 101, tarih(10, 12), tarih(13, 12),
                durum=config.DURUM_AKTIF, musteri=ayse, toplam=4500),
            rez("RZ-0002", 201, tarih(11, 12), tarih(14, 12),
                durum=config.DURUM_AKTIF, musteri=ayse_bosluklu, toplam=8100),
            rez("RZ-0003", 301, tarih(12, 12), tarih(14, 12),
                durum=config.DURUM_AKTIF, musteri=mehmet, toplam=10000),
            rez("RZ-0004", 401, tarih(12, 12), tarih(15, 12),
                durum=config.DURUM_IPTAL, musteri=ali, toplam=21000),
        ],
    )
    ist = IstatistikServisi(otel)

    kontrol("rez_sayilari -> toplam 4, aktif 3, iptal 1",
            ist.rez_sayilari(), {"toplam": 4, "aktif": 3, "iptal": 1})
    kontrol("toplam_gelir sadece aktifleri toplar (4500 + 8100 + 10000 = 22600)",
            ist.toplam_gelir(), 22600)
    kontrol("toplam_musteri telefon numarasına göre tekilleştirir (Ayşe x2 + Mehmet + Ali = 3)",
            ist.toplam_musteri(), 3)

    # 12 Aralık'ta oda 101, 201, 301 dolu (401 iptalli); 4 odadan 3'ü dolu = %75.0
    beklenen_ozet = {
        "toplam_oda": 4,
        "dolu_oda": 3,
        "bos_oda": 1,
        "doluluk_orani": 75.0,
        "aktif_rezervasyon": 3,
        "toplam_musteri": 3,
        "toplam_gelir": 22600,
    }
    ozet_sonuc = ist.ozet(tarih(12, 12))
    kontrol("ozet() tüm beklenen anahtarlara sahip",
            set(ozet_sonuc.keys()), set(beklenen_ozet.keys()))
    kontrol("ozet() tüm değerleri doğru hesaplıyor",
            ozet_sonuc, beklenen_ozet)
    print()


def bonus_ve_kenar_durum_testleri():
    """Bonus analiz metotları ve silinmiş oda kenar durumu testleri."""
    print("--- Bonus istatistikler ve silinmiş oda kenar durumu testleri ---")

    # 1. Boş rezervasyon listesi kontrolleri
    bos_ist = IstatistikServisi(TestOteli(ornek_odalar(3), []))
    kontrol("Boş otelde en_populer_oda_tipi -> None",
            bos_ist.en_populer_oda_tipi(), None)
    kontrol("Boş otelde en_cok_rezerve_oda -> None",
            bos_ist.en_cok_rezerve_oda(), None)
    kontrol("Boş otelde tipe_gore_gelir -> {}",
            bos_ist.tipe_gore_gelir(), {})
    kontrol("Boş otelde aylik_gelir -> {}",
            bos_ist.aylik_gelir(), {})

    # 2. Analiz ve kronolojik aylık gelir testleri
    otel = TestOteli(
        ornek_odalar(4),
        [
            # Kasım 2026
            rez("RZ-0001", 201, tarih(5, 11, 2026), tarih(7, 11, 2026),
                durum=config.DURUM_AKTIF, toplam=5400),
            # Aralık 2026 (2 adet 201, 1 adet 101 aktif; 1 adet 301 iptal)
            rez("RZ-0002", 201, tarih(10, 12, 2026), tarih(12, 12, 2026),
                durum=config.DURUM_AKTIF, toplam=5400),
            rez("RZ-0003", 101, tarih(15, 12, 2026), tarih(17, 12, 2026),
                durum=config.DURUM_AKTIF, toplam=3000),
            rez("RZ-0004", 301, tarih(18, 12, 2026), tarih(20, 12, 2026),
                durum=config.DURUM_IPTAL, toplam=10000),
            # Ocak 2027 (bilerek liste sırası karışık olmadan da yıl geçişini test eder)
            rez("RZ-0005", 201, tarih(3, 1, 2027), tarih(5, 1, 2027),
                durum=config.DURUM_AKTIF, toplam=5400),
        ],
    )
    ist = IstatistikServisi(otel)

    kontrol("En popüler oda tipi -> Çift Kişilik",
            ist.en_populer_oda_tipi(), "Çift Kişilik")
    kontrol("En çok rezerve edilen oda -> 201",
            ist.en_cok_rezerve_oda(), 201)
    kontrol("Tipe göre gelir (iptaller hariç)",
            ist.tipe_gore_gelir(), {"Çift Kişilik": 16200, "Tek Kişilik": 3000})

    aylik = ist.aylik_gelir()
    kontrol("Aylık gelir kronolojik sırada (yıl geçişi dahil)",
            list(aylik.keys()), ["2026-11", "2026-12", "2027-01"])
    kontrol("Aylık gelir tutarları (iptal edilen 10000 TL hariç)",
            aylik, {"2026-11": 5400, "2026-12": 8400, "2027-01": 5400})

    # 3. Silinmiş oda kenar durumu (Barış'ın oda_sil senaryosu):
    # Gerçek Otel(VeriDeposu(gecici_klasor)) üzerinde oda 101'e ait geçmiş
    # bir aktif rezervasyon varken oda 101 silinir; istatistik metotları çökmemelidir.
    with tempfile.TemporaryDirectory() as gecici_klasor:
        depo = VeriDeposu(gecici_klasor)
        # Önce varsayılan odalar oluşturulsun ve geçmiş aktif rezervasyonlar kaydedilsin.
        depo.odalari_yukle()
        gecmis_rez_101 = rez(
            "RZ-0001", 101, ileri(-10), ileri(-7),
            durum=config.DURUM_AKTIF, toplam=4500,
        )
        aktif_rez_201 = rez(
            "RZ-0002", 201, ileri(2), ileri(4),
            durum=config.DURUM_AKTIF, toplam=5400,
        )
        depo.rezervasyonlari_kaydet([gecmis_rez_101, aktif_rez_201])

        gercek_otel = Otel(depo)
        silinen = gercek_otel.oda_sil(101)
        kontrol("Geçmiş aktif rezervasyonu olan oda 101 silinebildi", silinen.no, 101)

        gercek_ist = IstatistikServisi(gercek_otel)
        kontrol("Oda 101 silindikten sonra en_populer_oda_tipi çökmez -> Çift Kişilik",
                gercek_ist.en_populer_oda_tipi(), "Çift Kişilik")
        kontrol("Oda 101 silindikten sonra en_cok_rezerve_oda çökmez -> 201",
                gercek_ist.en_cok_rezerve_oda(), 201)
        kontrol("Oda 101 silindikten sonra tipe_gore_gelir çökmez -> {'Çift Kişilik': 5400}",
                gercek_ist.tipe_gore_gelir(), {"Çift Kişilik": 5400})
        kontrol("Oda 101 silindikten sonra geçmiş tarihte dolu_odalar çökmez -> []",
                gercek_ist.dolu_odalar(ileri(-9)), [])
        kontrol("Oda 101 silindikten sonra toplam_gelir tüm aktif gelirleri korur -> 9900",
                gercek_ist.toplam_gelir(), 9900)
    print()


def entegrasyon_ve_dogrulama_testleri():
    """VeriDeposu(gecici_klasor) + Otel + dogrulama + IstatistikServisi entegrasyonu."""
    print("--- VeriDeposu, Otel, doğrulama ve servis entegrasyonu ---")

    # 1. dogrulama.py yardımcıları
    kontrol("ad_dogrula boşlukları temizler",
            dogrulama.ad_dogrula("  Zeynep  ", "Ad"), "Zeynep")
    hata_bekle("ad_dogrula rakam içeremez -> DogrulamaHatasi",
               lambda: dogrulama.ad_dogrula("Zeynep1", "Ad"), DogrulamaHatasi)

    kontrol("telefon_dogrula 11 hane geçerli",
            dogrulama.telefon_dogrula(" 05321234567 "), "05321234567")
    hata_bekle("telefon_dogrula eksik hane -> DogrulamaHatasi",
               lambda: dogrulama.telefon_dogrula("0532123"), DogrulamaHatasi)
    hata_bekle("telefon_dogrula harf içeremez -> DogrulamaHatasi",
               lambda: dogrulama.telefon_dogrula("0532abc4567"), DogrulamaHatasi)

    kontrol("tarih_coz GG.AA.YYYY -> date",
            dogrulama.tarih_coz("10.12.2026"), tarih(10, 12, 2026))
    hata_bekle("tarih_coz geçersiz format -> DogrulamaHatasi",
               lambda: dogrulama.tarih_coz("2026-12-10"), DogrulamaHatasi)

    kontrol("tarih_araligi_dogrula geçerli ileri tarih aralığı -> (giris, cikis)",
            dogrulama.tarih_araligi_dogrula(ileri(1), ileri(4)), (ileri(1), ileri(4)))
    kontrol("tarih_araligi_dogrula datetime girdisini date'e çevirir",
            dogrulama.tarih_araligi_dogrula(
                datetime.combine(ileri(2), datetime.min.time()),
                datetime.combine(ileri(5), datetime.min.time()),
            ),
            (ileri(2), ileri(5)))
    kontrol("tarih_araligi_dogrula gecmise_izin=True geçmiş tarihe izin verir",
            dogrulama.tarih_araligi_dogrula(ileri(-5), ileri(-1), gecmise_izin=True),
            (ileri(-5), ileri(-1)))
    hata_bekle("tarih_araligi_dogrula çıkış <= giriş -> DogrulamaHatasi",
               lambda: dogrulama.tarih_araligi_dogrula(ileri(3), ileri(3)),
               DogrulamaHatasi, "Çıkış tarihi giriş tarihinden sonra olmalıdır.")
    hata_bekle("tarih_araligi_dogrula geçmiş giriş -> DogrulamaHatasi",
               lambda: dogrulama.tarih_araligi_dogrula(ileri(-2), ileri(2)),
               DogrulamaHatasi, "Giriş tarihi bugünden önce olamaz.")
    hata_bekle("tarih_araligi_dogrula date olmayan girdi -> DogrulamaHatasi",
               lambda: dogrulama.tarih_araligi_dogrula("2026-12-10", ileri(2)),
               DogrulamaHatasi)

    # Paket dışa aktarımları (__init__.py) kontrolü
    import core
    import models
    kontrol("core paketi beklenen tüm sınıfları dışa aktarır",
            all(hasattr(core, ad) for ad in core.__all__), True)
    kontrol("models paketi beklenen tüm sınıfları dışa aktarır",
            all(hasattr(models, ad) for ad in models.__all__), True)

    kontrol("pozitif_tamsayi ' 3 ' -> 3",
            dogrulama.pozitif_tamsayi(" 3 ", "Kişi"), 3)
    hata_bekle("pozitif_tamsayi 0 -> DogrulamaHatasi",
               lambda: dogrulama.pozitif_tamsayi("0", "Kişi"), DogrulamaHatasi)
    hata_bekle("pozitif_tamsayi bool -> DogrulamaHatasi",
               lambda: dogrulama.pozitif_tamsayi(True, "Kişi"), DogrulamaHatasi)

    kontrol("pozitif_sayi '1250,5' -> 1250.5",
            dogrulama.pozitif_sayi("1250,5", "Fiyat"), 1250.5)
    hata_bekle("pozitif_sayi negatif -> DogrulamaHatasi",
               lambda: dogrulama.pozitif_sayi("-10", "Fiyat"), DogrulamaHatasi)

    # 2. VeriDeposu(gecici_klasor) ile tam akış: doğrulama -> Otel -> JSON -> IstatistikServisi
    with tempfile.TemporaryDirectory() as gecici_klasor:
        depo = VeriDeposu(gecici_klasor)
        otel = Otel(depo)
        yetki = YetkiServisi(depo)
        kontrol("Geçici klasörde varsayılan 20 oda oluşturuldu", len(otel.odalar), 20)
        kontrol("odalar.json geçici klasöre yazıldı", os.path.exists(depo.odalar_yolu), True)
        kontrol("Geçici depoda YetkiServisi girişi başarılı",
                yetki.giris_yap("admin", "1234"), True)

        ad = dogrulama.ad_dogrula("  Can  ", "Ad")
        soyad = dogrulama.ad_dogrula(" Kaya ", "Soyad")
        tel = dogrulama.telefon_dogrula("05331112233")
        giris = ileri(5)
        cikis = ileri(8)
        kisi = dogrulama.pozitif_tamsayi("2", "Kişi sayısı")

        yeni_rez = otel.rezervasyon_olustur(Musteri(ad, soyad, tel), 201, giris, cikis, kisi)
        otel.oda_ekle(501, "Suit", 4, 8500)

        # Diskten yeniden yükleyip kalıcılığı ve istatistikleri doğrula
        yeniden_otel = Otel(VeriDeposu(gecici_klasor))
        yeniden_ist = IstatistikServisi(yeniden_otel)

        kontrol("Yeniden yüklenen otelde oda sayısı 21 oldu",
                len(yeniden_otel.odalar), 21)
        kontrol("Yeniden yüklenen otelde rezervasyon korundu",
                yeniden_otel.rezervasyon_bul(yeni_rez.no).toplam, 3 * 2700)
        kontrol("Rezervasyon gününde 1/21 oda dolu",
                len(yeniden_ist.dolu_odalar(ileri(6))), 1)
        kontrol("Yeniden yüklenen özet doğru toplam geliri veriyor",
                yeniden_ist.ozet(ileri(6))["toplam_gelir"], 8100)
    print()


if __name__ == "__main__":
    yetki_testleri()
    doluluk_testleri()
    gelir_ve_ozet_testleri()
    bonus_ve_kenar_durum_testleri()
    entegrasyon_ve_dogrulama_testleri()
    print(f"=== TOPLAM: {gecen_test}/{toplam_test} test geçti ===")
