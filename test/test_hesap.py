# Müşteri hesabı (HesapServisi) ve hesapla yapılan rezervasyon kuralları testleri.
# Gerçek data/ klasörüne dokunmaz; her test grubu geçici bir klasör kullanır.
# Çalıştırma: python -m test.test_hesap

from datetime import date, timedelta
import json
import os
import tempfile

import config
from core.hatalar import BulunamadiHatasi, DogrulamaHatasi, SinirHatasi, YetkiHatasi
from core.hesap import HesapServisi
from core.otel import Otel
from core.veri_deposu import VeriDeposu

gecen_test = 0
toplam_test = 0


def ileri(gun):
    return date.today() + timedelta(days=gun)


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


def hata_bekle(aciklama, fonksiyon, hata_sinifi, iceren_metin=None):
    """Fonksiyonun beklenen hata türünü fırlattığını kontrol eder."""
    global gecen_test, toplam_test
    toplam_test += 1
    try:
        fonksiyon()
    except hata_sinifi as e:
        if iceren_metin is not None and iceren_metin not in str(e):
            print(f"[KALDI] {aciklama} -> beklenen metin: '{iceren_metin}', gelen: '{e}'")
            return False
        gecen_test += 1
        print(f"[GEÇTİ] {aciklama}")
        return True
    except Exception as e:
        print(f"[KALDI] {aciklama} -> beklenmeyen hata: {type(e).__name__}: {e}")
        return False
    print(f"[KALDI] {aciklama} -> hata fırlatılmadı")
    return False


def kayit_testleri():
    """Kayıt olma kurallarını (zorunlu alanlar, telefon, şifre, aynı telefon) ve şifrenin açık tutulmadığını dener.
    """
    print("\n--- Kayıt olma ---")
    with tempfile.TemporaryDirectory() as klasor:
        hesap = HesapServisi(VeriDeposu(klasor))
        k = hesap.kayit_ol("Ali", "Yılmaz", "05321234567", "gizli123", "gizli123")
        kontrol("Kayıt sonrası kullanıcı giriş yapmış sayılır", hesap.aktif_kullanici is k, True)
        kontrol("Kayıt JSON dosyasına yazıldı", os.path.exists(os.path.join(klasor, "kullanicilar.json")), True)

        with open(os.path.join(klasor, "kullanicilar.json"), encoding="utf-8") as f:
            kayit = json.load(f)[0]
        kontrol("Şifre dosyada açık metin olarak tutulmaz", "gizli123" in json.dumps(kayit), False)
        kontrol("Şifre özeti 64 karakterlik SHA-256", len(kayit["sifre_ozeti"]), 64)

        hata_bekle("Aynı telefonla ikinci hesap açılamaz",
                   lambda: hesap.kayit_ol("Veli", "Kaya", "05321234567", "baska123", "baska123"),
                   DogrulamaHatasi, "zaten bir hesap var")
        hata_bekle("Başında 0 olmadan yazılan aynı telefon da engellenir",
                   lambda: hesap.kayit_ol("Veli", "Kaya", "5321234567", "baska123", "baska123"),
                   DogrulamaHatasi, "zaten bir hesap var")
        hata_bekle("Kısa şifre reddedilir",
                   lambda: hesap.kayit_ol("Ayşe", "Demir", "05001112233", "123", "123"),
                   DogrulamaHatasi, "en az")
        hata_bekle("Şifre tekrarı farklıysa reddedilir",
                   lambda: hesap.kayit_ol("Ayşe", "Demir", "05001112233", "gizli123", "gizli124"),
                   DogrulamaHatasi, "aynı değil")
        hata_bekle("Hatalı telefon reddedilir",
                   lambda: hesap.kayit_ol("Ayşe", "Demir", "05ab", "gizli123", "gizli123"),
                   DogrulamaHatasi)
        hata_bekle("Boş ad reddedilir",
                   lambda: hesap.kayit_ol("  ", "Demir", "05001112233", "gizli123", "gizli123"),
                   DogrulamaHatasi)

        # İki farklı kişi aynı şifreyi seçse de tuz sayesinde özetler farklı olur
        hesap.kayit_ol("Ayşe", "Demir", "05001112233", "gizli123", "gizli123")
        kontrol("Aynı şifrenin özeti iki hesapta farklı",
                hesap.kullanicilar[0].sifre_ozeti != hesap.kullanicilar[1].sifre_ozeti, True)

        # Program kapanıp açılınca hesaplar geri yüklenir
        yeni = HesapServisi(VeriDeposu(klasor))
        kontrol("Hesaplar dosyadan geri yüklendi", len(yeni.kullanicilar), 2)
        kontrol("Yeni açılışta kimse giriş yapmış değil", yeni.giris_yapildi_mi(), False)


