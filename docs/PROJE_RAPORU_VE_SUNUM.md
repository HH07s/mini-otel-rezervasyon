# Mini Otel Rezervasyon Sistemi — Proje Raporu ve Sunum Rehberi

> **Belge Amacı:** Bu doküman, proje raporunun 11 bölümünü (**Bölüm A**) ve sunum ile canlı demo rehberini (**Bölüm B**) tek dosyada toplar. Sunum dosyası: `docs/Sunum.pptx`.

---

# BÖLÜM A: PROJE RAPORU (11 BÖLÜM)

## 1. Giriş

### 1.1 Projenin Amacı ve Kapsamı
**Mini Otel Rezervasyon Sistemi**, küçük ve orta ölçekli bir otelin oda envanterini, müşteri rezervasyon süreçlerini, günlük doluluk takibini ve gelir istatistiklerini dijital ortamda hatasız yönetmek amacıyla Python programlama dili ve Nesne Yönelimli Programlama (OOP) ilkeleriyle geliştirilmiş bir masaüstü uygulamasıdır.

Sistem kapsamı iki temel modülden oluşur:
- **Çekirdek / Servis Katmanı (`models/`, `core/`):** Oda ve rezervasyon varlıklarını modeller, tarih çakışması ve kapasite kurallarını denetler, JSON tabanlı kalıcı depolamayı yönetir, yönetici kimlik doğrulamasını (SHA-256 + brute-force kilidi) ve dinamik doluluk/gelir istatistiklerini hesaplar.
- **Grafik Arayüz Katmanı (`ui/`):** Müşteri ve Yönetici ekranlarını görsel olarak birbirinden ayırarak kullanıcıdan girdi alır, iş mantığı servislerini çağırır ve özel hataları kullanıcı dostu uyarı mesajlarıyla gösterir.

Temel gereksinimlerin üzerine şu ek özellikler geliştirilmiştir: müşteri hesabı (kayıt / giriş, tuzlu SHA-256 şifre), seçilen tarihe göre renklenen interaktif 3D kat planı, takvimden tarih seçme, misafir yorumları, kampanyalar sayfası, Türkçe/İngilizce dil ve gündüz/gece tema desteği, `matplotlib` ile gelir ve doluluk grafikleri ve Gemini tabanlı otel asistanı (sohbet paneli).

### 1.2 Çözülen Problem
Geleneksel veya dosya/tablo bazlı manuel rezervasyon takibinde en sık karşılaşılan problemler şunlardır:
1. Aynı oda için çakışan tarihlerde çift rezervasyon yapılması,
2. Çıkış gününde odanın aynı gün yeni bir müşteriye verilebilmesi gerekirken hatalı tarih karşılaştırmalarıyla odanın boş yere kapalı gösterilmesi,
3. İptal edilen rezervasyonların toplam gelire dahil edilmesi veya iptal sonrası odanın tekrar satışa açılmaması,
4. Oda fiyatı güncellendiğinde geçmiş rezervasyon ücretlerinin geriye dönük bozulması,
5. Veri doğrulama eksiklikleri nedeniyle hatalı tarih/sayı girişlerinde programın çökmesi.

Bu proje, tüm iş kurallarını arayüzden tamamen bağımsız `core/` katmanında merkezileştirerek bu sorunları ortadan kaldırır.

### 1.3 Kullanıcı Rolleri
| Rol | Erişim Yetkisi | Temel İşlemler |
|---|---|---|
| **Müşteri** | Odaları görmek ve uygun oda aramak serbest; rezervasyon, sorgulama ve iptal için telefon + şifre ile müşteri hesabı | Oda listesi ve tip filtreleme, tarih ve kişi sayısına göre uygun oda arama, ücret önizleme ve rezervasyon oluşturma, kendi rezervasyonlarını (`RZ-XXXX`) sorgulama ve iptal etme, konaklama sonrası yorum yazma |
| **Yönetici (Admin)** | Kullanıcı adı + SHA-256 şifre doğrulamalı panel | Günlük özet kartları, oda ekleme/güncelleme/silme (CRUD), rezervasyon arama/güncelleme/iptal, rezervasyonlardan türetilen müşteri listesi, günlük doluluk oranı ve gelir/istatistik analizi |

---

## 2. Kullanılan Teknolojiler

Projenin temel işlevleri (rezervasyon motoru, dosya işlemleri, yönetici ve müşteri panelleri) yalnızca **Python 3 standart kütüphanesi** ile çalışır; bu sayede program başka bir bilgisayarda `pip install` yapılmadan da açılır. Tabloda *opsiyonel* olarak işaretlenen paketler `requirements.txt` ile kurulabilir; kurulu değillerse ilgili ek özellik devre dışı kalır, program çökmez.

| Teknoloji / Modül | Kullanım Amacı | Projedeki Yeri |
|---|---|---|
| **Python 3** | Ana programlama dili, OOP sınıf yapısı, liste/sözlük/küme algoritmaları | Tüm proje |
| **Tkinter (`tkinter`, `ttk`)** | Masaüstü grafik kullanıcı arayüzü (`Frame`, `Notebook`, `Treeview`, `Scrollbar`, `Progressbar`, `messagebox`) | `ui/` katmanı |
| **`json`** | Oda, rezervasyon ve yönetici verilerinin kalıcı JSON dosyalarında saklanması (`ensure_ascii=False`, `indent=2`) | `core/veri_deposu.py`, `data/*.json` |
| **`datetime` (`date`, `datetime`)** | Ekran tarihlerinin (`GG.AA.YYYY`) ve dosya tarihlerinin (`YYYY-AA-GG`) güvenli `date` nesnelerine dönüştürülmesi ve gece/çakışma hesapları | `models/rezervasyon.py`, `core/dogrulama.py`, `core/otel.py`, `core/istatistik.py` |
| **`hashlib`** | Yönetici şifrelerinin düz metin yerine SHA-256 özeti (`hexdigest`) olarak saklanması ve doğrulanması | `core/yetki.py`, `core/veri_deposu.py`, `data/admin.json` |
| **`time` ve `math`** | 3 hatalı giriş sonrası 30 saniyelik kilit zaman damgası (`time.time()`) ve kalan sürenin yukarı yuvarlanması (`math.ceil`) | `core/yetki.py` |
| **`os`** | `config.py` içinde `__file__` üzerinden mutlak dosya yolu üretimi (farklı çalışma dizinlerinden başlatma desteği) | `config.py`, `core/veri_deposu.py` |
| **`secrets`** | Müşteri şifreleri için rastgele tuz üretimi (`token_hex`) | `core/hesap.py` |
| **`matplotlib` *(opsiyonel)*** | Gelir ve istatistik ekranında aylık gelir, oda tipi dağılımı ve doluluk grafikleri (`FigureCanvasTkAgg`); kurulu değilse veriler tablo olarak gösterilir | `ui/admin/istatistik_sayfasi.py` |
| **`Pillow` *(opsiyonel)*** | Giriş ekranlarındaki arka plan görsellerinin pencere boyutuna göre ölçeklenmesi | `ui/giris_arkaplan.py` |
| **LangChain + Chroma + Google Gemini, `python-dotenv` *(opsiyonel)*** | "Otel Asistanı" sohbet paneli: otel bilgi dokümanları üzerinden soru yanıtlama (RAG); API anahtarı `.env` dosyasından okunur | `chatbot/`, `ui/chatbot_panel.py` |

---

## 3. Gereksinim Analizi

Aşağıdaki tablo, proje yönergesindeki Müşteri ve Yönetici gereksinimlerinin kod tabanında hangi sınıf ve metotlar tarafından karşılandığını göstermektedir:

### 3.1 Müşteri İşlemleri Gereksinimleri
| # | Gereksinim | Karşılayan Sınıf / Modül | İlgili Metot / Fonksiyon |
|---|---|---|---|
| M1 | Tüm odaları ve oda tiplerine göre filtrelenmiş odaları listeleme | `Otel` (`core/otel.py`) | `odalari_getir(tip=None)` |
| M2 | Giriş/çıkış tarihi ve kişi sayısına göre uygun odaları arama ve fiyata göre sıralama | `Otel` + `dogrulama` | `tarih_coz()`, `pozitif_tamsayi()`, `uygun_odalari_bul(giris, cikis, kisi)` |
| M3 | İki rezervasyon aralığının `[giris, cikis)` yarı açık kuralına göre çakışmasını engelleme | `Otel` (`core/otel.py`) | `tarihler_cakisiyor_mu()`, `oda_musait_mi()` |
| M4 | Rezervasyon onayından önce gece sayısı ve toplam tutarı önizleme | `Otel` (`core/otel.py`) | `rezervasyon_onizle(oda_no, giris, cikis, kisi)`, `ucret_hesapla()` |
| M5 | Benzersiz `RZ-XXXX` numarasıyla rezervasyon oluşturma ve JSON'a kaydetme | `Otel` + `VeriDeposu` | `rezervasyon_olustur()`, `_yeni_rez_no()`, `_kaydet()` |
| M6 | Rezervasyon numarasıyla sorgulama yapma | `Otel` (`core/otel.py`) | `hesap_ile_rezervasyon_bul(kullanici, rez_no)` → `rezervasyon_bul(rez_no)` |
| M7 | Aktif rezervasyonu iptal etme ve odayı tekrar müsait hâle getirme | `Otel` + `Rezervasyon` | `rezervasyon_iptal(rez_no)`, `Rezervasyon.iptal_et()`, `hesap_ile_rezervasyon_iptal()` (yalnızca kendi rezervasyonu) |
| M8 | Müşteri hesabı açma / giriş yapma; rezervasyon bilgilerini hesaptan alma | `HesapServisi` + `Kullanici` | `kayit_ol()`, `giris_yap()`, `hesap_ile_rezervasyon_olustur()` (hesap başına en fazla 3 aktif rezervasyon) |
| M9 | Ad, soyad ve telefon biçimini doğrulama | `dogrulama` + `Otel` | `ad_dogrula()`, `telefon_dogrula()` (`rezervasyon_olustur` içinde de çağrılır) |

### 3.2 Yönetici (Admin) İşlemleri Gereksinimleri
| # | Gereksinim | Karşılayan Sınıf / Modül | İlgili Metot / Fonksiyon |
|---|---|---|---|
| Y1 | Yönetici girişi doğrulama ve 3 yanlış denemede 30 sn kilitleme | `YetkiServisi` (`core/yetki.py`) | `giris_yap(kullanici, sifre)`, `kilitli_mi()`, `kalan_kilit_suresi()` |
| Y2 | Oda ekleme, güncelleme (aktif rezervasyon kapasite korumalı) ve silme | `Otel` (`core/otel.py`) | `oda_ekle()`, `oda_guncelle()`, `oda_sil()` |
| Y3 | Aktif rezervasyonu olan odanın silinmesini engelleme | `Otel` + `hatalar` | `oda_sil()` → `OdaSilinemezHatasi` |
| Y4 | Rezervasyon arama (no, ad soyad, telefon, oda no — Türkçe İ/I uyumlu) | `Otel` (`core/otel.py`) | `rezervasyon_ara(anahtar)`, `_kucult()` |
| Y5 | Rezervasyon güncelleme (kendi eski tarihiyle çakışmadan) | `Otel` (`core/otel.py`) | `rezervasyon_guncelle(rez_no, ..., haric_rez_no)` |
| Y6 | Rezervasyonlardan türetilen müşteri listesini görüntüleme | `Otel` (`core/otel.py`) | `musterileri_getir()` |
| Y7 | Seçilen tarihteki dolu/boş odalar, doluluk oranı (%) ve oteldeki müşteriler | `IstatistikServisi` (`core/istatistik.py`) | `dolu_odalar()`, `bos_odalar()`, `doluluk_orani()`, `oteldeki_musteriler()` |
| Y8 | Yönetici özet kartları, toplam gelir (iptaller hariç) ve grup analizleri | `IstatistikServisi` (`core/istatistik.py`) | `ozet()`, `toplam_gelir()`, `rez_sayilari()`, `toplam_musteri()`, `tipe_gore_gelir()`, `aylik_gelir()`, `en_populer_oda_tipi()`, `en_cok_rezerve_oda()` |
| Y9 | Eksik/bozuk JSON dosyasında çökmeden varsayılan verilerle açılma | `VeriDeposu` (`core/veri_deposu.py`) | `_json_oku()`, `odalari_yukle()`, `rezervasyonlari_yukle()`, `admin_bilgisi_yukle()` |

---

## 4. Akış Şemaları

> [!NOTE]
> Şemalar Mermaid ile yazılmıştır; GitHub'da doğrudan çizilir, Word/PDF raporu için `docs/akis_semalari/` klasöründeki görseller kullanılır.

### 4.1 Genel Program Akışı

Program `main.py` ile başlar. Önce `VeriDeposu` JSON dosyalarını okur (dosya yoksa ya da bozuksa program çökmez, boş listeyle başlar), ardından `Otel`, `IstatistikServisi`, `YetkiServisi` ve `HesapServisi` nesneleri **bir kez** oluşturulup bütün ekranlara aynı nesneler verilir. Böylece bir ekranda yapılan değişiklik (ör. yeni rezervasyon) diğer ekranlarda da hemen görünür. Program açıldığında kullanıcıyı ana giriş ekranı olarak otelin **Müşteri Vitrini** (müşteri paneli) karşılar; ayrı bir seçim ekranı yoktur. Üst menüdeki "Giriş Yap / Kayıt Ol" ile müşteri hesabına, "Yönetici Girişi" ile yönetici giriş ekranına geçilir. Herhangi bir sayfadan üstteki logoya tıklanarak, yönetici panelinden ise "Çıkış Yap" ile vitrine dönülür. Ekranlar arası geçiş yeni pencere açmadan, `App.goster(sayfa_adi)` ile ilgili `Frame`'in öne getirilmesiyle yapılır. Yönetici paneline giriş yapılmadan gidilmek istenirse `goster` isteği otomatik olarak Yönetici Giriş ekranına yönlendirir.

```mermaid
flowchart TD
    A(["Başla: python main.py"]) --> B["VeriDeposu: odalar, rezervasyonlar,<br/>admin, kullanıcılar ve yorumlar JSON'dan okunur"]
    B --> B1{"Dosya var ve<br/>okunabilir mi?"}
    B1 -- "Hayır" --> B2["Boş liste ile devam et<br/>(program çökmez)"]
    B1 -- "Evet" --> C
    B2 --> C["Otel, IstatistikServisi, YetkiServisi,<br/>HesapServisi nesneleri bir kez oluşturulur"]
    C --> D["App penceresi kurulur,<br/>Müşteri Vitrini (ana giriş ekranı) gösterilir"]
    D --> E{"Kullanıcı ne yapmak istiyor?"}

    E -- "Oda ara / görüntüle" --> F["Uygun Oda Arama (Şema 4.2)"]
    E -- "Rezervasyon yap" --> G{"Müşteri hesabıyla<br/>giriş yapılmış mı?"}
    G -- "Hayır" --> G1["Müşteri Giriş / Kayıt ekranı"]
    G1 --> G
    G -- "Evet" --> H["Rezervasyon Oluşturma (Şema 4.4)"]
    E -- "Rezervasyonlarım: sorgula / iptal" --> I["Rezervasyon İptali (Şema 4.5)"]
    E -- "Üst menü: Yönetici Girişi" --> J{"admin_girisli?"}
    J -- "Hayır" --> K["Yönetici Giriş ekranı (Şema 4.6)"]
    K --> K1{"Kullanıcı adı ve<br/>şifre doğru mu?"}
    K1 -- "Hayır" --> K2["Hata mesajı gösterilir"] --> K
    K1 -- "Evet" --> L["admin_girisli = True"]
    J -- "Evet" --> M
    L --> M["Yönetici Paneli: Özet, Oda Yönetimi,<br/>Rezervasyon Yönetimi, Müşteriler,<br/>Doluluk, Gelir ve İstatistik"]
    M --> N["Çıkış Yap: admin_girisli = False"]
    N --> D
    E -- "Logoya tıkla<br/>(vitrinin başına dön)" --> D

    F --> E
    H --> E
    I --> E
    E -- "Pencereyi kapat" --> Z(["Bitiş: Veriler her işlemde<br/>zaten JSON'a kaydedilmiştir"])
```

