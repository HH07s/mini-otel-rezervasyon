# Mini Otel Rezervasyon Sistemi

Python + Tkinter ile geliştirilen, Müşteri ve Yönetici panellerine sahip, verileri JSON dosyalarında saklayan otel rezervasyon uygulaması (2026–2027 Python dersi dönem projesi).

## Çalıştırma

```bash
python main.py
```

Harici bir kütüphane gerekmez (Matplotlib yalnızca isteğe bağlı grafikler için).

## Oda görselleri

Müşteri panelindeki "Tüm Odalar" sekmesinde bir oda seçilince gösterilen görseller `assets/odalar/` klasöründedir (oda tipi başına 4 adet, 400×250 PNG).
Görseller Google Gemini (Nano Banana) ile yapay zekâ kullanılarak üretilmiştir.
Tkinter PNG dosyalarını kendisi açabildiği için Pillow gibi ek bir kütüphane gerekmez.

Açılıştaki kapak (`assets/hero/`, 1280×460) ve "Otelimizi Keşfedin" galerisi (`assets/gallery/`, büyük 420×230 / küçük 260×158) de aynı otel konseptiyle (Ege kıyısı, beyaz taş, meşe, zümrüt yeşili detaylar) Gemini ile üretildi. Galeri görsellerinin sırası `ui/galeri.py` içindeki `GALERI_BASLIKLARI` listesiyle aynıdır.

## Müşteri hesabı

Odalar, fiyatlar ve kat planı giriş yapmadan görülebilir; **rezervasyon yapmak ve iptal etmek için müşteri hesabı gerekir.**

- Kayıt: ad, soyad, telefon (kullanıcı adı olarak kullanılır, her telefonla tek hesap) ve en az 6 karakterlik şifre.
- Şifre açık metin olarak değil, kullanıcıya özel rastgele "tuz" eklenmiş SHA-256 özeti olarak `data/kullanicilar.json` dosyasında saklanır.
- Aynı telefona 3 hatalı şifre denemesinden sonra 30 saniye kilit uygulanır.
- Bir hesabın aynı anda en fazla 3 aktif rezervasyonu olabilir (`config.HESAP_BASINA_AKTIF_REZ_SINIRI`); tek kişinin bütün odaları tutması engellenir.
- Müşteri yalnızca kendi rezervasyonlarını "Rezervasyonlarım" bölümünde görür ve iptal edebilir.
- İlgili kod: `models/kullanici.py`, `core/hesap.py` (HesapServisi), `core/otel.py` (`hesap_ile_rezervasyon_olustur` / `hesap_ile_rezervasyon_iptal`), `ui/musteri_giris.py`. Testler: `python -m test.test_hesap`.

## Ekip ve görev dağılımı

Arayüz (`ui/` klasörü) yapay zekâ desteğiyle hazırlanacağı için aşağıdaki dağılıma dahil değildir.
Aşağıdaki dağılım PROJE_PLANI.md Bölüm 7'deki dağılımın yerine geçer.

| Kişi | Rol | Dosyalar | Dal |
|---|---|---|---|
| **Selim** | Rezervasyon motoru | `core/otel.py` içindeki algoritma ve rezervasyon metotları, `test/test_algoritma.py` | `selim-core` |
| **Barış** | Veri katmanı + oda işlemleri | `config.py`, `main.py`, `models/*`, `core/hatalar.py`, `core/dogrulama.py`, `core/veri_deposu.py`, `core/otel.py` içindeki `__init__`, `_kaydet` ve oda metotları, `data/*.json` | `kisi2-veri` |
| **Erdem** | Servisler + test + rapor | `core/yetki.py`, `core/istatistik.py`, uçtan uca testler, raporun birleştirilmesi, sunum | `kisi3-servis` |

### Selim — Rezervasyon motoru
- `tarihler_cakisiyor_mu`, `oda_musait_mi`, `uygun_odalari_bul`
- `gece_sayisi`, `ucret_hesapla`
- `rezervasyon_onizle`, `rezervasyon_olustur`, `_yeni_rez_no`, `rezervasyon_bul`, `rezervasyon_iptal`, `rezervasyon_guncelle`, `rezervasyon_ara`, `musterileri_getir`
- Konsoldan algoritma testleri (PROJE_PLANI.md Bölüm 5.1'deki 6 satırlık tablo)
- **Rapor:** tarih/oda uygunluğu algoritması; akış şemaları: uygun oda arama, rezervasyon oluşturma, tarih çakışması, iptal

### Barış — Veri katmanı + oda işlemleri
- `Oda`, `Musteri`, `Rezervasyon` sınıfları (`to_dict` / `from_dict`)
- Özel hata sınıfları ve girdi doğrulama fonksiyonları
- `VeriDeposu`: JSON okuma/yazma, dosya yoksa ya da bozuksa varsayılan veriyle açılma
- `Otel` sınıfının iskeleti + `odalari_getir`, `oda_bul`, `oda_ekle`, `oda_guncelle`, `oda_sil`
- 20 odalık örnek veri
- **İlk gün:** `models/*`, `hatalar.py` ve boş metot imzalarıyla `otel.py` iskeleti push edilmeli (Selim bunlara bağlı)
- **Rapor:** sınıf diyagramı, veri yapıları, JSON dosya yapısı, hata kontrolleri

### Erdem — Servisler + test + rapor
- `YetkiServisi.giris_yap` (sha256 ile şifre, 3 yanlış denemede kilit)
- `IstatistikServisi`: `dolu_odalar`, `bos_odalar`, `doluluk_orani`, `ozet`, `toplam_gelir`, `rez_sayilari` + bonuslar (`aylik_gelir`, `tipe_gore_gelir` …)
- PROJE_PLANI.md Bölüm 10'daki 17 test senaryosunu çalıştırıp sonuçları tabloya işlemek, bulunan hataları ilgili kişiye bildirmek
- **Rapor:** yönetici giriş akış şeması, doluluk/gelir hesaplama açıklaması, test bölümü; raporun ve sunumun birleştirilmesi

### Takvim

| Tarih | Selim | Barış | Erdem |
|---|---|---|---|
| **8 Ara** | Metot sözleşmesi toplantısı → `tarihler_cakisiyor_mu` + testleri | `config`, `hatalar`, `models`, `otel.py` iskeleti | `yetki.py` |
| **9 Ara** | `oda_musait_mi`, `uygun_odalari_bul`, ücret hesabı | `dogrulama`, `veri_deposu`, örnek JSON | `istatistik.py` temel metotlar |
| **10 Ara** | Rezervasyon oluştur / iptal / güncelle / ara | Oda işlemleri (`oda_sil` için aktif rezervasyon kontrolü) | Bonus istatistikler + test senaryoları |
| **11 Ara** | Core'u arayüze bağlama + hata düzeltme | ← | 17 senaryonun çalıştırılması |
| **12–13 Ara** | Rapor, akış şemaları, sunum, çapraz kod anlatımı provası | ← | ← |

### Ortak kurallar
- Herkes kendi dalında çalışır; `main`'e birleştirmeden önce başka bir ekip üyesi kodu okur.
- Arayüz kodu yalnızca `Otel`, `IstatistikServisi` ve `YetkiServisi` metotlarını çağırır; JSON açmaz, tarih hesabı yapmaz, hataları `except OtelHatasi` ile yakalar.
- Kod hâkimiyeti puanı için herkes arayüzde kendi metotlarını çağıran kısmı ve tarih çakışması algoritmasını anlatabilmelidir.

Mimari ve ayrıntılı plan için: [PROJE_PLANI.md](PROJE_PLANI.md)