def giris_testleri():
    """Giriş, hatalı şifre, geçici kilit ve çıkış işlemlerini dener."""
    print("\n--- Giriş ve çıkış ---")
    with tempfile.TemporaryDirectory() as klasor:
        hesap = HesapServisi(VeriDeposu(klasor))
        hesap.kayit_ol("Ali", "Yılmaz", "05321234567", "gizli123", "gizli123")
        hesap.cikis_yap()
        kontrol("Çıkıştan sonra aktif kullanıcı yok", hesap.aktif_kullanici, None)

        k = hesap.giris_yap("05321234567", "gizli123")
        kontrol("Doğru bilgilerle giriş", k.tam_ad, "Ali Yılmaz")
        hesap.cikis_yap()
        kontrol("Başında 0 olmadan telefonla da giriş yapılır",
                hesap.giris_yap("5321234567", "gizli123").telefon, "05321234567")
        hesap.cikis_yap()

        hata_bekle("Yanlış şifre", lambda: hesap.giris_yap("05321234567", "yanlis00"), YetkiHatasi, "hatalı")
        hata_bekle("Kayıtlı olmayan telefon da aynı mesajı alır",
                   lambda: hesap.giris_yap("05009998877", "gizli123"), YetkiHatasi, "Telefon numarası veya şifre hatalı")
        hata_bekle("Boş şifre", lambda: hesap.giris_yap("05321234567", ""), DogrulamaHatasi)
        kontrol("Başarısız girişlerden sonra kimse giriş yapmış değil", hesap.giris_yapildi_mi(), False)

        # 3 hatalı denemede kilit: doğru şifre bile kabul edilmez
        hata_bekle("2. hatalı deneme", lambda: hesap.giris_yap("05321234567", "yanlis00"), YetkiHatasi)
        hata_bekle("3. hatalı denemede kilit", lambda: hesap.giris_yap("05321234567", "yanlis00"), YetkiHatasi, "saniye")
        hata_bekle("Kilitliyken doğru şifre de reddedilir",
                   lambda: hesap.giris_yap("05321234567", "gizli123"), YetkiHatasi, "saniye")
        # Kilidin süresini geçmişe çekerek dolmuş gibi yapıyoruz
        hesap._hatali_girisler["05321234567"] = (3, 1.0)
        kontrol("Kilit süresi dolunca doğru şifreyle girilir",
                hesap.giris_yap("05321234567", "gizli123").ad, "Ali")


def rezervasyon_kurali_testleri():
    """Hesapla rezervasyon, başkasının kaydını iptal edememe ve hesap başına sınırı dener."""
    print("\n--- Hesapla rezervasyon kuralları ---")
    with tempfile.TemporaryDirectory() as klasor:
        depo = VeriDeposu(klasor)
        otel = Otel(depo)
        hesap = HesapServisi(depo)
        ali = hesap.kayit_ol("Ali", "Yılmaz", "05321234567", "gizli123", "gizli123")
        ayse = hesap.kayit_ol("Ayşe", "Demir", "05001112233", "gizli123", "gizli123")

        hata_bekle("Giriş yapmadan rezervasyon yapılamaz",
                   lambda: otel.hesap_ile_rezervasyon_olustur(None, 101, ileri(5), ileri(7), 1), YetkiHatasi)

        sinir = config.HESAP_BASINA_AKTIF_REZ_SINIRI
        rezler = [otel.hesap_ile_rezervasyon_olustur(ali, 101 + i, ileri(5), ileri(7), 1) for i in range(sinir)]
        kontrol("Rezervasyon hesabın adına yazılır", rezler[0].musteri.tam_ad, "Ali Yılmaz")
        kontrol(f"Sınır kadar ({sinir}) rezervasyon yapılabildi", otel.aktif_rezervasyon_sayisi(ali), sinir)
        hata_bekle("Sınır dolunca yeni rezervasyon engellenir",
                   lambda: otel.hesap_ile_rezervasyon_olustur(ali, 105, ileri(5), ileri(7), 1), SinirHatasi)
        kontrol("Başka hesabın hakkı etkilenmez",
                otel.hesap_ile_rezervasyon_olustur(ayse, 105, ileri(5), ileri(7), 1).oda_no, 105)

        hata_bekle("Başkasının rezervasyonu iptal edilemez",
                   lambda: otel.hesap_ile_rezervasyon_iptal(ayse, rezler[0].no), YetkiHatasi, "size ait değil")
        kontrol("Başkası deneyince rezervasyon hâlâ aktif", rezler[0].aktif_mi(), True)
        hata_bekle("Giriş yapmadan iptal edilemez",
                   lambda: otel.hesap_ile_rezervasyon_iptal(None, rezler[0].no), YetkiHatasi)

        otel.hesap_ile_rezervasyon_iptal(ali, rezler[0].no)
        kontrol("Sahibi kendi rezervasyonunu iptal edebilir", rezler[0].aktif_mi(), False)
        kontrol("İptal edilen rezervasyon hakkı geri açar", otel.aktif_rezervasyon_sayisi(ali), sinir - 1)
        kontrol("Hak açılınca yeni rezervasyon yapılabilir",
                otel.hesap_ile_rezervasyon_olustur(ali, 201, ileri(10), ileri(12), 2).oda_no, 201)

        # Bitmiş (çıkış tarihi geçmiş) rezervasyonlar sınıra sayılmaz
        kontrol("Geçmiş rezervasyon sınıra sayılmaz",
                otel.aktif_rezervasyon_sayisi(ali, bugun=ileri(30)), 0)

        kontrol("Rezervasyonlarım listesi yalnızca kendi kayıtları",
                {r.musteri.telefon for r in otel.kullanici_rezervasyonlari(ali)}, {"05321234567"})
        kontrol("Rezervasyonlarım listesinde iptal edilen de görünür",
                len(otel.kullanici_rezervasyonlari(ali)), sinir + 1)

        # Hesapla yapılan rezervasyonlar da normal çakışma kontrolünden geçer
        hata_bekle("Dolu oda hesapla da rezerve edilemez",
                   lambda: otel.hesap_ile_rezervasyon_olustur(ayse, 102, ileri(6), ileri(8), 1), Exception)