### 4.2 Uygun Oda Arama Akış Şeması

Müşteri giriş tarihi, çıkış tarihi ve kişi sayısını girer. Arayüz önce metni tarihe çevirir (`dogrulama.tarih_coz`), sonra `Otel.uygun_odalari_bul(giris, cikis, kisi)` çağrılır. Fonksiyon önce girdileri kontrol eder; ardından her odaya iki soru sorar: *"kapasitesi yetiyor mu?"* ve *"bu tarihlerde boş mu?"*. Kapasite kontrolü ucuz olduğu için önce yapılır; kapasitesi yetmeyen odanın rezervasyonlarına hiç bakılmaz. İki soruyu da geçen odalar fiyata göre ucuzdan pahalıya sıralanıp döndürülür.

```mermaid
flowchart TD
    A(["Başla: Oda Bul butonu"]) --> B[/"Giriş tarihi, çıkış tarihi,<br/>kişi sayısı girilir"/]
    B --> C{"Tarihler GG.AA.YYYY<br/>biçiminde geçerli mi?"}
    C -- "Hayır" --> X1["DogrulamaHatasi:<br/>'Geçersiz tarih'"] --> XE
    C -- "Evet" --> D{"cikis <= giris?"}
    D -- "Evet" --> X2["DogrulamaHatasi: 'Çıkış tarihi giriş<br/>tarihinden sonra olmalıdır.'"] --> XE
    D -- "Hayır" --> E{"giris < bugün?"}
    E -- "Evet" --> X3["DogrulamaHatasi: 'Giriş tarihi<br/>bugünden önce olamaz.'"] --> XE
    E -- "Hayır" --> F{"kişi pozitif bir<br/>tam sayı mı?"}
    F -- "Hayır" --> X4["DogrulamaHatasi: 'Kişi sayısı pozitif<br/>bir tam sayı olmalıdır.'"] --> XE
    F -- "Evet" --> G["uygunlar = [ ]"]
    G --> H{"Sırada kontrol edilecek<br/>oda var mı?"}
    H -- "Evet" --> I{"oda.kapasite < kisi?"}
    I -- "Evet (atla)" --> H
    I -- "Hayır" --> J{"oda_musait_mi(oda, giris, cikis)?<br/>(Şema 4.3)"}
    J -- "Hayır (atla)" --> H
    J -- "Evet" --> K["uygunlar.append(oda)"] --> H
    H -- "Hayır" --> L["uygunlar fiyata göre sıralanır<br/>(ucuzdan pahalıya)"]
    L --> M{"Liste boş mu?"}
    M -- "Evet" --> N["'Uygun Oda Bulunamadı'<br/>bilgisi gösterilir"] --> Z
    M -- "Hayır" --> O["Uygun odalar kat planında<br/>ve listede gösterilir"] --> Z
    XE["messagebox.showerror ile<br/>hata nedeni gösterilir"] --> Z(["Bitiş"])
```

### 4.3 Tarih Çakışması Kontrolü Akış Şeması

Bir odanın belirli tarihlerde boş olup olmadığını `Otel.oda_musait_mi(oda_no, giris, cikis, haric_rez_no=None)` belirler. Fonksiyon bütün rezervasyonları tek tek dolaşır; iptal edilmiş olanları, başka odaya ait olanları ve (güncelleme sırasında) güncellenen rezervasyonun kendisini atlar. Kalan her rezervasyon için `tarihler_cakisiyor_mu` çağrılır; **bir tane bile** çakışma bulunursa döngü beklemeden `False` döndürür. Hiç çakışma yoksa oda müsaittir.

```mermaid
flowchart TD
    A(["Başla: oda_musait_mi(oda_no, giris, cikis, haric_rez_no)"]) --> B{"Sırada kontrol edilecek<br/>rezervasyon var mı?"}
    B -- "Hayır" --> T(["Bitiş: True döndür<br/>(oda müsait)"])
    B -- "Evet" --> C{"rez.aktif_mi()?"}
    C -- "Hayır: iptal edilmiş,<br/>odayı tutmaz" --> B
    C -- "Evet" --> D{"rez.oda_no == oda_no?"}
    D -- "Hayır: başka oda" --> B
    D -- "Evet" --> E{"rez.no == haric_rez_no?"}
    E -- "Evet: güncellenen<br/>rezervasyonun kendisi" --> B
    E -- "Hayır" --> F{"tarihler_cakisiyor_mu:<br/>rez.giris < cikis<br/>VE giris < rez.cikis ?"}
    F -- "Hayır" --> B
    F -- "Evet" --> Y(["Bitiş: False döndür<br/>(oda dolu)"])
```

**Örnek (10–15 Kasım rezervasyonu varken):**

| Yeni talep | `10 < cikis` | `giris < 15` | Sonuç |
|---|---|---|---|
| 12–17 Kasım | 10 < 17 ✔ | 12 < 15 ✔ | **Çakışır → oda dolu** |
| 15–17 Kasım | 10 < 17 ✔ | 15 < 15 ✘ | Çakışmaz → oda müsait (çıkış günü yeni giriş yapılabilir) |
| 05–10 Kasım | 10 < 10 ✘ | 5 < 15 ✔ | Çakışmaz → oda müsait |

### 4.4 Rezervasyon Oluşturma Akış Şeması

Müşteri kat planından boş bir odaya tıklar ve "Rezervasyonu Tamamla" der. Rezervasyon müşteri hesabına bağlı olduğundan ad, soyad ve telefon hesap bilgilerinden alınır. Önce `rezervasyon_onizle` ile **kayıt yapmadan** bütün kontroller çalıştırılır ve müşteriye oda, tarihler, gece sayısı, gecelik fiyat ve toplam tutar gösterilir. Müşteri onaylarsa `hesap_ile_rezervasyon_olustur` hesap başına aktif rezervasyon sınırını (3) kontrol eder ve `rezervasyon_olustur`'u çağırır. Arama ekranında oda uygun görünmüş olsa bile kontroller burada **bir kez daha** yapılır; çünkü arama ile onay arasında başka biri aynı odayı almış olabilir.

```mermaid
flowchart TD
    A(["Başla: Rezervasyonu Tamamla"]) --> B{"Oda seçildi mi?"}
    B -- "Hayır" --> X0["'Lütfen önce kat planından<br/>müsait bir oda seçin' uyarısı"] --> Z
    B -- "Evet" --> C{"Müşteri hesabıyla<br/>giriş yapılmış mı?"}
    C -- "Hayır" --> C1["'Giriş yapmanız gerekiyor'<br/>Giriş / Kayıt ekranına yönlendir"] --> Z
    C -- "Evet" --> D["rezervasyon_onizle(oda, giris, cikis, kisi)<br/>(kayıt YAPMAZ, sadece kontrol eder)"]
    D --> D1{"Kontroller geçti mi?<br/>(tarih, oda var mı, kapasite, çakışma)"}
    D1 -- "Hayır" --> XE
    D1 -- "Evet" --> E[/"Onay penceresi: oda, tarihler, gece sayısı,<br/>gecelik fiyat, gece × fiyat = toplam"/]
    E --> F{"Müşteri onaylıyor mu?"}
    F -- "Hayır" --> Z
    F -- "Evet" --> G{"Hesabın aktif rezervasyon<br/>sayısı >= 3 mü?"}
    G -- "Evet" --> X1["SinirHatasi"] --> XE
    G -- "Hayır" --> H{"Ad, soyad, telefon dolu mu?<br/>Ad harf, telefon 10-11 rakam mı?"}
    H -- "Hayır" --> X2["DogrulamaHatasi"] --> XE
    H -- "Evet" --> I{"_girdi_kontrol: cikis > giris,<br/>giris >= bugün, kişi > 0 ?"}
    I -- "Hayır" --> X3["DogrulamaHatasi"] --> XE
    I -- "Evet" --> J{"oda_bul: oda sistemde var mı?"}
    J -- "Hayır" --> X4["BulunamadiHatasi"] --> XE
    J -- "Evet" --> K{"kisi > oda.kapasite?"}
    K -- "Evet" --> X5["KapasiteHatasi"] --> XE
    K -- "Hayır" --> L{"oda_musait_mi?<br/>(Şema 4.3)"}
    L -- "Hayır" --> X6["CakismaHatasi"] --> XE
    L -- "Evet" --> M["gece = (cikis - giris).days<br/>toplam = gece × oda.fiyat"]
    M --> N["_yeni_rez_no(): en büyük numara + 1<br/>(ör. RZ-0007)"]
    N --> O["Rezervasyon nesnesi oluşturulur,<br/>durum = Aktif, listeye eklenir"]
    O --> P["_kaydet(): odalar.json ve<br/>rezervasyonlar.json güncellenir"]
    P --> Q["'Rezervasyon oluşturuldu: RZ-0007'<br/>bilgi mesajı"] --> Z
    XE["messagebox.showerror ile<br/>hata nedeni gösterilir"] --> Z(["Bitiş"])
```

### 4.5 Rezervasyon İptal Akış Şeması

Müşteri "Rezervasyonlarım" listesinden bir rezervasyon seçer. İptal butonu yalnızca rezervasyon aktifse ve çıkış tarihi henüz geçmemişse etkin olur. Müşteri onay verince `hesap_ile_rezervasyon_iptal` rezervasyonun gerçekten bu müşteriye ait olduğunu kontrol eder, ardından `rezervasyon_iptal` çağrılır. Kayıt **silinmez**; yalnızca durumu `İptal` yapılır. Böylece geçmiş korunur, `oda_musait_mi` iptal edilen kaydı atladığı için oda o tarihler için tekrar müsait olur ve gelir hesabı bu kaydı dışarıda bırakır. Yönetici panelindeki iptal de aynı `rezervasyon_iptal` fonksiyonunu kullanır (sahiplik kontrolü olmadan).

```mermaid
flowchart TD
    A(["Başla: Rezervasyonlarım"]) --> B[/"Listeden rezervasyon seçilir<br/>(RZ no ile detay gösterilir)"/]
    B --> C{"Durum Aktif VE<br/>çıkış tarihi > bugün?"}
    C -- "Hayır" --> C1["İptal butonu pasif kalır"] --> Z
    C -- "Evet" --> D["İptal Et butonuna basılır"]
    D --> E{"'Emin misiniz?'<br/>onayı verildi mi?"}
    E -- "Hayır" --> Z
    E -- "Evet" --> F{"Müşteri giriş yapmış mı?"}
    F -- "Hayır" --> X1["YetkiHatasi"] --> XE
    F -- "Evet" --> G{"rezervasyon_bul: RZ no<br/>sistemde var mı?"}
    G -- "Hayır" --> X2["BulunamadiHatasi"] --> XE
    G -- "Evet" --> H{"Rezervasyon bu müşterinin mi?<br/>(telefon eşleşiyor mu)"}
    H -- "Hayır" --> X3["YetkiHatasi: 'Bu rezervasyon size ait değil.'"] --> XE
    H -- "Evet" --> I{"rez.aktif_mi()?"}
    I -- "Hayır" --> X4["DogrulamaHatasi: 'zaten iptal edilmiş'"] --> XE
    I -- "Evet" --> J["rez.iptal_et(): durum = İptal<br/>(kayıt silinmez)"]
    J --> K["_kaydet(): rezervasyonlar.json güncellenir"]
    K --> L["Oda bu tarihlerde yeniden müsait olur<br/>(oda_musait_mi iptalleri atlar)"]
    L --> M["'RZ-xxxx iptal edildi' mesajı,<br/>liste yenilenir"] --> Z
    XE["messagebox.showerror ile<br/>hata nedeni gösterilir"] --> Z(["Bitiş"])
```

---

### 4.6 Yönetici Giriş Kontrolü Akış Şeması

Yönetici paneline yetkisiz erişimi ve kaba kuvvet (brute-force) şifre denemelerini engellemek için `core/yetki.py` içerisindeki `YetkiServisi` sınıfı iki aşamalı bir güvenlik akışı uygular:
1. **Kilit Kontrolü (`time.time()` ve `math.ceil`):** Ardışık `MAKS_HATALI_GIRIS = 3` hatalı deneme sonrasında sistem hesabı `KILIT_SURESI_SN = 30` saniye boyunca kilitler. Kilit süresi bitmeden doğru şifre girilse dahi `YetkiHatasi` fırlatılarak giriş reddedilir. Süre dolduğunda sayaç ve kilit zamanı otomatik sıfırlanır.
2. **Boş Alan Doğrulama ve SHA-256 Özet Karşılaştırması:** Kilit yoksa önce kullanıcı adı ve şifrenin metin (`str`) olduğu ve boş bırakılmadığı kontrol edilir (bu adımda `DogrulamaHatasi` fırlatılır ve hatalı giriş sayacı artırılmaz). Ardından girilen şifrenin `hashlib.sha256(sifre.encode("utf-8")).hexdigest()` özeti alınarak `data/admin.json` içindeki kayıtlı özetle karşılaştırılır. Başarılı girişte sayaç sıfırlanır ve `True` döndürülür.

#### Diyagram 1 — Mermaid Akış Şeması (Markdown / GitHub / PDF Araçları İçin)
```mermaid
flowchart TD
    A(["Başla: Yönetici Giriş Ekranı"]) --> B[/"Kullanıcı Adı ve Şifre Girilir"/]
    B --> C{"Hesap Kilitli mi?<br/>(simdi < kilit_bitis_zamani)"}
    C -- "Evet" --> D["Kalan Süreyi Hesapla<br/>kalan = max(1, ceil(kilit_bitis - simdi))"]
    D --> E["YetkiHatasi Fırlat:<br/>'Lütfen X saniye sonra tekrar deneyin'"]
    E --> Z(["Bitiş: Panel Açılmaz / Hata Gösterilir"])

    C -- "Hayır (Süre Dolmuşsa Sayacı Sıfırla)" --> F{"Tip str Değil mi veya<br/>Alanlar Boş mu?"}
    F -- "Evet" --> G["DogrulamaHatasi Fırlat:<br/>'Kullanıcı adı ve şifre boş bırakılamaz'<br/>(Hatalı sayaç artırılmaz)"]
    G --> Z

    F -- "Hayır" --> H["Girilen Şifrenin SHA-256 Özetini Al<br/>sha256(sifre.encode('utf-8')).hexdigest()"]
    H --> I{"kullanici.strip() == kayitli_kullanici<br/>VE girilen_ozet == kayitli_ozet?"}

    I -- "Evet" --> J["hatali_giris_sayisi = 0<br/>kilit_bitis_zamani = 0.0"]
    J --> K["True Döndür -> app.admin_girisli = True"]
    K --> L(["Bitiş: Yönetici Paneline Yönlendir"])

    I -- "Hayır" --> M["hatali_giris_sayisi += 1"]
    M --> N{"hatali_giris_sayisi >= 3?"}
    N -- "Evet" --> O["kilit_bitis_zamani = simdi + 30"]
    O --> P["YetkiHatasi Fırlat:<br/>'3 kez hatalı giriş... 30 saniye kilitlendi'"]
    P --> Z

    N -- "Hayır" --> Q["YetkiHatasi Fırlat:<br/>'Kullanıcı adı veya şifre hatalı.'"]
    Q --> Z
```

