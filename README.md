# Mini Otel Rezervasyon Sistemi — Grand Horizon Resort & Spa

Python + Tkinter ile geliştirilmiş, **Müşteri** ve **Yönetici** panellerine sahip, verileri JSON dosyalarında saklayan otel rezervasyon uygulaması.
2026–2027 Python Programlama dersi dönem projesi.

![Müşteri paneli](docs/ekran_goruntuleri/02_musteri_paneli.jpg)

## Çalıştırma

Python 3.10 veya üzeri ve Tkinter yeterlidir; ek paket kurmadan çalışır.

```bash
python3 main.py
```

> Windows'ta `python main.py`. Linux'ta Tkinter yoksa: `sudo apt install python3-tk`.

İsteğe bağlı paketler (grafikler, görsel ölçekleme, otel asistanı) için:

```bash
pip install -r requirements.txt
```

| Paket | Ne için | Kurulu değilse |
|---|---|---|
| `matplotlib` | Gelir & İstatistik ekranındaki grafikler | Aynı veriler tablo olarak gösterilir |
| `Pillow` | Giriş ekranı arka plan görsellerinin ölçeklenmesi | `tk.PhotoImage` ile gösterilir |
| `langchain*`, `python-dotenv` | "Otel Asistanı" sohbet paneli (Google Gemini) | Asistan devre dışı kalır |

Otel asistanı için `.env.example` dosyasını `.env` olarak kopyalayıp kendi Gemini API anahtarınızı girin. Ayrıntılı kurulum: [KURULUM_VE_GEREKSINIMLER.md](KURULUM_VE_GEREKSINIMLER.md).

## Giriş bilgileri

- **Yönetici:** kullanıcı adı `admin`, şifre `1234`. Şifre `data/admin.json` içinde SHA-256 özeti olarak tutulur; 3 hatalı denemeden sonra giriş 30 saniye kilitlenir.
- **Müşteri:** Uygulamadaki **Kayıt Ol** ekranından ad, soyad, telefon ve en az 6 karakterlik şifreyle hesap açılır. Odaları görmek ve uygun oda aramak için giriş gerekmez; rezervasyon yapmak, sorgulamak ve iptal etmek için gerekir.

## Özellikler

**Müşteri paneli**
- Giriş/çıkış tarihi ve kişi sayısına göre uygun oda arama (tarih çakışması ve kapasite kontrolü)
- Seçilen tarihe göre renklenen interaktif 3D kat planından oda seçme
- Ücret özeti ve onay penceresi (gece × gecelik fiyat = toplam), `RZ-0001` biçiminde rezervasyon numarası
- "Rezervasyonlarım": kendi rezervasyonlarını görme, sorgulama ve iptal etme
- Oda listesi ve oda tipi filtresi, galeri, kampanyalar, misafir yorumları
- Türkçe/İngilizce dil ve gündüz/gece tema

**Yönetici paneli**
- Genel özet: toplam/dolu/boş oda, doluluk oranı, aktif rezervasyon, müşteri sayısı, toplam gelir
- Oda yönetimi: oda ekleme, güncelleme, silme (aktif rezervasyonu olan oda silinemez)
- Rezervasyon yönetimi: arama, detay, güncelleme, iptal
- Müşteri listesi, aylık doluluk takvimi, gelir ve istatistik ekranı

**Kurallar**
- Tarih çakışması yarı açık aralıkla kontrol edilir: `giris1 < cikis2 and giris2 < cikis1`. Çıkış günü yeni giriş için boştur.
- İptal edilen rezervasyonlar odayı boşaltır ve gelire dahil edilmez.
- Her değişiklik anında JSON dosyasına yazılır; program kapatılıp açıldığında veriler korunur.
- Hatalı girişler programı çökertmez; nedeni mesaj kutusuyla gösterilir.

## Klasör yapısı

```text
main.py              Başlangıç noktası
config.py            Sabitler (dosya yolları, oda tipleri, sınırlar)
models/              Oda, Musteri, Rezervasyon, Kullanici
core/                İş mantığı: Otel, IstatistikServisi, YetkiServisi, HesapServisi,
                     VeriDeposu (JSON), dogrulama, hatalar
ui/                  Tkinter arayüzü (müşteri vitrini, giriş ekranları, 3D kat planı, ui/admin/)
chatbot/             Otel asistanı (isteğe bağlı)
data/                odalar.json, rezervasyonlar.json, admin.json, yorumlar.json
assets/              Oda, kapak, galeri ve giriş görselleri
test/                Otomatik testler
docs/                Proje raporu, akış şemaları, ekran görüntüleri
```

Katmanlar tek yönlü bağımlıdır: `ui → core → models`. `core/` Tkinter kullanmaz; arayüz yalnızca servis metotlarını çağırır ve `OtelHatasi` hatalarını yakalayıp kullanıcıya gösterir.

## Testler

```bash
python3 -m test.test_algoritma      # Rezervasyon motoru (100 test)
python3 -m test.test_servisler      # Servisler, doğrulama, dosya işlemleri (99 test)
python3 -m test.test_senaryolar     # 17 uçtan uca senaryo
python3 -m test.test_hesap          # Müşteri hesabı (46 test)
python3 -m unittest test.test_giris_arkaplan   # Giriş ekranı arka planı (7 test)
```

Testler geçici klasörlerde çalışır, `data/` içindeki dosyalara dokunmaz.

## Belgeler

- [Proje raporu (kaynak metin)](docs/PROJE_RAPORU_VE_SUNUM.md): gereksinimler, akış şemaları, algoritma, sınıf yapısı, dosya yapısı, arayüz, hata kontrolleri, testler
- [Proje raporu, son sürüm (PDF)](Proje_Raporu_Final.pdf)
- [Sunum (PowerPoint)](docs/Sunum.pptx)
- [Hata kontrolleri ve test raporu (PDF)](docs/Hata_Kontrolleri_ve_Test_Sistemi_Raporu.pdf)
- [Proje planı](PROJE_PLANI.md) ve [ekip kuralları](EKIP_KURALLARI.md)

## Ekip

| Kişi | Sorumluluk |
|---|---|
| **Selim** | Rezervasyon motoru (`core/otel.py`: uygun oda arama, tarih çakışması, ücret, rezervasyon oluşturma/iptal/güncelleme/arama), algoritma testleri, akış şemaları |
| **Barış** | Arayüz (`ui/`), veri katmanı (`models/`, `core/veri_deposu.py`, `core/dogrulama.py`, `core/hatalar.py`), oda işlemleri, görseller |
| **Erdem** | Yönetici girişi (`core/yetki.py`), istatistikler (`core/istatistik.py`), test senaryoları, test raporu |

Oda, kapak ve galeri görselleri Google Gemini ile yapay zekâ kullanılarak üretilmiştir.