def rezervasyon_no_sorgu_testleri():
    """Rezervasyon numarasıyla sorgulamanın yalnızca kendi kayıtlarını bulduğunu dener."""
    print("\n--- Rezervasyon numarasıyla sorgulama ---")
    with tempfile.TemporaryDirectory() as klasor:
        depo = VeriDeposu(klasor)
        otel = Otel(depo)
        hesap = HesapServisi(depo)
        ali = hesap.kayit_ol("Ali", "Yılmaz", "05321234567", "gizli123", "gizli123")
        ayse = hesap.kayit_ol("Ayşe", "Demir", "05001112233", "gizli123", "gizli123")
        rez_ali = otel.hesap_ile_rezervasyon_olustur(ali, 101, ileri(5), ileri(7), 1)
        rez_ayse = otel.hesap_ile_rezervasyon_olustur(ayse, 102, ileri(5), ileri(7), 1)

        kontrol("Kendi rezervasyonu numarayla bulunur",
                otel.hesap_ile_rezervasyon_bul(ali, rez_ali.no).no, rez_ali.no)
        kontrol("Küçük harf ve boşlukla yazılan numara da bulunur",
                otel.hesap_ile_rezervasyon_bul(ali, "  " + rez_ali.no.lower() + " ").no, rez_ali.no)
        hata_bekle("Başkasının rezervasyonu sorgulanamaz",
                   lambda: otel.hesap_ile_rezervasyon_bul(ali, rez_ayse.no), BulunamadiHatasi, "hesabınızda bulunamadı")
        hata_bekle("Olmayan numara aynı mesajı verir (numara tahmini engellenir)",
                   lambda: otel.hesap_ile_rezervasyon_bul(ali, "RZ-9999"), BulunamadiHatasi, "hesabınızda bulunamadı")
        hata_bekle("Boş numara reddedilir",
                   lambda: otel.hesap_ile_rezervasyon_bul(ali, "   "), DogrulamaHatasi)
        hata_bekle("Giriş yapmadan sorgulanamaz",
                   lambda: otel.hesap_ile_rezervasyon_bul(None, rez_ali.no), YetkiHatasi)

        otel.hesap_ile_rezervasyon_iptal(ali, rez_ali.no)
        kontrol("İptal edilen rezervasyon da sorgulanabilir (durumu görünür)",
                otel.hesap_ile_rezervasyon_bul(ali, rez_ali.no).durum, config.DURUM_IPTAL)


if __name__ == "__main__":
    kayit_testleri()
    giris_testleri()
    rezervasyon_kurali_testleri()
    rezervasyon_no_sorgu_testleri()
    print(f"\n=== TOPLAM: {gecen_test}/{toplam_test} test geçti ===")