#### Diyagram 2 — ASCII / Metin Akış Şeması (Word / PDF Çıktısı Yedeği)
```text
                        [ BAŞLA: Yönetici Giriş Ekranı ]
                                       │
                                       ▼
                        / Kullanıcı Adı ve Şifre Gir /
                                       │
                                       ▼
                  < simdi < kilit_bitis_zamani (Kilitli mi?) >
                     ├── EVET ──► kalan = max(1, ceil(kilit_bitis - simdi))
                     │            ──► [YetkiHatasi: "Lütfen X saniye sonra tekrar deneyin"]
                     │            ──► ( BİTİŞ: Panel Açılmaz )
                     ▼
                   HAYIR (Süre dolduysa kilit_bitis ve sayaç sıfırlanır)
                     │
                     ▼
                  < Girdi tipi str değil mi veya alanlar boş mu? >
                     ├── EVET ──► [DogrulamaHatasi: "Boş bırakılamaz" (sayaç artmaz)]
                     │            ──► ( BİTİŞ: Panel Açılmaz )
                     ▼
                   HAYIR
                     │
                     ▼
                  [ girilen_ozet = sha256(sifre.encode("utf-8")).hexdigest() ]
                     │
                     ▼
                  < kullanici.strip() == kayitli_kullanici VE girilen_ozet == kayitli_ozet? >
                     ├── EVET ──► hatali_giris_sayisi = 0; kilit_bitis_zamani = 0.0
                     │            ──► True döndür -> app.admin_girisli = True
                     │            ──► ( BİTİŞ: Yönetici Paneline Geç )
                     ▼
                   HAYIR
                     │
                     ▼
                  [ hatali_giris_sayisi += 1 ]
                     │
                     ▼
                  < hatali_giris_sayisi >= 3? >
                     ├── EVET ──► kilit_bitis_zamani = simdi + 30
                     │            ──► [YetkiHatasi: "3 kez hatalı giriş, 30 sn kilitlendi"]
                     │            ──► ( BİTİŞ: Panel Açılmaz )
                     └── HAYIR ─► [YetkiHatasi: "Kullanıcı adı veya şifre hatalı."]
                                  ──► ( BİTİŞ: Panel Açılmaz )
```

---

## 5. Yazılım Tasarımı ve Kod Organizasyonu

### 5.1 Katmanlı Mimari ve Bağımlılık Yönü (`ui → core → models`)
Proje, sorumlulukların ayrılması (Separation of Concerns) prensibine göre üç katmanlı olarak tasarlanmıştır:
- **`models/` (`Oda`, `Musteri`, `Rezervasyon`, `Kullanici`):** Veriyi temsil eden varlık sınıflarıdır. Sözlük dönüşümleri (`to_dict`, `from_dict`) ve temel nesne metotları (`aktif_mi`, `iptal_et`, `tarihte_konakliyor_mu`) burada yer alır.
- **`core/` (`Otel`, `IstatistikServisi`, `YetkiServisi`, `HesapServisi`, `VeriDeposu`, `dogrulama`, `hatalar`):** Tüm iş mantığı, doğrulamalar, dosya okuma/yazma ve istatistik hesapları buradadır. Hiçbir `core/` modülü `tkinter` import etmez.
- **`ui/` (`App`, `MusteriPaneli`, `MusteriGiris`, `AdminGiris`, `AdminPaneli` ve alt sayfalar):** Yalnızca arayüz bileşenlerini yönetir; `Otel`, `IstatistikServisi` ve `YetkiServisi` metotlarını çağırır ve `OtelHatasi` istisnalarını yakalayarak `messagebox` ile gösterir.

### 5.2 Klasör ve Dosya Organizasyonu
```text
mini-otel-rezervasyon/
├── main.py                      # Başlangıç: VeriDeposu ve servisleri bir kez oluşturur, App'i açar
├── config.py                    # Sabitler: dosya yolları (__file__ tabanlı), formatlar, oda tipleri, sınırlar
├── requirements.txt             # Opsiyonel paketler (matplotlib, Pillow, sohbet asistanı)
├── data/
│   ├── odalar.json              # 20 başlangıç odası
│   ├── rezervasyonlar.json      # Rezervasyonlar (gömülü müşteri bilgisi ile)
│   ├── admin.json               # Yönetici kullanıcı adı ve SHA-256 şifre özeti
│   ├── kullanicilar.json        # Müşteri hesapları (tuzlu şifre özeti; depoya eklenmez)
│   └── yorumlar.json            # Misafir yorumları
├── models/
│   ├── oda.py, musteri.py, rezervasyon.py, kullanici.py
├── core/
│   ├── hatalar.py               # OtelHatasi ve 7 alt hata sınıfı
│   ├── dogrulama.py             # Girdi doğrulama fonksiyonları
│   ├── veri_deposu.py           # class VeriDeposu (JSON okuma/yazma)
│   ├── otel.py                  # class Otel (oda ve rezervasyon iş mantığı)
│   ├── istatistik.py            # class IstatistikServisi
│   ├── yetki.py                 # class YetkiServisi (yönetici girişi)
│   └── hesap.py                 # class HesapServisi (müşteri hesapları)
├── chatbot/                     # Otel asistanı (opsiyonel)
├── ui/
│   ├── app.py                   # App(tk.Tk): pencere, üst menü, sayfa geçişleri
│   ├── ortak.py                 # Renkler, fontlar, Sayfa, Tablo, EtiketButon, TakvimSecici
│   ├── ana_ekran.py             # Eski seçim ekranı (artık açılmıyor, bkz. 8.1)
│   ├── musteri_paneli.py        # Müşteri paneli
│   ├── musteri_giris.py         # Müşteri giriş / kayıt
│   ├── admin_giris.py           # Yönetici girişi
│   ├── sahne3d.py, galeri.py    # 3D kat planı, kapak ve galeri
│   ├── kampanyalar.py, chatbot_panel.py, giris_arkaplan.py, ceviriler.py
│   └── admin/                   # admin_paneli + ozet, oda_yonetimi, rezervasyon_yonetimi,
│                                #   musteri_listesi, doluluk_sayfasi, istatistik_sayfasi
├── docs/                        # Rapor, akış şemaları, ekran görüntüleri
└── test/
    ├── test_algoritma.py        # 100 rezervasyon motoru testi
    ├── test_servisler.py        # 99 servis / doğrulama / dosya testi
    ├── test_senaryolar.py       # 17 uçtan uca senaryo
    ├── test_hesap.py            # 46 müşteri hesabı testi
    └── test_giris_arkaplan.py   # 7 arayüz arka plan testi
```

### 5.3 Temel Sınıf İlişkileri Diyagramı
```text
Oda ◄──── Rezervasyon ────► Musteri
 ▲             ▲
 └──── Otel ───┘ ◄─── IstatistikServisi
        │
        ▼
   VeriDeposu ──► data/*.json

YetkiServisi ──► VeriDeposu ──► data/admin.json
HesapServisi ──► VeriDeposu ──► data/kullanicilar.json   (Kullanici ──► Musteri)

App(tk.Tk) ──► Sayfa(tk.Frame) ◄── MusteriPaneli, MusteriGiris, AdminGiris, AdminPaneli, ...
```

### 5.4 Sınıflar, Özellikler ve Metotlar

| Sınıf (dosya) | Tuttuğu veri (özellikler) | Önemli metotlar | Kullanılan OOP öğeleri |
|---|---|---|---|
| `Oda` (`models/oda.py`) | `no`, `tip`, `kapasite`, `fiyat` | `to_dict()`, `from_dict(d)` | `@classmethod` ile sözlükten nesne üretme |
| `Musteri` (`models/musteri.py`) | `ad`, `soyad`, `telefon` | `tam_ad`, `to_dict()`, `from_dict(d)` | `@property` (`tam_ad` hesaplanan özellik) |
| `Rezervasyon` (`models/rezervasyon.py`) | `no`, `musteri` (bir `Musteri` nesnesi), `oda_no`, `giris`, `cikis` (`date`), `kisi`, `gece`, `toplam`, `durum`, `olusturma` | `aktif_mi()`, `iptal_et()`, `tarihte_konakliyor_mu(tarih)`, `to_dict()`, `from_dict(d)` | Bileşim (composition): rezervasyonun içinde müşteri nesnesi |
| `Kullanici` (`models/kullanici.py`) | `ad`, `soyad`, `telefon`, `sifre_ozeti`, `tuz`, `olusturma` | `tam_ad`, `musteri()`, `to_dict()`, `from_dict(d)` | `@property`, `@classmethod` |
| `Otel` (`core/otel.py`) | `depo`, `odalar` (liste), `rezervasyonlar` (liste) | Oda: `oda_bul`, `oda_ekle`, `oda_guncelle`, `oda_sil`. Rezervasyon: `uygun_odalari_bul`, `oda_musait_mi`, `rezervasyon_onizle`, `rezervasyon_olustur`, `rezervasyon_iptal`, `rezervasyon_guncelle`, `rezervasyon_ara`, `musterileri_getir` | `@staticmethod` (`tarihler_cakisiyor_mu`, `gece_sayisi`, `ucret_hesapla`): nesne durumuna ihtiyaç duymayan saf hesaplar |
| `IstatistikServisi` (`core/istatistik.py`) | `otel` | `dolu_odalar`, `bos_odalar`, `doluluk_orani`, `oteldeki_musteriler`, `rez_sayilari`, `toplam_gelir`, `ozet`, `tipe_gore_gelir`, `aylik_gelir` | Veriyi kopyalamaz; her çağrıda `Otel`'in güncel listelerinden hesaplar |
| `YetkiServisi` (`core/yetki.py`) | Yönetici bilgisi, `hatali_giris_sayisi`, `kilit_bitis_zamani` | `giris_yap`, `kilitli_mi`, `kalan_kilit_suresi` | Kapsülleme: deneme sayacı dışarıdan değiştirilemez |
| `HesapServisi` (`core/hesap.py`) | `kullanicilar` (liste), `aktif_kullanici` | `kayit_ol`, `giris_yap`, `cikis_yap`, `sifre_ozeti` | Tuzlu SHA-256 ile şifre saklama |
| `VeriDeposu` (`core/veri_deposu.py`) | JSON dosya yolları | `odalari_yukle/kaydet`, `rezervasyonlari_yukle/kaydet`, `kullanicilari_yukle/kaydet`, `admin_bilgisi_yukle`, `yorumlari_yukle/kaydet` | Dosya işlemleri tek sınıfta toplanmıştır; diğer sınıflar dosya yolunu bilmez |
| `OtelHatasi` ve 7 alt sınıfı (`core/hatalar.py`) | Hata mesajı | — | Kalıtım: hepsi `OtelHatasi`'ndan türer, arayüz tek `except OtelHatasi` ile hepsini yakalar |
| `App` (`ui/app.py`), `Sayfa` ve alt sayfalar | Pencere, sayfa sözlüğü, oturum durumu (`admin_girisli`) | `goster(sayfa_adi)`, `yenile()`, `gizlendi()` | Kalıtım: `App(tk.Tk)`, `Sayfa(tk.Frame)`; her ekran `Sayfa`'dan türer ve `yenile()`'yi kendine göre yazar (çok biçimlilik) |

**Bağımlılık yönü:** `ui → core → models`. `core/` hiçbir yerde `tkinter` kullanmaz; bu sayede iş kuralları arayüz açılmadan konsoldan test edilebilmiştir (Bölüm 10). Arayüz, iş kuralı içermez: bir işlem yapılacağında `Otel` veya servis metodunu çağırır, hata gelirse mesaj olarak gösterir.

### 5.5 Veri Yapıları ve Tercih Nedenleri

| Veri yapısı | Nerede | Neden tercih edildi |
|---|---|---|
| **Liste** (`list`) | `Otel.odalar`, `Otel.rezervasyonlar`, `HesapServisi.kullanicilar`, `uygun_odalari_bul` sonucu | Kayıtların sırası korunur, JSON'daki diziye doğrudan karşılık gelir, `for` ile dolaşmak ve `sort(key=...)` ile fiyata göre sıralamak kolaydır. 20 oda ve yüzlerce rezervasyon için doğrusal tarama yeterince hızlıdır. |
| **Sözlük** (`dict`) | `to_dict()` / `from_dict()` dönüşümleri, `rezervasyon_onizle` sonucu, `ozet()` sonucu, `tipe_gore_gelir` ve `aylik_gelir` gruplamaları, `App.sayfalar` | Alan adıyla erişim sağlar (`kayit["oda_no"]`). JSON nesneleri Python'da sözlük olarak okunur. Gruplama istatistiklerinde anahtar olarak oda tipi veya `"2026-12"` gibi ay kullanılır, toplamlar değer olarak birikir. `App.sayfalar` sözlüğü sayfa adından sayfa nesnesine anında ulaşır. |
| **Küme** (`set`) | Toplam müşteri sayısı, dolu oda numaraları | Aynı müşterinin birden fazla rezervasyonu olsa bile bir kez sayılması için tekrarları otomatik eler. |
| **`date` nesnesi** | `Rezervasyon.giris`, `Rezervasyon.cikis` | Tarihler metin olarak değil `datetime.date` olarak tutulur; `<` ile karşılaştırma ve `cikis - giris` ile gün farkı doğrudan yapılabilir. Dosyaya yazarken `YYYY-AA-GG` metnine çevrilir. |
| **Nesne** (sınıf örnekleri) | `Oda`, `Rezervasyon`, `Musteri`, `Kullanici` | Bir kaydın verisi ve o veriyle ilgili davranış (`aktif_mi`, `iptal_et`) bir arada durur; `rez["durum"] == "Aktif"` gibi tekrar eden kontroller yerine `rez.aktif_mi()` yazılır. |

---

## 6. Tarih ve Oda Uygunluğu, Doluluk ve Gelir Algoritmaları

### 6.1 Tarih Çakışması ve Oda Uygunluğu Algoritması
`core/otel.py` içindeki rezervasyon motoru, her rezervasyonu **`[giris, cikis)` yarı açık aralığı** olarak modeller; giriş günü konaklamaya dahildir, çıkış günü ise oda boşaldığı için hariç tutulur.

İki rezervasyon aralığının çakışma koşulu (`Otel.tarihler_cakisiyor_mu`):
$$\text{Çakışma} \iff (g_1 < c_2) \land (g_2 < c_1)$$

| Mevcut Rezervasyon | Yeni Talep | Beklenen Sonuç | Açıklama |
|---|---|---|---|
| 10–15 Kasım | 12–17 Kasım | **Çakışır (`True`)** | Kısmen üst üste biniyor |
| 10–15 Kasım | 15–18 Kasım | **Çakışmaz (`False`)** | Çıkış günü yeni giriş yapılabilir (`15 < 15` yanlıştır) |
| 10–15 Kasım | 05–10 Kasım | **Çakışmaz (`False`)** | Giriş günü çıkış yapılabilir (`10 < 10` yanlıştır) |
| 10–15 Kasım | 08–20 Kasım | **Çakışır (`True`)** | Yeni talep mevcut rezervasyonu kapsıyor |
| 10–15 Kasım | 11–13 Kasım | **Çakışır (`True`)** | Yeni talep mevcut rezervasyonun içinde |
| 10–15 Kasım (`İptal`) | 12–17 Kasım | **Müsait** | `oda_musait_mi` iptal edilmiş kayıtları atlar |

Diğer çekirdek kurallar (`core/otel.py`):
- **`oda_musait_mi(oda_no, giris, cikis, haric_rez_no=None)`:** İptal edilmiş rezervasyonları ve başka odaları atlar; güncelleme işleminde kendi eski tarihleriyle çakışmaması için `haric_rez_no` parametresini yok sayar.
- **`uygun_odalari_bul(giris, cikis, kisi)`:** Önce `_girdi_kontrol` ile tarih/kişi doğrulaması yapar, kapasitesi yetmeyen ve dolu odaları eler, uygun odaları `oda.fiyat` değerine göre ucuzdan pahalıya sıralar.
- **`rezervasyon_olustur(...)`:** Arayüzde arama yapılmış olsa bile `_rezervasyon_kontrol` ile oda varlığı (`BulunamadiHatasi`), kapasite (`KapasiteHatasi`) ve çakışma (`CakismaHatasi`) kontrollerini sunucu/core tarafında tekrar uygular.
- **`_yeni_rez_no()`:** `len(rezervasyonlar) + 1` yerine mevcut numaralardaki en büyük sayıyı bulup `+ 1` ekleyerek (`RZ-0001` formatında) silme veya bozuk kayıt durumlarında numara çakışmasını önler.

#### 6.1.1 Çakışma formülü nasıl bulundu? (Tersinden düşünme ve De Morgan)

İki rezervasyonun ne zaman çakıştığını doğrudan yazmak zordur; çünkü kısmi binme, biri diğerinin içinde olma, biri diğerini kapsama gibi birçok durum vardır. Bunun yerine **ne zaman çakışmadığını** düşündük. İki aralık yalnızca iki durumda çakışmaz:

1. Birinci rezervasyon, ikincisi başlamadan **bitmiştir**: `cikis1 <= giris2`
2. İkinci rezervasyon, birincisi başlamadan **bitmiştir**: `cikis2 <= giris1`

Yani: `Çakışmıyor = (cikis1 <= giris2) VEYA (cikis2 <= giris1)`

Çakışma bunun tersidir. De Morgan kuralına göre `DEĞİL (A VEYA B) = (DEĞİL A) VE (DEĞİL B)` olduğundan:

`Çakışıyor = DEĞİL(cikis1 <= giris2) VE DEĞİL(cikis2 <= giris1)`
`Çakışıyor = (giris2 < cikis1) VE (giris1 < cikis2)`

Koddaki tek satır tam olarak budur: `return giris1 < cikis2 and giris2 < cikis1`. Bu formül yukarıdaki tablodaki beş durumun hepsini tek bir koşulla doğru sonuçlandırır; her durum için ayrı `if` yazmaya gerek kalmaz.

**Neden `<` kullanıldı, `<=` değil?** Çıkış günü oda boşalır. 10–15 Kasım rezervasyonu varken 15–17 Kasım talebinde `15 < 15` yanlış olduğu için çakışma çıkmaz ve yönergedeki *"ilk müşterinin çıkış yaptığı tarihten itibaren oda yeni rezervasyonlar için kullanılabilir olmalıdır"* kuralı sağlanır. `<=` kullansaydık aynı gün çıkış-giriş yapılamazdı.

#### 6.1.2 Uygun oda arama adımları (`uygun_odalari_bul`)

1. **Girdiler kontrol edilir** (`_girdi_kontrol`): çıkış girişten sonra mı, giriş bugünden önce değil mi, kişi sayısı pozitif bir tam sayı mı. Bu kontrol olmasaydı, örneğin ters tarihler girildiğinde hiçbir rezervasyonla çakışma bulunmaz ve bütün odalar "uygun" görünürdü.
2. Boş bir `uygunlar` listesi açılır ve otelin bütün odaları tek tek dolaşılır.
3. **Kapasite kontrolü önce yapılır:** `oda.kapasite < kisi` ise oda hemen atlanır. Bu kontrol tek bir karşılaştırmadır; kapasitesi yetmeyen oda için rezervasyon listesini taramaya gerek kalmaz.
4. **Tarih kontrolü:** `oda_musait_mi` o odanın aktif rezervasyonlarından herhangi biriyle çakışma var mı diye bakar (Şema 4.3).
5. İki kontrolü de geçen oda listeye eklenir; liste sonunda `sort(key=lambda oda: oda.fiyat)` ile ucuzdan pahalıya sıralanır.

Böylece yönergenin istediği gibi oda yalnızca "genel olarak dolu/boş" diye değil, **seçilen tarih aralığına göre** değerlendirilir. Odalar `n`, rezervasyonlar `r` adet ise en kötü durumda `n × r` karşılaştırma yapılır; 20 oda ve yüzlerce rezervasyon için bu anında sonuç verir.

#### 6.1.3 Kapasite kontrolü

Kapasite iki yerde kontrol edilir: aramada (`oda.kapasite < kisi` olan oda listelenmez) ve rezervasyon oluşturulurken (`_rezervasyon_kontrol` içinde `kisi > oda.kapasite` ise `KapasiteHatasi`). İkinci kontrol gereklidir, çünkü yönetici panelinden ya da başka bir yoldan arama yapılmadan rezervasyon oluşturulmak istenebilir. Motor arayüze güvenmez; her kural motorun içinde de vardır.

#### 6.1.4 Konaklama süresi ve ücret hesabı

- `gece_sayisi(giris, cikis) = (cikis - giris).days`. İki `date` nesnesinin farkı bir `timedelta` verir; `.days` gün sayısını döndürür. Kullanıcıdan gece sayısı ayrıca istenmez.
- `ucret_hesapla(oda, giris, cikis)`: `toplam = gece × oda.fiyat`.
- **Örnek:** Oda 201 (Çift Kişilik, 2.700 ₺/gece), 10.03.2027 → 13.03.2027: `gece = 3`, `toplam = 3 × 2.700 = 8.100 ₺`.
- Hesaplanan `gece` ve `toplam` rezervasyon kaydına **o anki fiyatla** yazılır. Yönetici daha sonra odanın fiyatını değiştirse bile eski rezervasyonların tutarı değişmez; müşteri onayladığı fiyatı öder.

#### 6.1.5 Rezervasyon güncelleme adımları (`rezervasyon_guncelle`)

Yönetici bir rezervasyonun odasını, tarihlerini veya kişi sayısını değiştirdiğinde:

1. Rezervasyon numarayla bulunur; yoksa `BulunamadiHatasi`, iptal edilmişse `DogrulamaHatasi` verilir.
2. Yeni değerler, yeni rezervasyon oluştururken kullanılan **aynı** `_rezervasyon_kontrol` fonksiyonundan geçer: tarih, oda var mı, kapasite, çakışma.
3. **`haric_rez_no` parametresi:** Çakışma kontrolünde güncellenen rezervasyonun kendisi atlanır. Bu olmasaydı, örneğin 10–15 Kasım rezervasyonunu 10–14 Kasım'a kısaltmak isteyen yönetici, rezervasyonun kendi eski tarihleriyle "çakışıyor" hatası alırdı.
4. Gece sayısı ve toplam ücret yeni değerlere göre yeniden hesaplanır, kayıt güncellenir ve `_kaydet()` ile dosyaya yazılır.

Yönetici eski kayıtları düzeltebilsin diye güncellemede geçmiş tarihe izin verilir (`gecmise_izin=True`); yeni rezervasyonda ise geçmiş tarih kabul edilmez.

#### 6.1.6 Rezervasyon numarası (`_yeni_rez_no`)

Numara `len(rezervasyonlar) + 1` ile değil, mevcut numaraların **en büyüğü + 1** ile üretilir. Kayıt sayısı ile numara her zaman aynı olmayabilir; örneğin dosyadan bir kayıt elle silinirse `len + 1` daha önce verilmiş bir numarayı tekrar üretir. En büyük + 1 yöntemi numaraların her zaman benzersiz kalmasını sağlar. Biçim `RZ-0001`, `RZ-0002` şeklindedir (`config.REZ_NO_ONEKI`).

---

### 6.2 Doluluk ve Gelir Hesaplamasının Açıklaması

Yönetici özet, doluluk ve istatistik ekranlarında gösterilen **hiçbir değer kod içerisine sabit (hardcoded) yazılmamıştır**. `core/istatistik.py` içerisindeki `IstatistikServisi` sınıfı, kendisine verilen `Otel` nesnesinin bellekteki güncel `odalar` ve `rezervasyonlar` listelerini her çağrıda baştan tarayarak tüm metrikleri dinamik olarak hesaplar.

#### 6.2.1 Günlük Doluluk ve `[giris, cikis)` Yarı Açık Aralık Formülü
Seçilen bir $T$ tarihinde bir rezervasyonun odayı dolu gösterip göstermeyeceği `Rezervasyon.aktif_mi()` ve `Rezervasyon.tarihte_konakliyor_mu(T)` metotlarının birleşimiyle belirlenir:

$$\text{Konaklıyor}(T) \iff (\text{durum} = \text{"Aktif"}) \land (\text{giriş} \le T < \text{çıkış})$$

- **Çıkış günü neden hariçtir (`T < cikis`)?** Otel işletmeciliği kuralına göre müşteri çıkış günü odayı boşaltır ve aynı gün yeni bir müşterinin giriş yapmasına izin verilir. Örneğin `10.12.2026 – 15.12.2026` tarihli bir rezervasyon `10, 11, 12, 13 ve 14 Aralık` tarihlerinde odayı **dolu** gösterir; `15 Aralık` tarihinde ise oda **boş** kabul edilir.
- **İptal edilmiş rezervasyonlar:** `rez.aktif_mi()` kontrolü `False` döndürdüğü için durumu `"İptal"` olan kayıtlar `dolu_odalar(T)` ve `oteldeki_musteriler(T)` listelerine dahil edilmez; `bos_odalar(T)` içinde müsait olarak görünür.
- **Tarih doğrulama (`_tarih_dogrula`):** Python'da `datetime` sınıfı `date` sınıfının alt sınıfı olduğundan, gelen değer önce `isinstance(tarih, datetime)` ile yakalanıp `.date()`'e çevrilir; geçersiz türlerde (ör. `str`, `None`, `int`) `DogrulamaHatasi` fırlatılır.

#### 6.2.2 Doluluk Oranı ve Sıfıra Bölme (`ZeroDivisionError`) Koruması
Günlük doluluk oranı şu formülle hesaplanır:

$$\text{Doluluk Oranı (\%)} = \begin{cases} 0.0 & \text{eğer } N_{\text{toplam oda}} = 0 \\ \text{round}\left(\dfrac{N_{\text{dolu oda}}(T)}{N_{\text{toplam oda}}} \times 100,\; 1\right) & \text{eğer } N_{\text{toplam oda}} > 0 \end{cases}$$

- **Sayısal Doğrulama (20 Oda Örneği):** Otelde $N_{\text{toplam oda}} = 20$ oda varken seçilen tarihte $N_{\text{dolu oda}}(T) = 15$ oda doluysa:
  $$\text{round}\left(\frac{15}{20} \times 100,\; 1\right) = 75.0 \quad (\%75.0)$$
- **`ZeroDivisionError` Koruması:** Yönetici tüm odaları sildiğinde veya başlangıçta oda listesi boş olduğunda (`len(self.otel.odalar) == 0`), `doluluk_orani()` ve `ozet()` metotları bölme işlemine girmeden doğrudan `0.0` döndürür; böylece `ZeroDivisionError` oluşması kesin olarak engellenir.

#### 6.2.3 Aktif Rezervasyon Geliri, Dondurulmuş Ücret ve Müşteri Tekilleştirme
1. **Toplam Gelir (`toplam_gelir()`):** Yalnızca `rez.aktif_mi()` koşulunu sağlayan rezervasyonların `rez.toplam` değerleri toplanır. İptal edilen rezervasyonlar hem toplam gelire hem de grup gelirlerine **asla dahil edilmez**. Ayrıca her rezervasyonun `toplam` tutarı oluşturulduğu anda hesaplanıp kaydedildiği (dondurulduğu) için, sonradan yapılan oda fiyatı güncellemeleri geçmiş gelir istatistiklerini geriye dönük değiştirmez.
2. **Rezervasyon Sayıları (`rez_sayilari()`):** Tüm rezervasyonların `toplam`, `aktif` ve `iptal` (`toplam - aktif`) sayılarını sözlük olarak üretir.
3. **Tekil Müşteri Sayısı (`toplam_musteri()`):** Aynı müşteri farklı tarihlerde birden fazla rezervasyon yapmış olabilir. `IstatistikServisi`, telefon numaralarını küme (`set`) yapısında toplayarak tekilleştirir (`{rez.musteri.telefon.strip() ...}`); böylece aynı müşteri `ozet()` ekranında iki kez sayılmaz.

#### 6.2.4 Sözlük (`dict`) Gruplama İstatistikleri ve Silinmiş Oda Koruması
`IstatistikServisi` yönetici analiz sayfası için dört gruplama metriği üretir:
- **`tipe_gore_gelir()`:** Aktif rezervasyonların oda numaralarından `otel.oda_bul(rez.oda_no)` ile oda tipini bulur ve `gelirler[oda.tip] = gelirler.get(oda.tip, 0) + rez.toplam` şeklinde toplar.
- **`aylik_gelir()`:** Aktif rezervasyonların giriş tarihlerinden `rez.giris.strftime("%Y-%m")` (`"YYYY-AA"`) anahtarı üreterek gelirleri aylara göre gruplar ve `dict(sorted(aylik.items()))` ile kronolojik sıraya dizer.
- **`en_populer_oda_tipi()`:** Aktif rezervasyon sayısına göre en çok tercih edilen oda tipini döndürür (kayıt yoksa `None`).
- **`en_cok_rezerve_oda()`:** Aktif rezervasyon sayısına göre en çok rezerve edilen oda numarasını döndürür (kayıt yoksa `None`).

**Kritik Kenar Durum Koruması (Silinmiş Oda):** `Otel.oda_sil()`, yalnızca gelecekteki veya devam eden aktif rezervasyonu olan odaların silinmesini engeller; geçmiş tarihli rezervasyonu olan bir oda silinebilir. Bu durumda eski rezervasyon kaydındaki `rez.oda_no` artık `otel.odalar` listesinde bulunmaz. `IstatistikServisi` bu olasılığı öngörerek:
- `dolu_odalar(T)` metodunda dolu oda numaralarını kümede topladıktan sonra `self.otel.odalar` üzerinden filtreleme yapar (silinmiş odalar listede hata üretmez),
- `tipe_gore_gelir()`, `en_populer_oda_tipi()` ve `en_cok_rezerve_oda()` metotlarında `self.otel.oda_bul(rez.oda_no)` çağrısını `try ... except BulunamadiHatasi: continue` bloğuna alır; böylece uygulama hiçbir istatistik ekranında çökmez.

---

## 7. Dosya Yapısı ve Veri Saklama

### 7.1 `config.py` ve Mutlak Dosya Yolları
Farklı bilgisayarlardan veya farklı çalışma dizinlerinden başlatıldığında dosya bulunamama hatasını önlemek için `config.py` içinde `os.path.dirname(os.path.abspath(__file__))` ile mutlak yollar üretilir:
- `ODALAR_DOSYASI` → `data/odalar.json`
- `REZERVASYONLAR_DOSYASI` → `data/rezervasyonlar.json`
- `ADMIN_DOSYASI` → `data/admin.json`
- `KULLANICILAR_DOSYASI` → `data/kullanicilar.json`
- `YORUMLAR_DOSYASI` → `data/yorumlar.json`

### 7.2 JSON Dosya Şemaları ve Tasarım Kararları
1. **`data/odalar.json` (20 Varsayılan Oda):**
   ```json
   [
     {"no": 101, "tip": "Tek Kişilik", "kapasite": 1, "fiyat": 1500},
     {"no": 201, "tip": "Çift Kişilik", "kapasite": 2, "fiyat": 2700},
     {"no": 301, "tip": "Aile Odası", "kapasite": 4, "fiyat": 5000},
     {"no": 401, "tip": "Suit", "kapasite": 3, "fiyat": 7000}
   ]
   ```
   *(Varsayılan kurulumda `101–105` Tek Kişilik, `201–207` Çift Kişilik, `301–305` Aile Odası, `401–403` Suit olmak üzere toplam 20 oda bulunur.)*

2. **`data/rezervasyonlar.json` (Gömülü Müşteri ve Dondurulmuş Ücret):**
   ```json
   [
     {
       "no": "RZ-0001",
       "musteri": {"ad": "Ali", "soyad": "Yılmaz", "telefon": "05321234567"},
       "oda_no": 101,
       "giris": "2026-11-10",
       "cikis": "2026-11-15",
       "kisi": 1,
       "gece": 5,
       "toplam": 7500,
       "durum": "Aktif",
       "olusturma": "2026-11-01 14:22"
     }
   ]
   ```
   - **Neden ayrı `musteriler.json` yok?** Müşteri listesi `Otel.musterileri_getir()` ile rezervasyonlardan türetilir; böylece iki dosya arasında veri tekrarı ve tutarsızlık oluşmaz.
   - **Tarih formatı:** JSON'da `YYYY-AA-GG` (`config.DOSYA_TARIH_FORMATI`) saklanır; program içinde `datetime.date` nesnesine dönüştürülür.

3. **`data/admin.json` (SHA-256 Şifre Özeti):**
   ```json
   {
     "kullanici": "admin",
     "sifre": "03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4"
   }
   ```

4. **`data/kullanicilar.json` (Müşteri Hesapları):**
   ```json
   [
     {
       "ad": "Deniz",
       "soyad": "Örnek",
       "telefon": "05551234567",
       "sifre_ozeti": "9f2c…(64 karakter)",
       "tuz": "a81d…(rastgele)",
       "olusturma": "2026-12-14 19:47"
     }
   ]
   ```
   Şifrenin kendisi saklanmaz. Her hesap için rastgele bir `tuz` üretilir ve `sha256(tuz + sifre)` özeti tutulur; aynı şifreyi kullanan iki kişinin özetleri bile farklı olur. Bu dosya kişisel veri içerdiği için `.gitignore` ile depoya eklenmez; yoksa program boş listeyle başlar ve ilk kayıtta dosyayı oluşturur.

5. **`data/yorumlar.json` (Misafir Yorumları):** Her yorumda `id` (`YR-0001`), `rez_no`, `yazar`, `oda_tipi`, `puan` (1–5), `yorum`, `tarih` ve isteğe bağlı görsel yolları bulunur. Yorum yalnızca konaklamasını tamamlamış, hesabıyla giriş yapmış misafir tarafından ve her konaklama için bir kez eklenebilir (`Otel.yorum_ekle`).

### 7.3 Okuma / Yazma Zamanları ve Bozuk Dosya Dayanıklılığı (`VeriDeposu`)
- **Ne zaman okunur?** Program açılışında `Otel.__init__`, `YetkiServisi.__init__` ve `HesapServisi.__init__` çağrıldığında.
- **Ne zaman yazılır?** `Otel._kaydet()` aracılığıyla oda ekleme/güncelleme/silme ve rezervasyon oluşturma/iptal/güncelleme işlemlerinin hemen ardından (`ensure_ascii=False, indent=2`).
- **Hata toleransı:** `VeriDeposu._json_oku()` metodu `FileNotFoundError`, `json.JSONDecodeError` ve `OSError` hatalarını yakalar; `odalar.json` yoksa/bozuksa 20 varsayılan odayı oluşturup kaydeder, `rezervasyonlar.json` bozuksa `[]`, `admin.json` bozuksa `VARSAYILAN_ADMIN` sözlüğünü döndürür.

### 7.4 `VeriDeposu` Metotları

| Metot | Ne yapar | Dosya yoksa / bozuksa |
|---|---|---|
| `_json_oku(yol)` | Dosyayı UTF-8 olarak açar, `json.load` ile okur | `FileNotFoundError`, `JSONDecodeError`, `OSError` yakalanır, `None` döner |
| `_json_yaz(yol, veri)` | Klasör yoksa oluşturur, `json.dump(..., ensure_ascii=False, indent=2)` ile yazar (Türkçe karakterler okunur kalır) | — |
| `odalari_yukle()` | Her sözlüğü `Oda.from_dict` ile nesneye çevirir | 20 varsayılan oda oluşturulur ve dosyaya yazılır |
| `rezervasyonlari_yukle()` | `Rezervasyon.from_dict` ile nesnelere çevirir; tarih metinleri `date` olur | Boş liste |
| `kullanicilari_yukle()` | `Kullanici.from_dict` ile nesnelere çevirir | Boş liste |
| `admin_bilgisi_yukle()` | Yönetici kullanıcı adı ve şifre özetini okur | Varsayılan yönetici (`admin`) bilgisi |
| `yorumlari_yukle()` | Yorum sözlüklerini okur | Boş liste |
| `..._kaydet(liste)` | Nesneleri `to_dict()` ile sözlüğe çevirip ilgili dosyaya yazar | — |

**Kalıcılık akışı:** Program açılışında `Otel`, `HesapServisi` ve `YetkiServisi` kendi verilerini `VeriDeposu` üzerinden bir kez okur. Sonrasında bütün işlemler bellekteki listeler üzerinde yapılır ve her değişiklikten **hemen sonra** ilgili dosya baştan yazılır (`Otel._kaydet()`): rezervasyon oluşturma, iptal ve güncelleme; oda ekleme, güncelleme ve silme; hesap oluşturma; yorum ekleme. Bu nedenle program aniden kapansa bile son işlem dosyada kalır ve program yeniden açıldığında aynı veriler yüklenir. Örneğin yönetici bir odanın fiyatını değiştirdiğinde değişiklik yalnızca ekranda kalmaz, `odalar.json` dosyasına yazılır ve sonraki uygun oda aramalarında yeni fiyat kullanılır.

---

## 8. Grafik Kullanıcı Arayüzü

Arayüzün tamamı **Tkinter** ile hazırlanmıştır. Uygulama tek bir pencereden (`App`, `tk.Tk`) oluşur; ekranlar `Sayfa` (`tk.Frame`) sınıfından türeyen sayfalardır ve aynı pencere içinde üst üste durur. `App.goster(sayfa_adi)` istenen sayfayı `tkraise()` ile öne getirir; böylece kontrolsüz yeni pencere açılmaz. `Toplevel` yalnızca takvimden tarih seçme penceresi (`TakvimSecici`) ve küçük açılır pencereler için kullanılır.

Kullanılan başlıca Tkinter bileşenleri: `Frame`, `Label`, `Entry`, `Button` (macOS'ta renkleri göstermek için `Label` tabanlı `EtiketButon`), `ttk.Combobox` (oda tipi ve durum filtreleri), `Spinbox` (kişi sayısı), `ttk.Treeview` + `Scrollbar` (bütün tablolar, ortak `Tablo` sınıfı), `ttk.Progressbar` (doluluk çubuğu), `Canvas` (3D kat planı, kapak görseli, galeri) ve `messagebox` (başarı, uyarı, hata ve onay mesajları). Bu bileşenlerin neden seçildiği ve kullanıcıya ne sağladığı 8.5'te, uyulan tasarım ilkeleri 8.6'da açıklanmıştır.

Ekranlar arası akış (Şema 4.1):

```text
Müşteri Vitrini (ana giriş ekranı) ─┬─► Giriş Yap / Kayıt Ol ──► Müşteri Giriş / Kayıt
        ▲  logo (her sayfadan)          │
        │                               └─► Yönetici Girişi ──(doğru şifre)──► Yönetici Paneli
        └──────────────────────────────────────────────────────────────────── (Çıkış Yap)
```

> Ekran görüntüleri gerçek kişi bilgisi içermeyen örnek verilerle alınmıştır.

### 8.1 Ana Giriş Ekranı: Müşteri Vitrini ve Üst Menü (`ui/app.py`)

![Ana Giriş Ekranı](ekran_goruntuleri/01_ana_giris_ekrani.jpg)

*Şekil 8.1 — Ana giriş ekranı.* Program açıldığında kullanıcıyı otelin müşteri vitrini karşılar (`ui/app.py` içindeki `ANA_SAYFA = "musteri"`). Kullanıcı vakit kaybetmeden oda arayabilsin diye ayrı bir seçim ekranı kullanılmaz; müşteri ve yönetici yolları üst menüde ayrılır. "Giriş Yap" ve "Kayıt Ol" müşteri hesabı ekranına, "Yönetici Girişi" yönetici giriş ekranına götürür. Logoya tıklamak her sayfadan vitrinin başına döndürür; yönetici "Çıkış Yap" dediğinde de bu ekrana dönülür. Müşteri tarafından yönetici paneline şifresiz geçilemez. (Projenin ilk sürümündeki iki düğmeli seçim ekranı `ui/ana_ekran.py` dosyasında durmaktadır ancak artık açılmamaktadır.)

### 8.2 Müşteri Paneli (`ui/musteri_paneli.py` — `MusteriPaneli`)

![Müşteri Paneli](ekran_goruntuleri/02_musteri_paneli.jpg)

*Şekil 8.2 — Müşteri Paneli ve arama kartı.* Müşteri giriş tarihi, çıkış tarihi (elle `GG.AA.YYYY` biçiminde ya da takvim simgesiyle) ve kişi sayısını girer; gece sayısı tarihlerden otomatik hesaplanıp yanında gösterilir, kullanıcıdan ayrıca istenmez. "Oda Bul" butonu uygun oda aramasını başlatır (Şema 4.2). Hatalı tarih veya kişi sayısında işlem yapılmaz, nedeni `messagebox` ile gösterilir.

![Uygun oda arama ve 3D kat planı](ekran_goruntuleri/03_uygun_oda_arama_kat_plani.jpg)

*Şekil 8.3 — Uygun oda arama sonucu ve 3D kat planı.* Arama sonucu, seçilen tarihlere göre renklendirilmiş bir kat planında gösterilir: yeşil odalar müsait, kırmızı odalar o tarihlerde dolu, gri odalar kapasite dışıdır. Soldaki butonlarla katlar arasında geçilir. Müsait bir odaya tıklanınca oda seçilir ve altta ücret özeti oluşur; dolu ya da kapasitesi yetmeyen odalar tıklanamaz. Üstteki şeritte tarih aralığı, gece sayısı, kişi sayısı ve uygun oda sayısı yazar.

![Odalar listesi](ekran_goruntuleri/04_odalar_listesi.jpg)

*Şekil 8.4 — Otelin odaları.* Müşteri otelde bulunan odaları oda numarası, oda tipi, kapasite ve gecelik fiyat bilgileriyle tabloda görür; oda tipi filtresiyle listeyi daraltabilir. Tablodan seçilen odanın fotoğrafları ve bilgileri sağda gösterilir.

![Müşteri giriş ve kayıt](ekran_goruntuleri/05_musteri_giris_kayit.jpg)

*Şekil 8.5 — Müşteri Giriş / Kayıt ekranı (`ui/musteri_giris.py`).* Rezervasyon bir müşteri hesabına bağlanır. Müşteri ad, soyad, telefon ve şifre ile kayıt olur ya da telefon ve şifre ile giriş yapar. Ad/soyad rakam içeremez, telefon 10–11 haneli olmalıdır, şifre en az 6 karakterdir. Rezervasyondaki ad, soyad ve telefon bilgileri bu hesaptan alınır. Şifre düz metin olarak değil, tuzlanmış SHA-256 özeti olarak saklanır.

Rezervasyonu tamamlarken müşteriye bir onay penceresi gösterilir: seçilen oda ve tipi, giriş ve çıkış tarihleri, toplam gece sayısı, kişi sayısı, **gecelik fiyat** ve `gece × gecelik fiyat = toplam tutar` hesabı. Müşteri onaylarsa rezervasyon oluşturulur ve `RZ-0007` gibi benzersiz bir rezervasyon numarası verilir (Şema 4.4).

![Rezervasyonlarım, sorgulama ve iptal](ekran_goruntuleri/06_rezervasyonlarim_sorgu_iptal.jpg)

*Şekil 8.6 — Rezervasyonlarım: sorgulama ve iptal.* Giriş yapmış müşteri kendi rezervasyonlarını tabloda görür. "Rezervasyon No ile Sorgula" kutusuna numara (ör. `RZ-0002`) yazılarak da sorgulama yapılabilir; numara büyük/küçük harf farkı gözetmeden aranır ve yalnızca müşterinin kendi kayıtlarında bulunur. Olmayan bir numara ile başka bir müşteriye ait numara aynı "hesabınızda bulunamadı" mesajını verir; böylece başkalarının rezervasyon numaraları tahmin edilip doğrulanamaz. Bir rezervasyon seçildiğinde rezervasyon numarası, durum, müşteri bilgileri (ad soyad, telefon), oda bilgileri (numara, tip, kapasite, gecelik fiyat), tarihler, gece sayısı ve toplam tutar gösterilir. "Seçili Rezervasyonu İptal Et" butonu yalnızca aktif ve tarihi geçmemiş rezervasyonlarda çalışır; onay alındıktan sonra rezervasyonun durumu `İptal` olur ve oda o tarihler için tekrar müsait hâle gelir (Şema 4.5).

Müşteri panelinde ayrıca otel temaları, oda galerisi, misafir yorumları (yalnızca konaklamasını tamamlamış misafirler yorum yazabilir), Kampanyalar sayfası ve "Otel Asistanı" sohbet paneli bulunur. Üst menüden Türkçe/İngilizce dil ve gündüz/gece tema seçimi yapılabilir. Bunlar yönergedeki temel gereksinimlerin üzerine eklenen ek özelliklerdir.

### 8.3 Yönetici Giriş Ekranı (`ui/admin_giris.py` — `AdminGiris`)

![Yönetici girişi](ekran_goruntuleri/07_yonetici_giris.jpg)

*Şekil 8.7 — Yönetici Giriş ekranı.* Yönetici paneline yalnızca bu ekrandan, kullanıcı adı ve şifre ile girilir. `App.goster("admin")` çağrısı, giriş yapılmamışsa kullanıcıyı otomatik olarak bu ekrana yönlendirir.

![Hatalı yönetici şifresi](ekran_goruntuleri/08_yonetici_giris_hatali_sifre.jpg)

*Şekil 8.8 — Hatalı şifre denemesi.* Bilgiler yanlışsa panel açılmaz ve "Kullanıcı adı veya şifre hatalı." mesajı gösterilir. Üç hatalı denemeden sonra giriş 30 saniye kilitlenir (Şema 4.6).

### 8.4 Yönetici Paneli (`ui/admin/` — `AdminPaneli` ve 6 alt sayfa)

Yönetici paneli müşteri panelinden görsel olarak ayrılmış bir dashboard'dur: solda menü (Genel Özet, Oda Yönetimi, Rezervasyonlar, Müşteriler, Doluluk Durumu, Gelir & İstatistik) ve en altta "Çıkış Yap" butonu bulunur. Çıkış yapılınca `admin_girisli = False` olur ve ana giriş ekranına dönülür. Ekranlardaki bütün sayılar kod içinde sabit yazılmamıştır; her açılışta `IstatistikServisi` tarafından oda ve rezervasyon kayıtlarından hesaplanır.

![Genel özet](ekran_goruntuleri/09_yonetici_ozet.jpg)

*Şekil 8.9 — Genel Özet (`ozet_sayfasi.py`).* Toplam oda sayısı, seçilen tarihteki dolu ve boş oda sayısı, doluluk oranı, aktif rezervasyon sayısı, tekil müşteri sayısı ve toplam gelir (iptaller hariç) özet kartlarında gösterilir. Tarih kutusuna başka bir gün yazılıp "Güncelle"ye basılınca kartlar o güne göre yeniden hesaplanır. Altta o günkü giriş/çıkış hareketleri ve son rezervasyonlar listelenir.

![Oda yönetimi](ekran_goruntuleri/10_yonetici_odalar.jpg)

*Şekil 8.10 — Oda Yönetimi (`oda_yonetimi.py`).* Bütün odalar tabloda listelenir; arama kutusu ve oda tipi filtresi vardır. Sağdaki formla yeni oda eklenir (oda no, tip, kapasite, gecelik fiyat), seçili oda güncellenir veya silinir. Aynı numaralı ikinci oda eklenemez; aktif rezervasyonu olan oda silinmek istenirse işlem yapılmaz ve yöneticiye uyarı verilir. Yapılan her değişiklik `odalar.json` dosyasına hemen yazılır; örneğin fiyat değişikliği program kapatılıp açıldığında da korunur.

![Rezervasyon yönetimi](ekran_goruntuleri/11_yonetici_rezervasyonlar.jpg)

*Şekil 8.11 — Rezervasyon Yönetimi (`rezervasyon_yonetimi.py`).* Bütün rezervasyonlar tabloda rezervasyon no, müşteri adı, oda no, giriş ve çıkış tarihi, kişi sayısı, toplam ücret ve durum sütunlarıyla gösterilir. Rezervasyon no, müşteri adı, telefon veya oda numarasıyla arama yapılabilir (Türkçe İ/ı harflerine duyarlı arama). Seçilen rezervasyonun detayı görüntülenir, odası/tarihleri/kişi sayısı güncellenebilir veya rezervasyon iptal edilebilir. Güncellemede oda uygunluğu ve tarih çakışması yeniden kontrol edilir (`rezervasyon_guncelle`, bkz. 6.1.5).

![Müşteriler](ekran_goruntuleri/12_yonetici_musteriler.jpg)

*Şekil 8.12 — Müşteriler (`musteri_listesi.py`).* Rezervasyon yapmış müşteriler ad, soyad, telefon, rezervasyon no, oda no ve konaklama tarihleriyle listelenir; ada, telefona, rezervasyon veya oda numarasına göre aranabilir.

![Doluluk durumu](ekran_goruntuleri/13_yonetici_doluluk.jpg)

*Şekil 8.13 — Doluluk Durumu (`doluluk_sayfasi.py`).* Aylık takvimde her günün doluluk oranı renkle gösterilir. Bir güne tıklanınca o tarihte dolu ve boş odalar, otelde konaklayan müşteriler ve doluluk oranı (ör. 20 odadan 3'ü doluysa %15) görüntülenir.

![Gelir ve istatistik](ekran_goruntuleri/14_yonetici_istatistik.jpg)

*Şekil 8.14 — Gelir & İstatistik (`istatistik_sayfasi.py`).* Toplam aktif gelir, toplam / aktif / iptal rezervasyon sayıları, ortalama gecelik fiyat, onay/iptal oranı, en çok tercih edilen oda tipi, aylık gelir, oda tipine göre gelir ve 30 günlük doluluk eğilimi gösterilir. İptal edilen rezervasyonlar gelire dahil edilmez. `matplotlib` kuruluysa bu veriler grafik olarak çizilir; kurulu değilse program çökmez, aynı veriler tablo hâlinde gösterilir (bu ekran görüntüsü matplotlib kurulu olmayan bir bilgisayarda alınmıştır).

### 8.5 Tkinter Bileşenleri: Neden Seçildi, Ne İşe Yarar, Kullanıcıya Ne Sağlar

Bu bölümde arayüzün tüm kodu değil, yalnızca bir bileşenin **neden seçildiğini** anlamak için gereken kısımlar gösterilir. Ortak bileşenler `ui/ortak.py` dosyasında bir kez tanımlanmış, bütün ekranlar bunları kullanır. Böylece aynı işi yapan bir eleman her ekranda aynı görünür ve aynı şekilde davranır.

**Özet tablo**

| Bileşen | Nerede kullanıldı | Neden bu bileşen? | Kullanıcıya ne sağlar? |
|---|---|---|---|
| `tk.Frame` | Sayfalar, kartlar, form satırları | Ekranı bölgelere ayırmak ve kart görünümü vermek için | Bilgiler gruplanmış, dağınık değil |
| `tk.Label` | Başlıklar, açıklamalar, durum ve hata yazıları | Salt okunur metin için en basit eleman | Ne yapacağını ve ne olduğunu ekranda okur |
| `tk.Entry` | Tarih, telefon, şifre, oda no, fiyat | Serbest metin girişi; `show="*"` ile şifre gizlenebilir | Bilgiyi doğrudan yazar, şifresi ekranda görünmez |
| `tk.Spinbox` | Kişi sayısı | Sınırlı tam sayı seçimi (`from_=1`, `to=en büyük kapasite`) | Geçersiz sayı yazmak yerine oklarla seçer |
| `ttk.Combobox` (`readonly`) | Oda tipi, rezervasyon durumu, oda seçimi | Seçenekler sabit; yanlış yazımı engellemek için | Listeden seçer, yazım hatası yapamaz |
| `ttk.Treeview` + `Scrollbar` | Odalar, rezervasyonlar, müşteriler, hareketler | Çok satırlı ve sütunlu veri için hazır tablo | Kayıtları satır satır görür, tıklayıp seçer |
| `ttk.Progressbar` | Doluluk sayfası | Bir oranı (%0–100) görsel göstermek için | Otelin ne kadar dolu olduğunu tek bakışta görür |
| `tk.Canvas` | 3D kat planı, kapak görseli, galeri, uzun sayfalar | Serbest çizim ve fare olaylarını yakalamak için | Odaları planda görüp tıklayarak seçer |
| `tk.Button` / `EtiketButon` | Bütün işlemler | Komut çalıştırmak için; macOS'ta renk sorunu nedeniyle `Label` tabanlı sürüm | Tıklanabilir olduğu belli, rengi işin önemini söyler |
| `tk.Toplevel` | Takvimden tarih seçimi, bilgi pencereleri | Ana ekranın üstünde küçük, geçici pencere için | Tarihi elle yazmadan takvimden seçer |
| `messagebox` | Hata, uyarı, başarı ve onay mesajları | Kullanıcının dikkatini almak ve onay istemek için | Geri alınamaz işlemlerden önce sorulur |
| `tk.Text`, `tk.Checkbutton` | Yorum yazma, otel asistanı ayarı | Çok satırlı metin ve aç/kapa seçeneği | Uzun yorum yazabilir, ayarı tek tıkla değiştirir |
| `StringVar` | Form alanları, filtreler | Bir değeri arayüz elemanına bağlamak için | Değer değişince ekran kendiliğinden güncellenir |

#### 8.5.1 Oda arama kartı: `Entry`, takvim düğmesi, `Spinbox` ve buton

![Oda arama kartı](ekran_goruntuleri/bilesenler/01_arama_karti.jpg)

*Şekil 8.15 — Müşteri vitrinindeki oda arama kartı.*

Müşterinin ilk gördüğü ve en sık kullandığı alan burasıdır; bu yüzden ekranın ortasına, kapak görselinin üstüne yerleştirilmiştir.

- **Tarih alanları (`Entry`) ve takvim düğmesi:** Tarih elle yazılabilir. Yanındaki takvim simgesi `TakvimSecici` (`Toplevel`) penceresini açar. Takvimde bugünden önceki günler ve giriş tarihinden önceki çıkış günleri seçilemez (`min_tarih`). Böylece hatalı tarih girme ihtimali baştan azalır.
- **Gece sayısı (`Label`):** "2 Gece" yazısı tarihler değiştikçe kendiliğinden güncellenir. Kullanıcı kaç gece için fiyat göreceğini aramadan önce bilir.
- **Kişi sayısı (`Spinbox`):** Alt sınır 1, üst sınır oteldeki en büyük oda kapasitesidir. 0, negatif ya da hiçbir odaya sığmayan bir sayı oklarla seçilemez.

```python
self.kisi_spin = tk.Spinbox(izgara, from_=1, to=self._en_buyuk_kapasite(),
                            textvariable=self.kisi_var, ...)
```

- **"Oda Bul" butonu:** Kartın en belirgin rengindeki tek butondur, kullanıcıya bir sonraki adımı gösterir. Alanlardan birindeyken `Enter` tuşuna basmak da aramayı başlatır (`bind("<Return>", ...)`).

#### 8.5.2 Tablolar: `ttk.Treeview` (ortak `Tablo` sınıfı) ve `Combobox` filtresi

![Filtre ve oda tablosu](ekran_goruntuleri/bilesenler/02_filtre_ve_tablo.jpg)

*Şekil 8.16 — Yönetici paneli oda tablosu; üstte arama kutusu ve oda tipi filtresi.*

Odalar, rezervasyonlar ve müşteriler satır-sütun yapısında veridir; bunun için Tkinter'ın hazır tablo elemanı `ttk.Treeview` kullanılmıştır. Projedeki 13 tablonun hepsi tek bir `Tablo` sınıfından oluşturulur:

```python
self.tree = ttk.Treeview(self, columns=sutun_idleri, show="headings", selectmode="browse")
self.tree.tag_configure("tek", background=RENK["beyaz"])
self.tree.tag_configure("cift", background=RENK["tablo_cift"])
kaydirma = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.tree.yview)
```

- **Zebra satırlar (`tek` / `cift` etiketleri):** Satırlar bir beyaz, bir açık renkli olur. Uzun listede göz satırı kaybetmez.
- **Renkli durum:** Dolu odalar kırmızı, müsait odalar yeşil, iptal edilen rezervasyonlar gri yazılır. Kullanıcı sütunu okumadan durumu renkten anlar.
- **Tek satır seçimi (`selectmode="browse"`):** Aynı anda yalnızca bir kayıt seçilebilir. Seçilen satır `<<TreeviewSelect>>` olayıyla sağdaki formu doldurur; yönetici bilgileri tekrar yazmaz.
- **Kaydırma çubuğu:** Kayıt sayısı artınca tablo pencereden taşmaz, kaydırılır.
- **Filtre (`ttk.Combobox`, `state="readonly"`):** Oda tipleri sabit olduğu için serbest yazım kapatılmıştır. Kullanıcı yalnızca listedeki değerleri seçebilir; "Cift kisilik" gibi hatalı yazımlar baştan engellenir. Seçim yapılınca tablo hemen süzülür (`<<ComboboxSelected>>`), ayrıca bir butona basmak gerekmez.

#### 8.5.3 Form ve butonlar: işin önemine göre renk

![Oda formu ve butonlar](ekran_goruntuleri/bilesenler/03_form_ve_butonlar.jpg)

*Şekil 8.17 — Oda ekleme / güncelleme formu.*

- **Etiket + `Entry` çiftleri (`form_alani`):** Her alanın adı solda, giriş kutusu sağdadır ve `grid` ile hizalanır. Seçili alanın çerçevesi marka rengine döner (`highlightcolor`), kullanıcı nereye yazdığını görür.
- **Oda tipi `Combobox`:** Arama filtresindeki gibi yalnızca geçerli oda tipleri seçilebilir.
- **Buton stilleri (`buton_olustur`):** Bütün butonlar tek fonksiyondan, birkaç hazır stilden biriyle oluşturulur:
  - *Birincil (koyu yeşil):* Asıl işlem ("Kaydet / Güncelle", "Oda Bul", "Giriş Yap").
  - *Tehlike (açık kırmızı):* Geri alınamaz işlem ("Seçili Odayı Sil", "Çıkış Yap"). Bu işlemler ayrıca `messagebox.askyesno` ile onay ister.
  - *Hayalet (çerçevesiz):* Önemsiz yardımcı işlem ("Formu Temizle", "Sıfırla").
- **Fare imleci ve hover:** Butonların üzerine gelince imleç el şekline döner (`cursor="hand2"`) ve rengi koyulaşır (`hover_bagla`). Kullanıcı neyin tıklanabilir olduğunu anlar.
- **macOS uyumu (`EtiketButon`):** macOS'ta `tk.Button` arka plan rengini yok sayıp gri sistem butonu çizer. Bu yüzden macOS'ta `tk.Label`'dan türetilmiş, tıklama olaylarını kendisi işleyen `EtiketButon` kullanılır. Windows ve Linux'ta normal `tk.Button` kullanılır; iki sistemde de butonlar aynı renkte görünür.

```python
Buton = EtiketButon if sys.platform == "darwin" else tk.Button
```

#### 8.5.4 Özet kartları (KPI) ve yan menü: `Frame` + `Label`

![Özet kartları](ekran_goruntuleri/bilesenler/04_kpi_kartlari.jpg)

*Şekil 8.18 — Yönetici paneli Genel Özet kartları.*

Her kart bir `Frame`, içinde küçük bir başlık `Label`'ı ve büyük bir değer `Label`'ı vardır (`kart_olustur`). Kartın üstündeki ince renkli şerit, değerin anlamını renkle destekler: dolu oda kırmızı, boş oda yeşil, doluluk oranı bronz. Yönetici, tabloları açmadan otelin o günkü durumunu birkaç saniyede okur.

![Yan menü](ekran_goruntuleri/bilesenler/05_yan_menu.jpg)

*Şekil 8.19 — Yönetici paneli yan menüsü.*

Yan menü de `Frame` ve `Label`'lardan oluşur. Açık sayfa, açık zemin ve soldaki koyu çizgiyle belirtilir; kullanıcı hangi sayfada olduğunu her zaman görür. Sağdaki küçük sayılar (oda sayısı 20, aktif rezervasyon 8) sayfayı açmadan bilgi verir.

#### 8.5.5 Doluluk takvimi ve `ttk.Progressbar`

![Doluluk takvimi](ekran_goruntuleri/bilesenler/06_doluluk_takvimi.jpg)

*Şekil 8.20 — Aylık doluluk takvimi.*

Takvim, 7 sütunlu bir `Frame` ızgarasıdır (`grid`). Her gün hücresinde dolu oda sayısı ve oran yazar; hücre rengi doluluğa göre değişir (alttaki açıklama: boş, %1–49, %50–84, %85+). Bugün kalın çerçeveyle işaretlidir. Bir güne tıklamak sağdaki ayrıntıları o güne göre yeniler.

![Doluluk çubuğu](ekran_goruntuleri/bilesenler/07_ilerleme_cubugu.jpg)

*Şekil 8.21 — Seçili günün doluluk çubuğu ve konaklayan müşteriler.*

Doluluk oranını yalnızca "%15.0" olarak yazmak yerine `ttk.Progressbar` ile çubuk olarak da gösterilir (`mode="determinate"`, `maximum=100`). Rakam kesin değeri, çubuk ise oranın büyüklüğünü bir bakışta anlatır. Çubuğun rengi `ttk.Style` ile marka rengine ayarlanmıştır (`Otel.Horizontal.TProgressbar`).

#### 8.5.6 3D kat planı: `tk.Canvas`

![3D kat planı](ekran_goruntuleri/bilesenler/08_kat_plani_canvas.jpg)

*Şekil 8.22 — Seçilen tarihlere göre renklenen 3D kat planı (`ui/sahne3d.py`).*

Bir odanın otelde nerede olduğunu liste göstermez. Bu yüzden oda seçimi için `tk.Canvas` üzerine çizilen bir kat planı kullanılmıştır. Ek bir 3D kütüphanesi kullanılmaz: odaların köşe noktaları Python'da hesaplanıp `Canvas` çokgenleri olarak çizilir.

- **Renk kodu:** Seçilen tarihlerde müsait odalar yeşil, dolu odalar kırmızı, kişi sayısına yetmeyen odalar gri. Kullanıcı hangi odayı seçebileceğini tablo okumadan görür.
- **Fare olayları:** Odaya tıklamak onu seçer (`<ButtonPress-1>`), sürüklemek planı döndürür (`<B1-Motion>`), tekerlek yakınlaştırır (`<MouseWheel>`), üzerine gelmek odayı vurgular (`<Motion>`).
- **Kat düğmeleri:** Soldaki düğmelerle katlar arasında geçilir; her kat bir oda tipine karşılık gelir.
- Canvas yalnızca gösterir ve seçer. Müsaitlik bilgisi `Otel.oda_musait_mi` metodundan gelir, çizim kodu rezervasyon kuralı hesaplamaz.

#### 8.5.7 Giriş formu, gizli şifre ve hata mesajları

![Yönetici giriş formu](ekran_goruntuleri/bilesenler/09_giris_formu_hata.jpg)

*Şekil 8.23 — Hatalı şifre sonrası yönetici giriş formu.*

- **Şifre alanı (`Entry(show="*")`):** Yazılan şifre ekranda yıldız olarak görünür.
- **Klavye akışı:** Kullanıcı adında `Enter` imleci şifreye geçirir, şifrede `Enter` girişi dener. Fare kullanmadan giriş yapılabilir. Ekran açılınca imleç doğrudan kullanıcı adı alanındadır (`focus_set`).
- **Satır içi hata (`Label`):** Hatalı şifrede açılır pencere çıkmaz; formun içinde kırmızı yazı belirir. Kullanıcı mesajı okurken düzeltmesi gereken alan gözünün önündedir. Üç hatalı denemeden sonra 30 saniyelik kilit mesajı da aynı yazı alanında gösterilir.
- **`messagebox` ne zaman kullanılır?** Kullanıcının mutlaka görmesi ya da karar vermesi gereken durumlarda:
  - `showerror`: Hatalı tarih, kapasite aşımı gibi işlem yapılamayan durumlar (`OtelHatasi` mesajı aynen gösterilir).
  - `askyesno`: Rezervasyon onayı (oda, tarihler, gece sayısı, gecelik fiyat ve toplam tutar gösterilir), rezervasyon iptali ve oda silme gibi geri alınamaz işlemler.
  - `showinfo`: İşlem başarıyla bitince (örneğin rezervasyon numarası `RZ-0007`).

### 8.6 Arayüz Tasarım İlkeleri

Arayüz hazırlanırken aşağıdaki ilkelere uyulmuştur. Her ilkenin karşısında, onu sağlayan bileşen ya da kod gösterilmiştir.

| İlke | Ne demek? | Projede nasıl uygulandı? |
|---|---|---|
| **Tutarlılık** | Aynı işi yapan eleman her yerde aynı görünür ve aynı davranır | Butonlar `buton_olustur`, tablolar `Tablo`, kartlar `kart_olustur`, giriş kutuları `girdi_olustur` ile tek yerden üretilir. Renkler `RENK`, yazı tipleri `FONT_*` sabitlerinden gelir |
| **Görsel hiyerarşi** | En önemli bilgi en belirgin olandır | Sayfa başlığı 17 pt kalın, kart değerleri 20 pt, açıklamalar 9 pt gri. Bir ekranda tek bir koyu yeşil (birincil) buton bulunur |
| **Renkle anlam** | Renk süs değil, bilgidir | Yeşil müsait/olumlu, kırmızı dolu/tehlikeli, gri iptal/pasif, bronz vurgu. Aynı renkler tabloda, kat planında ve kartlarda aynı anlamdadır |
| **Hataları önleme** | Yanlış girişi yapılmadan engellemek | `readonly` Combobox, sınırlı Spinbox, geçmiş günleri kapatan takvim, sorunlu durumlarda pasif butonlar |
| **Geri bildirim** | Kullanıcı her işlemin sonucunu görür | Hover renk değişimi, satır içi hata yazıları, `messagebox` mesajları, otomatik güncellenen gece sayısı |
| **Geri alınamaz işlemde onay** | Kaza ile veri kaybını önlemek | Rezervasyon, iptal ve oda silme `askyesno` ile onaylanır; silme butonu kırmızı tehlike stilindedir |
| **Tanıdıklık** | Kullanıcı yeni bir şey öğrenmek zorunda kalmaz | Üstte menü, solda yan menü, tıklanabilir yerde el imleci; otel rezervasyon sitelerine benzeyen arama kartı |
| **Sadelik ve boşluk** | Ekran kalabalık olmaz | Bilgiler beyaz kartlarda gruplanır, kartlar arasında boşluk bırakılır. İlgisiz bilgiler ayrı sayfalara taşınmıştır |
| **Klavye ile kullanım** | Fareye bağımlı olmamak | Formlarda `Enter` ile sonraki alana geçme veya işlemi başlatma, açılışta imlecin ilk alanda olması |
| **Tek pencere** | Kullanıcı açık pencerelerin arasında kaybolmaz | Sayfalar aynı pencerede `tkraise()` ile değişir; `Toplevel` yalnızca takvim gibi kısa süreli işler için açılır |
| **Platformlar arası görünüm** | Windows, macOS ve Linux'ta aynı görünüm | `ttk.Style` `clam` teması, işletim sistemine göre yazı tipi seçimi (Segoe UI / Helvetica Neue / Ubuntu), macOS için `EtiketButon` |
| **Erişilebilirlik ve gece modu** | Farklı ortamlarda okunabilirlik | Koyu zemin üzerinde açık yazı ile gece modu (`tema_uygula`); metin ile zemin arasında yüksek kontrast |
| **İş mantığından ayrılık** | Arayüz yalnızca gösterir | Arayüz hesap yapmaz ve JSON dosyası açmaz; tüm kurallar `core/` katmanındadır (Bölüm 5.1). Bu sayede arayüz değişse de kurallar değişmez |

---

## 9. Hata Kontrolleri

### 9.1 Özel İstisna Hiyerarşisi (`core/hatalar.py`)
`core/` katmanı hiçbir zaman `print` veya `messagebox` kullanmaz; kural ihlalinde aşağıdaki özel istisna sınıflarından birini fırlatır:

```text
OtelHatasi (Exception)  ──► Tüm proje hatalarının ortak taban sınıfı
├── DogrulamaHatasi     ──► Yanlış format, boş alan, negatif/0 sayı, çıkış <= giriş, geçmiş tarih, aynı oda no
├── BulunamadiHatasi    ──► Olmayan oda numarası veya rezervasyon numarası ("RZ-9999")
├── KapasiteHatasi      ──► Kişi sayısı oda kapasitesini aşıyor / aktif rezervasyonun altına düşürme
├── CakismaHatasi       ──► Seçilen tarih aralığında oda başka aktif rezervasyonla dolu
├── OdaSilinemezHatasi  ──► Gelecek veya devam eden aktif rezervasyonu bulunan oda silinmek isteniyor
├── YetkiHatasi         ──► Yanlış yönetici bilgisi, 3 hatalı denemede 30 sn kilit, başkasının rezervasyonunu iptal etme
└── SinirHatasi         ──► Bir hesapla aynı anda 3'ten fazla aktif rezervasyon
```

UI katmanında tek bir `try: ... except OtelHatasi as e: messagebox.showerror("Hata", str(e))` bloğu ile tüm iş kuralları yakalanır; program hiçbir kullanıcı girdisinde çökmez.

### 9.2 Girdi Doğrulama Fonksiyonları (`core/dogrulama.py`)
| Fonksiyon | Görev | Fırlattığı Hata |
|---|---|---|
| `bos_olmayan(metin, alan_adi)` | Boşlukları temizler (`strip`), boş veya `str` değilse hata verir | `DogrulamaHatasi` |
| `tarih_coz(metin)` | `"GG.AA.YYYY"` metnini `datetime.date` nesnesine çevirir (`"31.02.2026"` veya `"2026/11/10"` reddedilir) | `DogrulamaHatasi` |
| `pozitif_tamsayi(metin, alan_adi)` | `bool`/`float`/`None`/harf/0/negatif değerleri reddeder, `int > 0` döndürür | `DogrulamaHatasi` |
| `pozitif_sayi(metin, alan_adi)` | Virgül/nokta destekli sonlu `float > 0` döndürür (`NaN`/`inf` reddedilir) | `DogrulamaHatasi` |
| `telefon_dogrula(metin)` | Yalnızca ASCII rakamlardan oluşan 10–11 haneli telefon numarasını doğrular | `DogrulamaHatasi` |
| `ad_dogrula(metin, alan_adi)` | Rakam içermediğini ve en az bir harf içerdiğini doğrular | `DogrulamaHatasi` |

### 9.3 Hataların Yakalanması ve Kullanıcıya Gösterilmesi

Hata kontrolü iki katmanda yapılır:

1. **Arayüz katmanı** girilen metni uygun türe çevirir: `tarih_coz` ile tarih, `pozitif_tamsayi` ile kişi sayısı, `pozitif_sayi` ile fiyat. Kişi sayısına "iki" yazılması veya `31.02.2026` gibi var olmayan bir tarih burada yakalanır.
2. **Çekirdek katman** (`Otel`, `YetkiServisi`, `HesapServisi`) iş kurallarını kontrol eder: çıkış girişten sonra mı, oda var mı, kapasite yetiyor mu, tarihler çakışıyor mu, rezervasyon zaten iptal mi, oda silinebilir mi. Arayüzde kontrol edilmiş olsa bile kurallar burada **yeniden** kontrol edilir; böylece motor hangi ekrandan çağrılırsa çağrılsın kurala aykırı kayıt oluşmaz.

Her iki katman da hata durumunda `OtelHatasi` alt sınıflarından birini fırlatır. Arayüzdeki her işlem aynı kalıbı kullanır:

```python
try:
    rez = self.app.otel.hesap_ile_rezervasyon_olustur(kullanici, oda_no, giris, cikis, kisi)
except OtelHatasi as e:
    messagebox.showerror("Rezervasyon Hatası", str(e))
    return
messagebox.showinfo("Rezervasyon Oluşturuldu", f"Rezervasyon numaranız: {rez.no}")
```

Bütün özel hatalar `OtelHatasi`'ndan türediği için tek bir `except` bloğu hepsini yakalar; hata mesajı, hatayı fırlatan yerde Türkçe ve nedeni açıklayacak şekilde yazılmıştır. İşlem yarıda kesilir, veri değişmez, program kapanmaz.

| Kullanıcı hatası | Fırlatılan hata | Kullanıcının gördüğü mesaj |
|---|---|---|
| Kişi sayısına "iki" yazmak | `DogrulamaHatasi` | "Kişi sayısı geçerli bir tam sayı olmalıdır." |
| Negatif / 0 kişi | `DogrulamaHatasi` | "Kişi sayısı pozitif bir tam sayı olmalıdır." |
| `31.02.2026` gibi geçersiz tarih | `DogrulamaHatasi` | "Geçersiz tarih: '31.02.2026'. Lütfen GG.AA.YYYY formatında girin…" |
| Çıkış tarihi girişten önce | `DogrulamaHatasi` | "Çıkış tarihi giriş tarihinden sonra olmalıdır." |
| Kapasiteden fazla kişi | `KapasiteHatasi` | "Oda 201 en fazla 2 kişiliktir (3 kişi girildi)." |
| Dolu odaya çakışan tarihte rezervasyon | `CakismaHatasi` | "Oda 201 seçilen tarihlerde başka bir rezervasyonla dolu." |
| Olmayan oda / rezervasyon numarası | `BulunamadiHatasi` | "RZ-9999 numaralı rezervasyon bulunamadı." |
| Aktif rezervasyonu olan odayı silmek | `OdaSilinemezHatasi` | "Oda 101 silinemez: RZ-0001 numaralı aktif rezervasyon bulunuyor." |
| Aynı numaralı ikinci oda | `DogrulamaHatasi` | "101 numaralı oda zaten mevcut." |
| Yanlış yönetici şifresi | `YetkiHatasi` | "Kullanıcı adı veya şifre hatalı." (3. denemede 30 sn kilit) |
| Hesap başına 3'ten fazla aktif rezervasyon | `SinirHatasi` | "Bir hesapla aynı anda en fazla 3 aktif rezervasyon yapılabilir…" |

Ayrıca dosya katmanında `FileNotFoundError` ve `JSONDecodeError` yakalanır (Bölüm 7.4); veri dosyası silinmiş veya bozulmuş olsa da program açılır. İsteğe bağlı kütüphaneler (`matplotlib`, `Pillow`, sohbet asistanı paketleri) kurulu değilse `ImportError` yakalanır ve ilgili özellik devre dışı kalır, uygulamanın geri kalanı çalışmaya devam eder.

![Hatalı yönetici şifresi](ekran_goruntuleri/08_yonetici_giris_hatali_sifre.jpg)

*Şekil 9.1 — Yanlış yönetici şifresi girildiğinde panel açılmaz ve hata nedeni gösterilir.*

---

## 10. Testler

### 10.1 Otomatik Konsol Testleri ve Komutları
Çekirdek algoritma ve servis katmanı, arayüz (`ui/`) bağımlılığı olmadan konsoldan izole bellek ve geçici klasörler (`tempfile.TemporaryDirectory`) kullanılarak test edilmiştir:

| Komut | Kapsam | Sonuç |
|---|---|---|
| `python3 -m test.test_algoritma` | Tarih çakışması (6 senaryo), gece/ücret hesabı, `oda_musait_mi`, `uygun_odalari_bul`, `_yeni_rez_no`, `rezervasyon_olustur/onizle/iptal/guncelle/ara`, `musterileri_getir`, Türkçe `İ/I` ve kenar durumlar | **100 / 100 test geçti** |
| `python3 -m test.test_servisler` | `YetkiServisi` (SHA-256, 3 deneme 30 sn kilit, kilitliyken doğru şifre reddi, süre sonu sıfırlama, `admin.json` eksik/bozuk), `IstatistikServisi` (20 odada 15 dolu = %75.0, 0 odada `ZeroDivisionError` koruması, iptaller hariç gelir, silinmiş oda koruması), `dogrulama`, `VeriDeposu` entegrasyonu | **99 / 99 test geçti** |
| `python3 -m test.test_senaryolar` | `PROJE_PLANI.md` Bölüm 10'daki 17 uçtan uca senaryonun gerçek çekirdek ve dosya katmanı üzerinden doğrulanması | **17 / 17 senaryo geçti** |
| `python3 -m test.test_hesap` | Müşteri hesabı: kayıt, giriş, tuzlu şifre, telefon biçimi, hesap başına rezervasyon sınırı, başkasının rezervasyonunu iptal edememe | **46 / 46 test geçti** |
| `python3 -m unittest test.test_giris_arkaplan` | Giriş ekranlarının iki fazlı arka plan animasyonu, görsellerin bulunması, eksik görselde ve Pillow kurulu değilken çökmeden çalışma (Tkinter) | **7 / 7 test geçti** |

**Toplam Doğrulanan Otomatik Test:** **269 / 269 geçti (`100 + 99 + 17 + 46 + 7`, `0` hata, `0` atlanan test)**. *(Çekirdek testleri arayüzden bağımsız çalışır; aynı senaryoların arayüzdeki karşılıkları Bölüm 8 ve 9'daki ekran görüntülerinde gösterilmiştir.)*

### 10.2 Sistem Doğrulama Tablosu (17 Senaryo — `PROJE_PLANI.md` Bölüm 10)

Aşağıdaki tablo yönergede ve `PROJE_PLANI.md` Bölüm 10'da yer alan 17 kritik senaryonun `python3 -m test.test_senaryolar` çalıştırmasından elde edilen beklenen ve gerçekleşen sonuçlarını içerir:

| # | Senaryo | Beklenen | Gerçekleşen | Geçti mi |
|---|---|---|---|---|
| **1** | Kişi sayısına `"abc"` yaz | `DogrulamaHatasi`, çökme yok | `DogrulamaHatasi: Kişi sayısı geçerli bir tam sayı olmalıdır.` | **GEÇTİ** |
| **2** | Kişi = `0` veya `-2` | `DogrulamaHatasi` | `dogrulama` ve `Otel` `0`/`-2` için `DogrulamaHatasi` fırlattı | **GEÇTİ** |
| **3** | Tarih `"31.02.2026"` veya `"2026/11/10"` | `"Geçersiz tarih"` (`DogrulamaHatasi`) | Her iki tarih reddedildi (`Geçersiz tarih: '31.02.2026'. ...` / `Geçersiz tarih: '2026/11/10'. ...`) | **GEÇTİ** |
| **4** | Çıkış = giriş veya çıkış < giriş | `DogrulamaHatasi` | Arama ve oluşturma aynı/ters tarihleri reddetti | **GEÇTİ** |
| **5** | `10–15` doluyken `12–17` | Oda listede görünmez, oluşturma `CakismaHatasi` verir | Oda `201` listede yok, oluşturma `CakismaHatasi` ile reddedildi | **GEÇTİ** |
| **6** | `10–15` doluyken `15–18` | İzin verilir (çıkış günü giriş) | Oda `201` uygun göründü ve `RZ-0002` oluşturuldu | **GEÇTİ** |
| **7** | Rezervasyonu iptal et, aynı tarihe ara | İptal başarılı, oda tekrar görünür | İptal sonrası oda `201` uygun listesinde tekrar göründü | **GEÇTİ** |
| **8** | Kapasite `2` odaya `3` kişi | `KapasiteHatasi` ile reddedilir | `KapasiteHatasi: Oda 201 en fazla 2 kişiliktir (3 kişi girildi).` | **GEÇTİ** |
| **9** | Olmayan rez no `"RZ-9999"` sorgula | `BulunamadiHatasi` (`"Bulunamadı"`) | `BulunamadiHatasi: RZ-9999 numaralı rezervasyon bulunamadı.` | **GEÇTİ** |
| **10** | Aynı oda no ile ikinci oda ekle | `DogrulamaHatasi`, eklenmez | `DogrulamaHatasi: 101 numaralı oda zaten mevcut.` | **GEÇTİ** |
| **11** | Aktif rezervasyonu olan odayı sil | `OdaSilinemezHatasi`, oda silinmez | `OdaSilinemezHatasi` fırlatıldı; oda `201` korundu (`Oda 201 silinemez: RZ-0001 numaralı aktif rezervasyon bulunuyor.`) | **GEÇTİ** |
| **12** | Admin yanlış şifre (3 denemede 30 sn kilit) | `YetkiHatasi` + 30 sn kilit | 3 denemede kilitlendi: `3 kez hatalı giriş yapıldı. Hesap 30 saniye kilitlendi. Lütfen 30 saniye sonra tekrar deneyin.` | **GEÇTİ** |
| **13** | Oda fiyatını değiştir, kapat-aç | Yeni fiyat (`1950`) JSON'dan yüklenir | Yeniden yüklenen oda `101` fiyatı: `1950 TL` | **GEÇTİ** |
| **14** | Rezervasyon tarihi güncelleme (çakışma / uzatma) | Çakışma reddi + 1 gün uzatma kabul (`16200 TL`) | Çakışma `CakismaHatasi` verdi; uzatma 6 gece / `16200 TL` oldu | **GEÇTİ** |
| **15** | İptal edilen rezervasyon geliri | Gelire dahil değil (toplam `4500 TL`) | `toplam=4500`, `tipe_gore={'Tek Kişilik': 4500}`, `aylik={'2026-12': 4500}` | **GEÇTİ** |
| **16** | `odalar.json` ve `admin.json` sil / boz | Çökmez, 20 varsayılan oda ve varsayılan admin ile açılır | 20 varsayılan oda yüklendi, `admin/1234` ile giriş yapıldı | **GEÇTİ** |
| **17** | Admin çıkış sonrası yetki ayrımı | Çıkışta oturum kapanır, tekrar şifre ister | Çıkış sonrası erişim `YetkiHatasi` verdi; tekrar doğru şifreyle açıldı *(UI'da `app.admin_girisli` ile doğrulanacak)* | **GEÇTİ** |

---

## 11. Sonuç ve Değerlendirme

### 11.1 Karşılaşılan Problemler ve Uygulanan Çözümler
1. **Türkçe Büyük/Küçük Harf Dönüşümü (`İ` / `I` Sorunu):** Standart Python `str.lower()` metodu `"İlker"` kelimesini birleştirici nokta karakteriyle (`"i̇lker"`) dönüştürdüğü için arama eşleşmeleri bozuluyordu. `Otel._kucult()` içinde `str(metin).replace("İ", "i").replace("I", "ı").lower()` uygulanarak Türkçe aramalar hatasız hâle getirildi.
2. **Oda Numarası Arama Kısmi Eşleşmesi:** `"10"` arandığında `101–110` odalarının yanlışlıkla listelenmesini önlemek için `rezervasyon_ara()` içinde oda numarası tam eşleşme (`anahtar == str(rez.oda_no)`) ile kontrol edildi.
3. **Rezervasyon Numarası Üretiminde `len() + 1` Tuzağı:** Kayıt sayısına göre numara üretmek silme/bozuk veri durumunda aynı numarayı tekrar üretebilir. `_yeni_rez_no()` mevcut en büyük sayısal soneki bulup `+ 1` ekleyecek şekilde tasarlandı.
4. **Silinmiş Oda İstatistik Çökme Riski:** Geçmiş rezervasyonu olan bir oda silindiğinde `IstatistikServisi` içindeki `oda_bul(rez.oda_no)` çağrısı `BulunamadiHatasi` fırlatabilirdi. İlgili metotlar `try ... except BulunamadiHatasi: continue` ile koruma altına alındı.
5. **Treeview Başlangıç Sıfırı (`0532...`) Tuzağı:** Tkinter `Treeview` satır değerlerini sayıya çevirip telefonun başındaki `0`'ı silebileceğinden, satır kimliği olarak `iid` (rezervasyon no / oda no) kullanılması kararlaştırıldı.

6. **macOS'ta renksiz butonlar ve trackpad:** macOS'ta `tk.Button` arka plan rengini göstermiyordu; renkleri gösteren `Label` tabanlı `EtiketButon` sınıfı yazıldı ve yalnızca macOS'ta kullanıldı. Tk 9'un trackpad kaydırmasını `<MouseWheel>` yerine `<TouchpadScroll>` olayıyla göndermesi nedeniyle kaydırma çalışmıyordu; bu olay da dinlenerek sorun giderildi.
7. **İşlemci kullanımı:** Müşteri panelindeki kapak animasyonu boştayken bile her 26 ms'de büyük bir resmi yeniden çizdirerek bir işlemci çekirdeğini sürekli meşgul ediyordu; 3D kat planı da sahne değişmese her karede yeniden çiziliyordu. Animasyon yalnızca geçiş sırasında çizecek, 3D sahne ise yalnızca kamera veya fare değiştiğinde çizecek şekilde düzenlendi; boştaki işlemci kullanımı yaklaşık %100'den %20'ye indi.
8. **Yönergeyle karşılaştırma:** Proje tamamlandıktan sonra yönerge madde madde kontrol edildi; onay penceresine gecelik fiyatın, rezervasyon sorgusuna müşteri ve oda bilgilerinin eklenmesi ve programın ana giriş ekranıyla açılması bu kontrol sonucunda yapıldı.

### 11.2 Sınırlılıklar
- Veriler tekil JSON dosyalarında tutulduğu için çok kullanıcılı eşzamanlı (ağ üzerinden aynı anda yazma) senaryolar için tasarlanmamıştır.
- Tarih seçimi için harici paket (`tkcalendar`) yerine kendi yazdığımız `TakvimSecici` penceresi ve `GG.AA.YYYY` metin girişi kullanılır; metin girişi `dogrulama.tarih_coz` ile doğrulanır.
- Arayüz testleri çoğunlukla elle ve ekran görüntüleriyle yapılmıştır; otomatik testler çekirdek katmanı kapsar.
- Sohbet asistanı internet bağlantısı ve Gemini API anahtarı gerektirir; anahtar yoksa bu özellik çalışmaz (uygulamanın geri kalanı etkilenmez).

### 11.3 Gelecek Geliştirmeler
- JSON depolama katmanının `VeriDeposu` arayüzü korunarak SQLite veya PostgreSQL veritabanına taşınması,
- Ödeme alma ve fatura/makbuz çıktısı (PDF) özelliklerinin eklenmesi,
- Hafta sonu / yüksek sezon dinamik fiyatlandırma ve erken rezervasyon indirimi kurallarının `Otel.ucret_hesapla()` içine dahil edilmesi,
- Rezervasyon oluşturma ve iptal işlemlerinde müşteriye otomatik e-posta veya SMS bilgilendirmesi gönderilmesi.

---
---

# BÖLÜM B: PROJE SUNUMU VE CANLI DEMO REHBERİ

> **Hedef:** 10 dakikalık sunumda hem projenin OOP/katmanlı mimarisini net anlatmak hem de **Kod Hâkimiyeti (10 Puan)** bölümünde her ekip üyesinin sistemi eksiksiz savunabilmesini sağlamak.

## B.1 Slayt Akışı (`docs/Sunum.pptx`, 13 slayt)

| Slayt | Başlık | Anlatılacak Anahtar Noktalar |
|---|---|---|
| **1** | Kapak | Proje adı, ekip, ders ve sunum tarihi |
| **2** | Projenin Amacı | Manuel takipte çift rezervasyon ve hatalı ücret riski; müşteri ve yönetici rolleri |
| **3** | Kullanılan Teknolojiler | Python standart kütüphanesi (`tkinter/ttk`, `json`, `datetime`, `hashlib`); ek kurulum olmadan `python main.py` ile çalışma; isteğe bağlı paketler |
| **4** | Katmanlı Mimari | `ui → core → models` bağımlılık yönü ve "Altın Kural" (core `tkinter` kullanmaz, UI hesap yapmaz) |
| **5** | Genel Program Akışı | Program müşteri vitriniyle açılır; giriş/kayıt ve yönetici girişi üst menüden; çıkışta vitrine dönüş |
| **6** | Tarih Çakışması | `giris1 < cikis2 and giris2 < cikis1`; çıkış günü oda boşalır; iptal edilenler odayı tutmaz; `haric_rez_no` |
| **7** | Rezervasyon Oluşturma | 3D kat planından oda seçimi, otomatik gece/ücret hesabı, onay penceresi, `RZ-XXXX` numarası |
| **8** | Müşteri Ekranları | Vitrin, giriş/kayıt, tüm odalar, Rezervasyonlarım (sorgulama ve iptal) |
| **9** | Yönetici Paneli | Özet, oda yönetimi, rezervasyon yönetimi, müşteriler, doluluk, gelir ve istatistik |
| **10** | Hata Kontrolleri ve Veri Saklama | `OtelHatasi` hiyerarşisi, girdi doğrulama, JSON kalıcılığı, bozuk dosya dayanıklılığı |
| **11** | Testler | 100 + 99 + 17 + 46 konsol testi ve 7 arayüz testi, hepsi geçiyor |
| **12** | Proje Ekibi | Ekip üyeleri |
| **13** | Canlı Demo & Soru-Cevap | B.3'teki demo senaryosu ve kod hâkimiyeti soruları |

---

## B.2 Sunumda Gösterilecek Mimari Diyagram (`PROJE_PLANI.md` Bölüm 1)

```text
┌─────────────────────────────────────────────────────────────┐
│                     UI KATMANI (tkinter)                     │
│  App ─► MusteriPaneli (açılış) ─► MusteriGiris               │
│                               └─► AdminGiris ─► AdminPaneli    │
│  Görev: kullanıcıdan veri al, servisi çağır, sonucu göster,  │
│         hatayı messagebox ile göster. HİÇ hesap yapmaz.       │
└───────────────────────────┬─────────────────────────────────┘
                            │ sadece metot çağırır
┌───────────────────────────▼─────────────────────────────────┐
│                  CORE / SERVİS KATMANI (iş mantığı)          │
│  Otel (oda + rezervasyon işlemleri, algoritmalar)            │
│  IstatistikServisi (doluluk, gelir)   YetkiServisi (admin)   │
│  dogrulama (giriş kontrolleri + özel hatalar)                │
│  Görev: kurallar burada. tkinter IMPORT ETMEZ.               │
└───────────────────────────┬─────────────────────────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────┐
│     MODELS (Oda, Musteri, Rezervasyon)   +   VeriDeposu      │
│  Görev: veriyi temsil et, dict'e çevir / dict'ten oluştur;   │
│         JSON dosyalarını oku/yaz.                            │
└───────────────────────────┬─────────────────────────────────┘
                            ▼
                 data/odalar.json, rezervasyonlar.json, admin.json
```

### Sunumun "Altın Kural"ı *(Mutlaka Sesli Söyleyin)*
> 1. **UI dosyaları asla `json` açmaz, asla tarih çakışması veya ücret hesaplamaz.**
> 2. **Core dosyaları asla `tkinter` / `messagebox` import etmez.** Hata olduğunda `core/hatalar.py` içindeki özel bir **`OtelHatasi` fırlatır**, UI bunu tek bir `except OtelHatasi` ile yakalayıp kullanıcıya gösterir.
> 3. **Sonuç:** Tüm iş mantığı arayüzden bağımsız olarak konsoldan test edilebilir (`262/262` otomatik test geçti: `100` algoritma + `99` servis + `17` senaryo + `46` müşteri hesabı).

---

## B.3 Adım Adım Canlı Demo Senaryosu

*(Not: Sayılar, demo öncesinde `data/rezervasyonlar.json` dosyası temiz başlangıç durumunda (`[]`) iken geçerlidir; repodaki sürüm bu durumdadır. Program her açılışta doğrudan **Müşteri Vitrini** ile başlar. Tarihler 15 Aralık 2026 sunum günü içindir; giriş tarihi bugünden önce olamaz.)*

### Adım 1 — Müşteri Hesabı ve Rezervasyon Oluşturma
1. Üst menüden **"Kayıt Ol"**a tıkla; ad, soyad, telefon (örn. `05321234567`) ve iki kez şifre girip **"Hesap Oluştur"**a bas. Şifrenin tuzlu SHA-256 özeti olarak saklandığını söyle.
2. Logoya tıklayıp vitrine dön. Arama kartında:
   - Giriş: `15.12.2026`
   - Çıkış: `18.12.2026` (kartta **"3 Gece"** yazısının kendiliğinden çıktığını göster)
   - Kişi: `2`
   girip **"Oda Bul"** butonuna bas.
3. 3D kat planında **2. Kat**ı seç: yeşil odalar müsait, gri odalar kişi sayısına yetmiyor. Oda **`201`**e tıkla (`Çift Kişilik`, 2 kişi, `2.700 TL`).
4. **"Rezervasyonu Tamamla"**ya bas. Ad, soyad ve telefonun hesaptan geldiğini, elle girilmediğini vurgula.
5. Açılan onay penceresinde (**`rezervasyon_onizle`**) **3 gece × 2.700 TL = 8.100 TL** hesabını jüriye göster ve onayla.
6. Üretilen **`RZ-0001`** numarasını not et.

### Adım 2 — Çakışma Denemesi ve Çıkış Günü Kuralı
1. Arama kartında tarihleri `16.12.2026 – 19.12.2026` (2 kişi) yapıp **"Oda Bul"**a bas.
2. **Beklenen:** Kat planında Oda `201` **kırmızı (Dolu)** görünür ve tıklanamaz (`15–18` ile `16–19` çakışıyor).
3. Ardından giriş tarihini çıkış günü olan **`18.12.2026 – 20.12.2026`** yapıp tekrar ara.
4. **Beklenen:** Oda `201` **yeşil (Müsait)** görünür (`[giris, cikis)` yarı açık aralık kanıtı; çıkış günü oda boşalır).

### Adım 3 — Rezervasyon Sorgulama, İptal ve Yeniden Müsaitlik
1. Vitrindeki **"Rezervasyonlarım"**a geç. Hesaba ait rezervasyonlar tabloda listelenir; **"Rezervasyon No ile Sorgula"** kutusuna `RZ-0001` yazıp sorgula ve müşteri, oda ve `8.100 TL` bilgilerini göster.
2. **"Seçili Rezervasyonu İptal Et"**e basıp onay ver (`durum = "İptal"`). Kaydın silinmediğini, yalnızca durumunun değiştiğini söyle.
3. Vitrine dönüp `16.12.2026 – 19.12.2026` araması yap; Oda `201`'in **yeniden yeşil (müsait)** olduğunu göster.
4. *(Yönetici demosunda dolu oda ve gelir göstermek için `15.12.2026 – 18.12.2026` tarihine Oda `201` için yeni bir rezervasyon yap: `RZ-0002`.)*
5. *(İsteğe bağlı: Aynı hesapla 3 aktif rezervasyondan sonra dördüncüsünün reddedildiğini göster; hesap başına sınır 3'tür.)*

### Adım 4 — Yönetici Girişi, Doluluk ve Gelir Kontrolü
1. Üst menüden **"Yönetici Girişi"**ne geç.
2. Önce bilerek **1 kez yanlış şifre** gir → formda kırmızı **"Kullanıcı adı veya şifre hatalı."** yazısının çıktığını ve panelin açılmadığını göster *(3 kez yanlışta 30 sn kilitlendiğini sözlü vurgula)*.
3. `admin` / `1234` ile giriş yap (`data/admin.json` SHA-256 doğrulaması).
4. **Genel Özet**te tarih kutusuna `16.12.2026` yazıp **"Güncelle"**ye bas; **Doluluk Durumu** takviminde de 16 Aralık'a tıkla:
   - `20` odadan `1`'inin dolu (`201`), `19`'unun boş olduğunu ve doluluk oranının **`%5.0`** hesaplandığını göster.
5. **Gelir & İstatistik** sayfasında:
   - Toplam rezervasyon: `2`, Aktif: `1`, İptal: `1`
   - Toplam aktif gelir: **`8.100 TL`** (iptal edilen `RZ-0001` tutarının **dahil edilmediğini** vurgula!).
6. **"Çıkış Yap"**a basınca vitrine dönüldüğünü ve tekrar **"Yönetici Girişi"**ne gidildiğinde şifre istendiğini göster (`app.admin_girisli` sıfırlanır).

---

## B.4 Çapraz Kod Hâkimiyeti (10 Puan) Hızlı Hatırlatma Soruları
1. **"İki tarih aralığının çakıştığını nasıl anlıyorsunuz?"**
   - `giris1 < cikis2 and giris2 < cikis1` (`[giris, cikis)` yarı açık aralık; çünkü çıkış günü oda boşalır).
2. **"Rezervasyon güncellerken kendi eski tarihiyle neden çakışmıyor?"**
   - `oda_musait_mi(..., haric_rez_no=rez.no)` çağrısı ile güncellenen rezervasyonun kendisi döngüde atlanır.
3. **"Oda fiyatı değişirse eski rezervasyonların geliri neden bozulmuyor?"**
   - `toplam` ve `gece` alanları rezervasyon oluşturulduğu anda hesaplanıp JSON'da dondurulur.
4. **"Arayüzde olmayan bir kodu veya hatayı nasıl yakalıyorsunuz?"**
   - Core katmanı `core/hatalar.py` içindeki `OtelHatasi` alt sınıflarını fırlatır; UI tek `except OtelHatasi as e` ile yakalayıp gösterir.
5. **"20 odanın 15'i doluysa doluluk nasıl hesaplanır, hiç oda yoksa program çöker mi?"**
   - `IstatistikServisi.doluluk_orani(tarih)` `giris <= tarih < cikis` kuralıyla aktifleri sayar (`15/20 * 100 = %75.0`). Oda sayısı `0` ise `ZeroDivisionError` oluşmaması için doğrudan `0.0` döndürür.
